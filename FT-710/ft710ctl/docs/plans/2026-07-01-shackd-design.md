# shackd — Station Server Design

2026-07-01. Output of the brainstorming session following the SuperSDR deep dive
(`ham/supersdr+/docs/`). Validated section by section.

## What it is

**shackd** is a home station server: one Python daemon on a machine wired to the
FT-710, providing complete rig control plus KiwiSDR waterfall and RX audio through a
single web UI, used identically at the rig-chair PC and remotely. It evolves from
**ft710ctl** (this repo) — the rename to shackd is the first task of M1.

Lineage: SuperSDR (KiwiSDR panadapter + CAT sync concepts; author granted permission
to use its code directly), HamMixer by CT7BAC (station-server shape, delay-synced
audio mixing, PTT safety concepts), ft710ctl (working native-CAT web panel, the
codebase this grows from).

## Decisions

| Decision | Choice | Rationale |
|---|---|---|
| Base code | Evolve ft710ctl in place | Keeps working serial layer, tests, history live |
| Platforms | Linux + Windows | Pure-Python deps; daemon never touches OS audio in M1 (browser plays via Web Audio); reference deployment is a dedicated always-on Linux box |
| Kiwi path | Daemon proxies the Kiwi | One origin; TX-mute/averaging/mixing server-side; browser stays simple |
| CAT layer | Native Yaesu CAT (existing) | Beats hamlib: AI push later; can set DSP width, which hamlib couldn't |
| Frontend | Vanilla JS, no build step | Proven in ft710ctl; waterfall is canvas either way |
| Remote access | VPN only (user's existing L2VPN into the home net) | No auth/TLS code to own; daemon binds to the LAN; remote devices appear on it via VPN |
| SuperSDR code | May be ported directly | Author's permission; candidates: dB calibration, cutesdr colormap, band plan, FIR design, EIBI loader |

## Architecture

```
FT-710 ──USB serial──┐
                     ├── shackd ──HTTP/WS──> browsers (rig chair, LAN, VPN)
KiwiSDR ──websocket──┘
```

Three domains joined by an in-process pub/sub bus; no cross-domain imports except
bus messages and typed state objects.

```
shackd/
  __main__.py        CLI: --serial-port, --kiwi host:port:password, --bind, config file
  config.py          persisted settings (TOML): rig port, kiwi list, UI prefs
  bus.py             tiny pub/sub: rig state, sdr state, TX events
  rig/               ft710ctl's radio package (protocol, commands, serialio, port, state)
                     + tx_state: TX/RX flag published to the bus
  sdr/
    kiwi_client.py   websocket client: handshake, auth, keepalive, reconnect
    waterfall.py     W/F decode, optional server-side averaging, line fan-out
    audio.py         SND decode (PCM), TX-mute gate, frame fan-out
  web/
    server.py        FastAPI: REST (state/config) + WS (JSON deltas, binary streams)
    static/          index.html, app.js modules, style.css
tests/               existing suite + fake_kiwi.py protocol simulator
```

Platform notes: serial port name is just a config string (`COM5` vs `/dev/ttyUSB0`);
service packaging is systemd on Linux, startup task/NSSM on Windows. M2's rig-audio
capture uses `sounddevice` (PortAudio), preserving cross-platform.

## Data flow

**Waterfall**: Kiwi W/F frame → strip header, dB calibration (`-(255-b) - 13 + 3*zoom`,
per `supersdr+/docs/03`) → optional server-side line averaging (LINRAD-style,
configurable) → binary WS fan-out (header + Uint8Array of bins) → browser canvas
scrolls and applies the colormap client-side (palette = pure UI preference).

**Audio**: SND frame → PCM + RSSI decode → mute gate → binary WS fan-out → browser
`AudioWorklet` with an **adaptive jitter buffer** (start ~3 frames ≈ 128 ms; grow on
underruns, shrink when margin unused — automating the `-b 1` field lesson). RSSI
rides along for the S-meter.

**Tuning sync (two-way, M1)** — covers **frequency, mode, and passband width**:
- Browser intent (`{op:"tune", ...}`) → daemon applies to both rig (CAT) and Kiwi.
- Rig-side changes (VFO turn, mode button, width knob) detected by polling now / AI
  push later → bus → Kiwi retune + UI delta.
- Mode: rig-authoritative; Kiwi demodulator follows; UI sets both.
- Width: FT-710 DSP width read via CAT → mapped to Kiwi low/high cut per mode (CW
  centered on pitch); UI passband drag adjusts the Kiwi independently when wanted,
  and native CAT allows pushing width back to the rig (SuperSDR/hamlib could not).
- One "tuning intent" handler regardless of source — not per-frame flag checks.

**TX mute**: rig publishes `tx=True` → audio gate zeroes Kiwi frames until
`tx=False` + ~500 ms hang. Server-side, identical for all clients. AI push (below)
makes detection near-instant; polling fallback bounds it at one poll cycle. (M1
observes TX only — CW is keyed by other means; PTT *control* is M3.)

**AI push (M2)**: turn on the FT-710's auto-information mode so the radio announces
freq/mode/width/TX changes instead of being polled. Requires reworking the serial
read loop into a demultiplexer: unsolicited AI frames route to the state model while
replies still match pending requests. Polling remains as fallback. Verify against
the CAT manual which changes AI actually broadcasts; if TX state is not pushed, keep
a fast dedicated TX poll. In M1, mute latency is mitigated by polling TX state on
its own fast cycle (~100-250 ms) rather than the 1 s meter poll.

## Error handling

- **Partial availability is normal**: daemon serves whatever is reachable; each
  subsystem owns its reconnect loop (serial probe-verified reconnect exists; Kiwi
  gets exponential backoff) and publishes health the UI shows honestly.
- **Kiwi specifics**: `/status` pre-check with timeout (reject full/offline with a
  visible reason); `MSG badp=1` surfaced as "wrong password"; keepalives on both
  streams.
- **Slow clients**: per-client bounded queues; a lagging browser drops its own
  oldest frames (audio restarts at the jitter buffer) without affecting others.
- **Mute failure bias**: if rig state goes unknown mid-TX (serial drop), the gate
  holds last state rather than unmuting blind.
- **Config errors** fail fast with a plain message. Narrow exceptions throughout —
  no SuperSDR-style bare `except:`.

## Testing

- `fake_kiwi.py` beside `fake_serial.py`: in-process websocket server speaking the
  doc-03 protocol with synthetic W/F and SND data — full daemon path under pytest
  with no radio, no network.
- Golden tests pin binary parsers with captured real frames as fixtures.
- Explicit mute-gate timing tests (TX edge → first zeroed frame; hang release;
  stale-state hold).
- Browser: SMOKE.md checklist pattern, extended; no JS test framework unless needed.
- CI: pytest on Linux and Windows.

## Milestones

- **M1 — SuperSDR replacement**: Kiwi proxy (waterfall + RX audio), canvas waterfall
  with click-to-tune, two-way freq/mode/width sync, TX-detect Kiwi mute (fast TX
  poll), adaptive jitter buffer, config file, Linux + Windows. Done when a full
  operating session at the rig chair happens with SuperSDR closed.
- **M2 — station server**: AI push replacing polling (with polling fallback), FT-710
  USB-codec RX audio, dual audio in browser with balance/mix and HamMixer-style
  delay alignment, verified remote session over the VPN from a phone.
- **M3 — full remote op**: PTT control with heartbeat + TX watchdog, TX audio
  uplink, voice/CW memories, EIBI/DX-cluster overlays, logging integration.
- **M4 — station eyes**: webcam feed of the rig's front panel/screen in the web UI,
  served by the daemon (USB camera on the station box; MJPEG stream as the simple
  cross-platform baseline, WebRTC only if latency/bandwidth demands it). Gives
  remote sessions visual confirmation of the radio's actual state — the trust
  anchor for everything CAT reports.

**YAGNI (deferred until proven needed)**: multi-rig support, hamlib backend, second
Kiwi RX, app-level auth, waterfall recording.
