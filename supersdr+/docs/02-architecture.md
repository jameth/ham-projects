# 02 — Architecture

All references are `utils_supersdr.py` unless noted.

## Class inventory

| Class / function | Lines | Role |
|---|---|---|
| `flags` | 116-141 | Global UI/state flags as *class-level* attributes (a namespace, effectively globals) |
| `audio_recording` | 144-172 | Buffers PCM to a list, writes `supersdr_<UTC>.wav` on stop |
| `dxcluster` | 175-330 | Telnet client for DX cluster (`dxfun.com:8000` hardcoded); parses/ages spots; own thread |
| `filtering` | 333-348 | Windowed-sinc (Blackman) FIR lowpass used as the audio interpolation filter |
| `memory` | 351-391 | 10-slot cyclic freq/mode memory, `pickle` persistence (`supersdr.memory`) |
| `kiwi_list` | 394-547 | `kiwi.list` server file (`HOST;PORT;PASSWORD;COMMENTS`) + Tk picker dialog |
| `kiwi_sdr` | 550-590 | One-shot HTTP GET of `http://host:port/status` (user count, offline, GPS...) |
| `kiwi_waterfall` | 592-898 | WF websocket, zoom/span/bin math, spectrum decode, scrolling `wf_data` buffer; own thread |
| `kiwi_sound` | 901-1186 | SND websocket, AGC params, RSSI, resampling, sounddevice callback; own thread |
| `start_audio_stream` | 1188-1215 | Spawns `kiwi_sound.run`, prefills jitter buffer, opens `sounddevice.OutputStream` |
| `cat` | 1218-1298 | rigctld TCP **client**: `\get_freq`, `\set_freq`, `\get_mode`, `\set_mode <M> 2400`, `\get_vfo`, `\get_ptt` |
| `get_auto_mode` | 1303-1318 | Hardcoded HF band-plan table → USB/LSB/CW/AM by frequency |
| `eibi_db` | 1321-1360 | Loads `eibi.csv` into freq-indexed dicts; `get_stations(start, end)` per WF span |
| `display_stuff` | 1363-1826 | All pygame rendering: layout, colormap, text, waterfall/scope, S-meter, overlays |
| `logger` | 1829-2093 | QSO log (Tk dialogs, `log.sdr` flat file, optional QRZ lookup) |
| `beacons` | 2096-2129 | NCDXF/IARU beacon schedule (18 beacons, 3-min cycle) computed from UTC |

`supersdr.py` owns everything else: startup, the event loop, all key/mouse handling,
the sync state machine, RSSI smoothing, and the toast-message system — as bare module
globals, no App class.

## Threading model

Four threads, **zero locks anywhere in the repo**:

1. **Main thread** — pygame event loop, all rendering, CAT polling, and manually
   pumped Tk dialogs (`main_dialog.update()` per frame instead of `mainloop()`).
2. **`kiwi_waterfall.run()`** (879-898, daemon) — owns the WF socket; mutates
   `wf_data`, `wf_color`, clip levels. Main thread reads these unsynchronized.
3. **`kiwi_sound.run()`** (1150-1186, daemon) — owns the SND socket; pushes chunks
   into `audio_buffer` (a `queue.Queue`, the one safe cross-thread handoff).
4. **PortAudio callback thread** — sounddevice invokes `kiwi_sound.play_buffer`
   (1106-1148); it calls blocking `Queue.get()` inside the realtime callback.

Plus an optional `dxcluster.run()` daemon thread. Cross-thread signaling is by plain
bool attributes (`terminate`, `flags.*`); teardown "synchronization" is `time.sleep(1)`
instead of `Thread.join()` (supersdr.py:757, 1094). Works because of the GIL and
single-writer patterns, but any fork adding heavier processing of `wf_data` should add
locking or copy-on-read: the scroll write `wf_data[1:,:] = wf_data[0:-1,:]` (896) can
race the render read and tear a frame.

## Waterfall data flow

1. `run()` pulls one `W/F` frame → `receive_spectrum()` (780-785) strips a 16-byte
   header, reinterprets bytes as `uint8` → `float32`.
