# 03 — KiwiSDR Protocol (as implemented by SuperSDR)

SuperSDR opens **two independent websocket connections** per Kiwi server — one for
waterfall (`W/F`), one per audio receiver (`SND`) — and reimplements the protocol
directly in `utils_supersdr.py` against low-level framing helpers. The vendored
reference implementation (`kiwi/client.py`, from jks-prv/kiwiclient) is unused but is
the best documentation of the full protocol surface (ADPCM, squelch, NB, IQ mode...).

## Connection and handshake

- URL: `ws://<host>:<port>/<unix-timestamp>/<W/F|SND>` — plain RFC 6455/HyBi-13.
- Handshake via `kiwi/wsclient.py` `ClientHandshakeProcessor` (wsclient.py:241-393),
  then the raw socket is wrapped in `mod_pywebsocket.stream.Stream` with
  `mask_send=True, unmask_receive=False`.
- Waterfall setup: utils_supersdr.py:719-742. Audio setup: 958-983. Both `kiwi_sound`
  instances share the waterfall's timestamp base for their URIs (963-965).
- Auth is in-band, first message: `SET auth t=kiwi p=<password>`. Bad password →
  `MSG badp=1` (SuperSDR does not explicitly check this; kiwi/client.py:326 does).
- Out-of-band, before connecting: HTTP GET `http://host:port/status` (`kiwi_sdr`,
  550-590) to check `users/users_max`, `offline`, `gps`, `freq_offset`.

## Message framing

Every frame starts with a 3-byte ASCII tag:

| Tag | Type | Content |
|-----|------|---------|
| `MSG` | text | space-separated `key=value` server metadata |
| `SND` | binary | audio frame |
| `W/F` | binary | one waterfall line |

Key `MSG` params consumed: `center_freq`, `wf_fft_size`, `wf_fps`, `zoom_max` (WF,
677-690); `audio_init`, `audio_rate`, `sample_rate` (SND, 988-994).

## SND binary frame

```
offset 0   "SND"
offset 3   flags      <B   bit 1 = ADC overflow
offset 4   seq        <I   little-endian
offset 8   smeter     >H   big-endian; rssi_dBm = 0.1*smeter - 127
offset 10  payload
```

SuperSDR always sends `SET compression=0`, so the payload is raw **big-endian int16
PCM** (`dtype='>h'`, 1072) at the Kiwi rate (12 kHz typical). The Kiwi default when a
client doesn't opt out is IMA ADPCM (4-bit, 2 samples/byte) — decoder available in
kiwi/client.py:33-87 if a fork ever wants the ~4x bandwidth saving.

## W/F binary frame

SuperSDR strips a flat 16-byte header and reads the rest as `uint8` dB bins
(receive_spectrum, 780-785; the comment notes this also discards the first bin).
The reference client parses it properly: 1 skip byte + `x_bin_server, flags_x_zoom,
seq = struct.unpack('<III', ...)` (kiwi/client.py:470-482), then optionally
ADPCM-decodes (with a 10-byte tail drop). Since SuperSDR sends `SET wf_comp=0`,
raw bytes are correct for it. dB recovery: `dBm = -(255 - byte) - 13 + 3*zoom`.

## SET commands used

Waterfall stream (741-742, 753-758, 830-845):

```
SET auth t=kiwi p=<pw>
SET zoom=<z> start=<counter>     counter = round(start_kHz/30000 * 2^MAX_ZOOM * WF_BINS)
SET maxdb=-10 mindb=-110
SET wf_speed=4
SET wf_comp=0
SET interp=13
SET keepalive
```

Audio stream (976-980, 1023, 1094):

```
SET auth t=kiwi p=<pw>
SET mod=<usb|lsb|cw|am> low_cut=<Hz> high_cut=<Hz> freq=<kHz>
SET compression=0
SET ident_user=SuperSDR
SET OVERRIDE inactivity_timeout=1000
SET agc=<on> hang=<h> thresh=<t> slope=<s> decay=<d> manGain=<g>
SET AR OK in=<kiwi_rate> out=<audio_rate>
SET keepalive
```

Keepalives are sent after **every** received WF line (847-848) and audio frame
(1094-1095); the server drops inactive streams otherwise.

## What a reimplementation needs

The bespoke part is only: the URI scheme, `SET` command vocabulary, the two binary
headers above, and the zoom/start counter math. All of `mod_pywebsocket/` +
`kiwi/wsclient.py` (~2,500 lines) is replaceable by the modern `websockets` package
(`websockets.sync.client.connect` for a like-for-like threaded design, or asyncio).
