"""Tests for the pyserial-asyncio-backed SerialLike.

Uses a real asyncio.StreamReader (fed by hand) and a fake writer, so the
frame splitter, EOF handling, and open-once locking are exercised without
hardware.
"""
import asyncio

import pytest

from ft710ctl.radio.serialio import MAX_FRAME_BYTES, AsyncSerial, SerialGone


class FakeWriter:
    def __init__(self):
        self.data = b""
        self.closed = False

    def write(self, d: bytes) -> None:
        self.data += d

    async def drain(self) -> None:
        pass

    def close(self) -> None:
        self.closed = True


def make_serial(open_delay_s: float = 0.0):
    reader = asyncio.StreamReader()
    writer = FakeWriter()
    opens: list[int] = []

    async def opener():
        if open_delay_s:
            await asyncio.sleep(open_delay_s)
        opens.append(1)
        return reader, writer

    return AsyncSerial(opener=opener), reader, writer, opens


async def test_splits_frames_on_semicolon():
    ser, reader, _, _ = make_serial()
    reader.feed_data(b"FA014250000;MD03;")
    assert await asyncio.wait_for(ser.read_frame(), 1.0) == b"FA014250000;"
    assert await asyncio.wait_for(ser.read_frame(), 1.0) == b"MD03;"
    ser.close()


async def test_eof_raises_serial_gone():
    """Unplugging the USB cable must surface as an exception from
    read_frame(), not a silent forever-block."""
    ser, reader, _, _ = make_serial()
    reader.feed_data(b"FA014250000;")
    reader.feed_eof()
    assert await asyncio.wait_for(ser.read_frame(), 1.0) == b"FA014250000;"
    with pytest.raises(SerialGone):
        await asyncio.wait_for(ser.read_frame(), 1.0)
    # And again — the EOF condition is sticky, not one-shot.
    with pytest.raises(SerialGone):
        await asyncio.wait_for(ser.read_frame(), 1.0)
    ser.close()


async def test_read_exception_raises_serial_gone():
    ser, reader, _, _ = make_serial()
    pending = asyncio.create_task(ser.read_frame())
    await asyncio.sleep(0.01)  # let the read loop park
    reader.set_exception(OSError("device disappeared"))
    with pytest.raises(SerialGone):
        await asyncio.wait_for(pending, 1.0)
    ser.close()


async def test_concurrent_open_only_opens_once():
    """Reader and writer tasks both trigger the lazy open; the device must
    be opened exactly once (two opens on one tty interleave reads)."""
    ser, _, writer, opens = make_serial(open_delay_s=0.02)
    await asyncio.gather(ser.write(b"FA;"), ser.write(b"FB;"))
    assert opens == [1]
    assert writer.data == b"FA;FB;"
    ser.close()


async def test_oversize_junk_resyncs():
    """Line noise without a terminator must not grow the buffer forever."""
    ser, reader, _, _ = make_serial()
    reader.feed_data(b"\x55" * (MAX_FRAME_BYTES + 50) + b";")
    reader.feed_data(b"FA014250000;")
    first = await asyncio.wait_for(ser.read_frame(), 1.0)
    assert first.endswith(b";")
    assert len(first) <= MAX_FRAME_BYTES
    assert await asyncio.wait_for(ser.read_frame(), 1.0) == b"FA014250000;"
    ser.close()


async def test_close_cancels_reader_and_closes_writer():
    ser, reader, writer, _ = make_serial()
    reader.feed_data(b"FA014250000;")
    await asyncio.wait_for(ser.read_frame(), 1.0)
    task = ser._reader_task
    ser.close()
    await asyncio.sleep(0.01)
    assert task.done()
    assert writer.closed