2. LINRAD-style averaging: with `averaging_n > 1`, N spectra are collected in
   `avg_spectrum_deque` and `np.mean`ed before display (the G/H keys).
3. `spectrum_db2col()` (787-813): dB calibration `wf_db = -(255-wf) - 13 + 3*zoom`;
   bin 0 patched from bin 1 (known-bad first bin); auto clip levels via
   `np.percentile(wf_db, [40, 100])` when auto-scaling; normalize to 0-255.
4. New line goes through `wf_data_tmp` (3-deep deque jitter buffer), then `wf_data`
   scrolls down one row by full-array copy (O(height×bins) per frame — not a ring buffer).
5. Render side (supersdr.py:927-934), throttled to every `min(5, averaging_n)` frames:
   `pygame.surfarray.make_surface(wf_data.T)` → 8-bit palettized surface →
   `set_palette(palRGB)` ("cutesdr" ramp built in `create_cm`, 1391-1412) →
   `smoothscale` to window width.

The **spectrum scope is derived from the waterfall's post-quantization color buffer**,
not fresh dB data: `plot_spectrum` (1669-1691) averages the last 15 `wf_data` rows of
0-255 palette values. Fine visually; wrong source if a fork wants calibrated dB traces.

## Audio data flow

1. `run()` reads `SND` frames → `process_audio_stream()` (1044-1076): unpack flags
   (ADC overflow bit), sequence, S-meter (`rssi = 0.1*smeter - 127`), then payload as
   **big-endian int16 PCM** (compression is always disabled, see doc 03).
2. Sample-rate drift compensation (1049-1052): Kiwi's true rate isn't exactly 12 kHz,
   so periodically an extra frame is read to catch up, based on
   `run_index * delta_t * SAMPLES_PER_FRAME / KIWI_RATE`.
3. A manual jitter-buffer state machine in `run()` uses wall-clock ms deltas and
   `total_delay_ms` to detect lateness (`late_flag`, drops chunks, prints `!`) and
   refill the queue to `FULL_BUFF_LEN` before resuming.
4. `play_buffer` (PortAudio thread): pop chunk → volume → upsample 12 kHz→48 kHz by
   zero-stuffing (`buf[::ratio] = samples`) + windowed-sinc FIR interpolation with
   `n_tap-1` samples of history carried across calls (`old_buffer`); non-integer
   ratios (wideband Kiwis) go through `scipy.signal.resample_poly`. L/R balance is a
   squared-gain pan (not a -3 dB pan law). Cast to int16 stereo out.
5. **AGC is server-side.** The client only sends `SET agc=...` params (thresh/decay/
   gain via keys 1/2) — no client DSP for AGC.
6. **Mute-on-TX is a heuristic**, implemented in `play_buffer` (1141-1147): if
   RSSI > -20 dBm (`max_rssi_before_mute`), zero the output for 15 callbacks. It
   assumes your TX overloads the Kiwi. `cat.get_ptt()` exists (1253-1259) but is
   **never called** — real PTT-driven mute is an easy fork win (and open issue #13).

## S-meter

Raw per-frame RSSI from the SND header; smoothing lives in supersdr.py:936-947:
linear fast attack (`min(Δ/5, 3)` per frame), exponential decay tied to the AGC decay
setting, plus a slow peak (`max` over 20-frame history) driving the analog gauge
(`s_meter_draw`, 1607-1667, trig-drawn dial with magic-number geometry).

## Rendering pipeline

- Fixed vertical stack computed once from window width (1370-1389): top bar 23 px,
  spectrum 40% of remainder, tune bar 23 px, waterfall 60%, bottom bar 20 px.
- Fonts: module-level `pygame.freetype` singletons (Terminus TTF, 6 sizes, 106-113).
- Text: `update_textsurfaces` (1414-1499) builds a dict of positional tuples per frame
  (fragile: optional bg color at index 5 guarded by bare try/except).
- Overlay layers `plot_eibi` / `plot_memories` / `plot_dxcluster` / `plot_beacons`
  each **reimplement the same label collision-avoidance logic** — a copy-paste family
  begging for one shared helper.
- Modal boxes (help, freq entry, toasts) render inline over the surface; Tk windows
  (server picker, logger) are separate OS windows pumped manually from the main loop.
