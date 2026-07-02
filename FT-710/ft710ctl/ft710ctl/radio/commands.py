"""High-level radio command wrapper.

Wires the protocol layer to the port and canonical state. Public verbs
(`set_*`, `snapshot`) are the only API the server layer touches.
"""
from __future__ import annotations

import asyncio
import time
from collections import deque
from typing import Callable

from . import protocol, state
from .port import PortClosed, RadioPort


UNKNOWN_RING_SIZE = 100
DEFAULT_RECONNECT_S = 2.0
DEFAULT_PROBE_TIMEOUT_S = 1.0


class Radio:
    def __init__(
        self,
        factory,
        write_gap_s: float | None = None,
        reconnect_s: float = DEFAULT_RECONNECT_S,
        probe_timeout_s: float = DEFAULT_PROBE_TIMEOUT_S,
        smeter_poll_s: float | None = None,
        status_poll_s: float | None = None,
    ):
        port_kwargs: dict = {"on_fault": self._on_port_fault}
        if write_gap_s is not None:
            port_kwargs["write_gap_s"] = write_gap_s
        self.port = RadioPort(factory=factory, **port_kwargs)
        self.state = state.RadioState()
        self._consumer: asyncio.Task | None = None
        self._subscribers: list[Callable[[dict], None]] = []
        self._reconnect_s = reconnect_s
        self._probe_timeout_s = probe_timeout_s
        self._smeter_poll_s = smeter_poll_s
        self._status_poll_s = status_poll_s
        self._smeter_poll_task: asyncio.Task | None = None
        self._status_poll_task: asyncio.Task | None = None
        self._reconnect_task: asyncio.Task | None = None
        self._stopping = False
        # Quiescence accounting (Task 30): incremented when a read-back is
        # enqueued, decremented when the consumer applies a non-None update.
        # /api/raw uses this to wait until no expected answers are in flight.
        self._outstanding_reads: int = 0
        # single_shot serialization + consumer-pause capture.
        self._single_shot_lock = asyncio.Lock()
        self._consumer_paused = False
        self._captured_frame: asyncio.Future[bytes] | None = None
        # Port state broadcasting (Task 33). Listeners get string state
        # changes: "connected" / "disconnected".
        self.port_state: str = "disconnected"
        self._port_listeners: list[Callable[[str], None]] = []
        # Ring buffer of unparseable frames for /api/debug/unknown.
        self.unknown_frames: deque[dict] = deque(maxlen=UNKNOWN_RING_SIZE)

    async def _enqueue_read(self, frame: bytes) -> None:
        self._outstanding_reads += 1
        await self.port.send(frame)

    async def start(self) -> None:
        self._stopping = False
        await self.port.open()
        self._consumer = asyncio.create_task(self._consume_frames())
        self._set_port_state("connected")
        if self._smeter_poll_s is not None:
            self._smeter_poll_task = asyncio.create_task(
                self._poll_loop(self._smeter_poll_s, (protocol.encode_read_smeter(),))
            )
        if self._status_poll_s is not None:
            self._status_poll_task = asyncio.create_task(
                self._poll_loop(self._status_poll_s, _STATUS_POLL_READS)
            )

    async def stop(self) -> None:
        self._stopping = True
        for task in (self._smeter_poll_task, self._status_poll_task):
            if task is not None:
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    pass
        self._smeter_poll_task = None
        self._status_poll_task = None
        # Cancel any in-flight reconnect attempt first so it doesn't fight us.
        if self._reconnect_task is not None and not self._reconnect_task.done():
            self._reconnect_task.cancel()
            try:
                await self._reconnect_task
            except asyncio.CancelledError:
                pass
        self._reconnect_task = None
        self._set_port_state("disconnected")
        if self._consumer is not None:
            self._consumer.cancel()
            try:
                await self._consumer
            except asyncio.CancelledError:
                pass
        self._consumer = None
        await self.port.close()

    # ---------- port state listeners ----------

    def add_port_listener(self, cb: Callable[[str], None]) -> None:
        self._port_listeners.append(cb)

    def remove_port_listener(self, cb: Callable[[str], None]) -> None:
        try:
            self._port_listeners.remove(cb)
        except ValueError:
            pass

    def _set_port_state(self, state: str) -> None:
        if state == self.port_state:
            return
        self.port_state = state
        for cb in list(self._port_listeners):
            try:
                cb(state)
            except Exception:
                pass

    def subscribe(self, callback: Callable[[dict], None]) -> None:
        self._subscribers.append(callback)

    def unsubscribe(self, callback: Callable[[dict], None]) -> None:
        try:
            self._subscribers.remove(callback)
        except ValueError:
            pass

    async def _consume_frames(self) -> None:
        while True:
            try:
                frame = await self.port.next_frame()
            except PortClosed:
                return
            # While a single_shot is in flight, route the next inbound
            # frame to its captured Future instead of applying it.
            if (
                self._consumer_paused
                and self._captured_frame is not None
                and not self._captured_frame.done()
            ):
                self._captured_frame.set_result(frame)
                continue
            # With AI disabled every inbound frame answers one of our reads,
            # so settle the counter even if the frame doesn't parse.
            if self._outstanding_reads > 0:
                self._outstanding_reads -= 1
            update = protocol.decode(frame)
            if isinstance(update, protocol.UnknownFrame):
                self.unknown_frames.append({
                    "ts": time.time(),
                    "hex": frame.hex(),
                })
            delta = self.state.apply(update)
            if delta is not None:
                for cb in list(self._subscribers):
                    try:
                        cb(delta)
                    except Exception:
                        pass

    async def set_span_khz(self, khz: int) -> None:
        await self.port.send(protocol.encode_set_span_khz(khz))
        await self._enqueue_read(protocol.encode_read_span())

    async def set_ref_level_db(self, db: float) -> None:
        await self.port.send(protocol.encode_set_ref_level_db(db))
        await self._enqueue_read(protocol.encode_read_ref_level())

    async def set_scope_mode(self, mode: protocol.ScopeMode) -> None:
        _require_enum(mode, protocol.ScopeMode)
        await self.port.send(protocol.encode_set_scope_mode(mode))
        await self._enqueue_read(protocol.encode_read_scope_mode())

    async def set_scope_speed(self, speed: protocol.ScopeSpeed) -> None:
        _require_enum(speed, protocol.ScopeSpeed)
        await self.port.send(protocol.encode_set_scope_speed(speed))
        await self._enqueue_read(b"SS00;")

    async def set_scope_peak(self, peak: protocol.ScopePeak) -> None:
        _require_enum(peak, protocol.ScopePeak)
        await self.port.send(protocol.encode_set_scope_peak(peak))
        await self._enqueue_read(b"SS01;")

    async def set_scope_marker(self, enabled: bool) -> None:
        await self.port.send(protocol.encode_set_scope_marker(enabled))
        await self._enqueue_read(b"SS02;")

    async def set_scope_color(self, color: int) -> None:
        await self.port.send(protocol.encode_set_scope_color(color))
        await self._enqueue_read(b"SS03;")

    async def _set_af_fft(
        self,
        afft_att: int | None = None,
        osc_att: int | None = None,
        osc_time_index: int | None = None,
    ) -> None:
        # SS07 Set carries all three fields; fill unspecified ones from the
        # current state so setting one doesn't clobber the others.
        cur = self.state.scope.af_fft
        frame = protocol.encode_set_af_fft(
            afft_att if afft_att is not None else (cur.afft_att or 0),
            osc_att if osc_att is not None else (cur.osc_att or 0),
            osc_time_index if osc_time_index is not None else (cur.osc_time_index or 0),
        )
        await self.port.send(frame)
        await self._enqueue_read(protocol.encode_read_af_fft())

    async def set_af_fft_att(self, afft_att: int) -> None:
        await self._set_af_fft(afft_att=afft_att)

    async def set_af_fft_osc_att(self, osc_att: int) -> None:
        await self._set_af_fft(osc_att=osc_att)

    async def set_af_fft_osc_time(self, osc_time_index: int) -> None:
        await self._set_af_fft(osc_time_index=osc_time_index)

    async def set_vfo_a_hz(self, hz: int) -> None:
        await self.port.send(protocol.encode_set_vfo_a_hz(hz))
        await self._enqueue_read(protocol.encode_read_vfo_a())

    async def set_vfo_b_hz(self, hz: int) -> None:
        await self.port.send(protocol.encode_set_vfo_b_hz(hz))
        await self._enqueue_read(protocol.encode_read_vfo_b())

    async def set_mode(self, mode: protocol.OperatingMode) -> None:
        _require_enum(mode, protocol.OperatingMode)
        await self.port.send(protocol.encode_set_mode(mode))
        await self._enqueue_read(protocol.encode_read_mode())

    async def _read_back_tuning(self, include_split: bool = False) -> None:
        await self._enqueue_read(protocol.encode_read_vfo_a())
        await self._enqueue_read(protocol.encode_read_vfo_b())
        await self._enqueue_read(protocol.encode_read_mode())
        if include_split:
            await self._enqueue_read(protocol.encode_read_split())

    async def set_band(self, band: protocol.Band) -> None:
        _require_enum(band, protocol.Band)
        # BS has no Read form per manual, but it moves VFO/mode/split.
        await self.port.send(protocol.encode_set_band(band))
        await self._read_back_tuning(include_split=True)

    async def swap_vfo(self) -> None:
        # SV has no Read form; both VFOs and the mode change under it.
        await self.port.send(protocol.encode_swap_vfo())
        await self._read_back_tuning()

    async def set_split(self, enabled: bool) -> None:
        await self.port.send(protocol.encode_set_split(enabled))
        await self._enqueue_read(protocol.encode_read_split())

    # ---------- RX DSP ----------

    async def set_preamp(self, setting: protocol.Preamp) -> None:
        _require_enum(setting, protocol.Preamp)
        await self.port.send(protocol.encode_set_preamp(setting))
        await self._enqueue_read(protocol.encode_read_preamp())

    async def set_attenuator(self, setting: protocol.Attenuator) -> None:
        _require_enum(setting, protocol.Attenuator)
        await self.port.send(protocol.encode_set_attenuator(setting))
        await self._enqueue_read(protocol.encode_read_attenuator())

    async def set_agc(self, setting: protocol.AgcSet) -> None:
        _require_enum(setting, protocol.AgcSet)
        await self.port.send(protocol.encode_set_agc(setting))
        await self._enqueue_read(protocol.encode_read_agc())

    async def set_nb(self, enabled: bool) -> None:
        await self.port.send(protocol.encode_set_nb(enabled))
        await self._enqueue_read(protocol.encode_read_nb())

    async def set_nb_level(self, level: int) -> None:
        await self.port.send(protocol.encode_set_nb_level(level))
        await self._enqueue_read(protocol.encode_read_nb_level())

    async def set_nr(self, enabled: bool) -> None:
        await self.port.send(protocol.encode_set_nr(enabled))
        await self._enqueue_read(protocol.encode_read_nr())

    async def set_nr_level(self, level: int) -> None:
        await self.port.send(protocol.encode_set_nr_level(level))
        await self._enqueue_read(protocol.encode_read_nr_level())

    async def set_manual_notch(self, enabled: bool) -> None:
        await self.port.send(protocol.encode_set_manual_notch(enabled))
        await self._enqueue_read(protocol.encode_read_manual_notch_state())

    async def set_manual_notch_freq_hz(self, freq_hz: int) -> None:
        await self.port.send(protocol.encode_set_manual_notch_freq_hz(freq_hz))
        await self._enqueue_read(protocol.encode_read_manual_notch_freq())

    async def set_auto_notch(self, enabled: bool) -> None:
        await self.port.send(protocol.encode_set_auto_notch(enabled))
        await self._enqueue_read(protocol.encode_read_auto_notch())

    async def set_contour(self, enabled: bool) -> None:
        await self.port.send(protocol.encode_set_contour(enabled))
        await self._enqueue_read(protocol.encode_read_contour_state())

    async def set_contour_freq_hz(self, freq_hz: int) -> None:
        await self.port.send(protocol.encode_set_contour_freq_hz(freq_hz))
        await self._enqueue_read(protocol.encode_read_contour_freq())

    async def set_apf(self, enabled: bool) -> None:
        await self.port.send(protocol.encode_set_apf(enabled))
        await self._enqueue_read(protocol.encode_read_apf_state())

    async def set_apf_freq_hz(self, freq_hz: int) -> None:
        await self.port.send(protocol.encode_set_apf_freq_hz(freq_hz))
        await self._enqueue_read(protocol.encode_read_apf_freq())

    async def set_if_shift_hz(self, shift_hz: int) -> None:
        await self.port.send(protocol.encode_set_if_shift_hz(shift_hz))
        await self._enqueue_read(protocol.encode_read_if_shift())

    async def set_filter_width(self, index: int) -> None:
        await self.port.send(protocol.encode_set_filter_width(index))
        await self._enqueue_read(protocol.encode_read_filter_width())

    # ---------- AF / RF gain + CLAR ----------

    async def set_af_gain(self, value: int) -> None:
        await self.port.send(protocol.encode_set_af_gain(value))
        await self._enqueue_read(protocol.encode_read_af_gain())

    async def set_rf_gain(self, value: int) -> None:
        await self.port.send(protocol.encode_set_rf_gain(value))
        await self._enqueue_read(protocol.encode_read_rf_gain())

    async def set_rx_clar(self, enabled: bool) -> None:
        await self.port.send(protocol.encode_set_rx_clar(enabled))
        await self._enqueue_read(protocol.encode_read_clar())

    async def snapshot(self) -> None:
        """Read every v1-tracked field once. Sequenced by the writer's gap."""
        for frame in _SNAPSHOT_READS:
            await self._enqueue_read(frame)

    async def _poll_loop(self, interval: float, frames: tuple[bytes, ...]) -> None:
        """Periodically enqueue reads so front-panel changes reach the UI.

        Skips ticks while disconnected (reconnect owns the port) and while a
        single_shot is in flight (its captured frame must be its own answer).
        """
        while True:
            await asyncio.sleep(interval)
            if self.port_state != "connected" or self._single_shot_lock.locked():
                continue
            try:
                for frame in frames:
                    await self._enqueue_read(frame)
            except PortClosed:
                continue

    # ---------- reconnect (Task 41) ----------

    def _on_port_fault(self, exc: Exception) -> None:
        """Called from RadioPort's writer/reader task when the serial dies."""
        if self._stopping:
            return
        if self._reconnect_task is not None and not self._reconnect_task.done():
            return  # already reconnecting
        self._set_port_state("disconnected")
        self._reconnect_task = asyncio.create_task(self._reconnect_loop())

    async def _reconnect_loop(self) -> None:
        """Retry port.reopen() until it succeeds; refresh state via snapshot."""
        while not self._stopping:
            try:
                await asyncio.sleep(self._reconnect_s)
                if self._stopping:
                    return
                # Tear down the old machinery (idempotent if already down).
                await self.port.close()
                if self._consumer is not None and not self._consumer.done():
                    self._consumer.cancel()
                    try:
                        await self._consumer
                    except asyncio.CancelledError:
                        pass
                # Bring the port back up.
                await self.port.open()
                self._consumer = asyncio.create_task(self._consume_frames())
                # Reads queued before the fault died with the old queue.
                self._outstanding_reads = 0
                # Probe: the serial backend opens lazily, so reopen()
                # "succeeds" even with the cable unplugged. Only an actual
                # answer from the radio proves the link is back.
                try:
                    await self.single_shot(b"FA;", timeout=self._probe_timeout_s)
                except (asyncio.TimeoutError, PortClosed):
                    await self.port.close()
                    continue
                # Refresh state.
                await self.snapshot()
                self._set_port_state("connected")
                return
            except asyncio.CancelledError:
                raise
            except Exception:
                # Reopen / snapshot failed; try again on next iteration.
                continue

    async def _wait_quiescence(self, timeout: float) -> None:
        """Poll until outstanding_reads drops to 0, or timeout elapses."""
        loop = asyncio.get_running_loop()
        deadline = loop.time() + timeout
        while self._outstanding_reads > 0:
            if loop.time() >= deadline:
                return  # defensive: best-effort wait
            await asyncio.sleep(0.01)

    async def single_shot(self, frame: bytes, timeout: float = 1.0) -> bytes:
        """Send `frame` and return the radio's next response frame.

        Used by /api/raw. Serializes against itself via a lock, waits for
        quiescence (no in-flight read-backs), then pauses the normal
        consumer for one frame so the answer reaches the caller instead
        of the state dispatcher.
        """
        async with self._single_shot_lock:
            await self._wait_quiescence(timeout=timeout)
            loop = asyncio.get_running_loop()
            self._captured_frame = loop.create_future()
            self._consumer_paused = True
            try:
                await self.port.send(frame)
                return await asyncio.wait_for(self._captured_frame, timeout=timeout)
            finally:
                self._consumer_paused = False
                self._captured_frame = None


_SNAPSHOT_READS: tuple[bytes, ...] = (
    # Scope
    b"SS05;", b"SS04;", b"SS06;", b"SS00;", b"SS01;", b"SS02;", b"SS03;", b"SS07;",
    # Tuning
    b"FA;", b"FB;", b"MD0;", b"ST;",
    # RX DSP
    b"PA0;", b"RA0;", b"GT0;",
    b"NB0;", b"NL0;", b"NR0;", b"RL0;",
    b"BP00;", b"BP01;",
    b"BC0;",
    b"CO00;", b"CO01;", b"CO02;", b"CO03;",
    b"IS0;", b"SH0;",
    # Meters + gain
    b"SM0;", b"AG0;", b"RG0;",
    # CLAR
    b"CF000;",
)

# Status poll: tuning state that changes at the front panel, plus the
# TX-side meters (ALC / PO / SWR) that only move while transmitting.
_STATUS_POLL_READS: tuple[bytes, ...] = (
    b"FA;", b"FB;", b"MD0;",
    b"RM4;", b"RM5;", b"RM6;",
)


def _require_enum(value, cls) -> None:
    if not isinstance(value, cls):
        raise TypeError(f"expected {cls.__name__}, got {type(value).__name__}")
