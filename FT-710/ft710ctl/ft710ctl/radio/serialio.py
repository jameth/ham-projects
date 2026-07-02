"""Stream-backed SerialLike with frame splitting and EOF detection.

The opener is injected so tests (and alternative transports) can supply a
(StreamReader, StreamWriter) pair; production wires it to
serial_asyncio.open_serial_connection.
"""
from __future__ import annotations

import asyncio
from typing import Awaitable, Callable, Tuple

# Longest legal CAT frame is far below this; anything bigger is line noise.
MAX_FRAME_BYTES = 256

# Sentinel queued by the read loop on EOF/error to wake read_frame().
_GONE: object = object()

Opener = Callable[[], Awaitable[Tuple[asyncio.StreamReader, "asyncio.StreamWriter"]]]


class SerialGone(Exception):
    """The serial connection hit EOF or a read error (e.g. USB unplug)."""


class AsyncSerial:
    def __init__(self, opener: Opener):
        self._opener = opener
        self._reader: asyncio.StreamReader | None = None
        self._writer = None
        self._inbound: asyncio.Queue = asyncio.Queue()
        self._reader_task: asyncio.Task | None = None
        # Serialize the lazy open: RadioPort's reader and writer tasks both
        # race here on first use; opening the tty twice interleaves reads.
        self._open_lock = asyncio.Lock()

    async def _ensure_open(self) -> None:
        async with self._open_lock:
            if self._writer is not None:
                return
            reader, writer = await self._opener()
            self._reader = reader
            self._writer = writer
            self._reader_task = asyncio.create_task(self._read_loop())

    async def _read_loop(self) -> None:
        assert self._reader is not None
        buf = bytearray()
        try:
            while True:
                chunk = await self._reader.read(64)
                if not chunk:  # EOF: device went away
                    await self._inbound.put(_GONE)
                    return
                for b in chunk:
                    buf.append(b)
                    if b == ord(";"):
                        await self._inbound.put(bytes(buf))
                        buf = bytearray()
                    elif len(buf) >= MAX_FRAME_BYTES:
                        buf = bytearray()  # drop noise, resync at next ";"
        except asyncio.CancelledError:
            raise
        except Exception:
            await self._inbound.put(_GONE)

    async def write(self, data: bytes) -> None:
        await self._ensure_open()
        assert self._writer is not None
        self._writer.write(data)
        await self._writer.drain()

    async def read_frame(self) -> bytes:
        await self._ensure_open()
        item = await self._inbound.get()
        if item is _GONE:
            # Sticky: re-arm for any other waiter, then raise so the
            # RadioPort reader faults and reconnect kicks in.
            await self._inbound.put(_GONE)
            raise SerialGone("serial connection lost")
        return item

    def close(self) -> None:
        if self._reader_task is not None:
            self._reader_task.cancel()
        if self._writer is not None:
            self._writer.close()
