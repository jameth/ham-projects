# 05 — Roadmap / Design Inputs

**Direction, final form (updated 2026-07-02): this document now serves TWO projects.**

1. **shackd** (https://github.com/jameth/shackd, standalone repo) — the independent
   station-server project inspired by SuperSDR/HamMixer. Decided 2026-07-01; M1 was
   built 2026-07-01..02. For shackd, this doc was design input: the bug list a
   "don't repeat these" checklist, tier 3 its starting architecture, the feature
   items its requirements. That transfer is complete; shackd no longer depends on
   this doc.
2. **The supersdr+ fork** (this folder's future) — an actual fork/upgrade of
   SuperSDR in the traditional sense: take mcogoni/supersdr, fix and modernize it
   as itself (pygame app and all). For the fork, the sections below are the direct
   work queue: "Blockers for running today" first (Python 3.13+ chunk-module crash),
   then the latent-bug table, then modernization tiers 1-2 (compat fixes; websocket
   stack replacement). Tier 3 and the "Larger feature directions" belong to shackd,
   not the fork — keep the fork true to SuperSDR's shape.

**Licensing (resolved 2026-07-01): the author granted permission to use SuperSDR
code directly.** For publishing a fork, document that permission in the fork's
README (or better, ask Marco to add a license upstream) — see the history section
below.

Findings from static review (not yet runtime-verified).

## Blockers for running today

1. **Python 3.13+ crash** (upstream issue #21): stdlib `chunk` module removed;
   pulled in via `kiwi/wavreader.py`. Fix: vendor the tiny chunk reader or drop
   `wavreader` (it's only for the unused kiwi/client.py WAV path — verify import chain).
2. `optparse` still works but is soft-deprecated; `pygame`/`sounddevice` must be
   installed (not in Arch repos for 3.14 by default — use a venv).

## Latent bugs found during review

| Bug | Where | Detail |
|---|---|---|
| SUB RX reconnects to the *old* server | supersdr.py:129 vs 789 | `kiwi_host2/port2/password2` are set once at startup and never updated by the Q-key server change; pressing Y afterwards connects the SUB to the original server |
| Server reconnect resets mode to startup value | supersdr.py:775, 783 | rebuild uses the stale module-global `radio_mode` captured at launch, discarding session mode changes |
| `cat.__init__` half-constructs on failure | utils_supersdr.py:1228-1234 | early `return` from `__init__` leaves attributes unset; callers survive only via blanket try/except |
| DX cluster reconnect `NameError` | utils_supersdr.py:211 | bare `sleep(5)` — only works if some wildcard import happens to provide `sleep`; retry path likely broken |
| `eibi_db` with missing CSV | utils_supersdr.py:1321-1345 | warns but leaves dicts unset → later `AttributeError` on `get_stations` |
| Stale `wf_height` after window resize | supersdr.py:47-48, 952 | captured once, still passed to `draw_lines` after VIDEORESIZE updates `disp.DISPLAY_*` |
| Blocking `Queue.get()` in audio callback | utils_supersdr.py:1117-1119 | PortAudio realtime thread can stall if the recv thread dies |
| README says M mutes | README.md:21 | M toggles the S-meter; mute is SHIFT+V |
| HTTP status fetch has no timeout | utils_supersdr.py:564 | unresponsive Kiwi hangs startup |

Dead code: `cat.get_ptt()` (never called), `kiwi/client.py` + `worker.py` + the
rigctld *server* in `kiwi/rigctld.py` (all orphaned), `mod_pywebsocket/util_backup.py`,
`change_passband` duplicated on both kiwi classes (waterfall copy unused), the `jet`
colormap branch, `T`/`SHIFT+W` key handlers, module globals `run_index_automode`,
`dx_cluster_msg`, `rssi_smooth_hist`, 14 tracked `.pyc` files, Python 2 shims.

## Licensing constraint (decide before writing code)

No license on the SuperSDR-authored code (see doc 01). Realistic paths:

- **Upstream PRs** — fixes like PTT mute, Py3.13 support, README corrections are
  uncontroversial contributions. Repo is dormant though (no merges since 2023).
- **Ask for a license** — an issue politely requesting MIT/GPL would unblock a public fork.
- **Clean-room-ish rewrite** — the protocol (doc 03) and the architecture ideas are
  freely reusable; jks-prv/kiwiclient provides an independently licensed protocol
  reference. This is the safe path for a published project.

## Modernization options, smallest to largest

1. **Compat fixes only**: Python 3.13/3.14 support, add timeouts, fix the latent bugs
   above, `requirements.txt`, migrate optparse → argparse. Keeps architecture intact.
2. **Replace the websocket stack**: `websockets` (sync client) replaces
   `mod_pywebsocket/` + `kiwi/wsclient.py` — removes ~2,500 vendored lines. The
   KiwiSDR `SET`/`SND`/`W/F` protocol layer (small) is all that needs porting.
3. **Structural refactor** (if altering seriously): break the two-file star-import
   design into an app object with (a) input → typed intents, (b) session state owning
   kiwi/CAT objects and sync flags, (c) a renderer that only reads. Convert the
   class-attribute-as-state pattern (`flags`, `kiwi_waterfall`, `display_stuff`) to
   instance state; add locks or copy-on-read for `wf_data`; `Thread.join()` instead of
   `sleep()`; narrow the bare `except:`s.
4. **Cherry-pick as inspiration** (no fork): the most reusable pieces are the
   protocol notes (doc 03), the LINRAD-style averaging approach, the auto-clip
   percentile scaling, the drift-compensation + jitter-buffer scheme, the palettized
   8-bit waterfall render trick (`surfarray` + `set_palette` — very fast), and the
   three-way WF/RX/CAT sync model.

## Quick feature wins a fork could ship

- **Adaptive audio jitter buffer.** The current buffer is a fixed `-b/--buffer` frame
  count (default 10; `FULL_BUFF_LEN`, utils_supersdr.py:917) filled completely before
  playback starts and kept full thereafter — a permanent latency floor of
  `buffer × 42.7 ms` (512 samples @ 12 kHz per frame), ~430 ms at the default, vs the
  near-realtime KiwiSDR browser client. Underrun recovery is all-or-nothing: after a
  late-stream event (`!` on console, utils_supersdr.py:1171-1174) it refills the queue
  to full (1180-1184), snapping latency back to maximum. Confirmed in field testing
  (Windows, remote Kiwi, 2026-07): SuperSDR audio lags the browser client noticeably
  at defaults; even `-b 1` (the floor, `max(1, buffer_len)`, ~43 ms) proved desirable
  on a stable path in the same test setup. A fork should replace the
  fixed size with an adaptive target — grow on repeated underruns, shrink when the
  occupancy margin goes consistently unused — which is what the browser client
  effectively does. Same robustness, near-browser latency.
- **Threaded, leaner CAT polling.** There is no CLI knob for VFO poll rate; the CAT
  sync branch runs once per rendered frame (supersdr.py:882-890), so `-r/--fps`
  (default 30) is the implicit cap. Worse, each steady-state poll makes **three
  blocking rigctld round trips on the main thread**: `get_mode()`, then `get_freq()`
  which internally calls `get_vfo()` first (utils_supersdr.py:1279-1281). Effective
  VFO update rate is `1/(3 × rig response time)`, and a slow serial link stalls
  rendering too. Workarounds today: max out the radio's CAT baud rate and match it
  with `rigctld -s`, run rigctld on the same host, raise `-r`. Fork fix: move CAT
  polling to its own thread like the waterfall/audio streams, poll `get_freq` alone
  as fast as the rig answers, and demote `get_mode`/`get_vfo` to ~1 Hz — VFO tracking
  then feels immediate at any frame rate.
- PTT-driven mute via the already-written `cat.get_ptt()` (open issue #13) instead of
  the RSSI > -20 dBm heuristic.
- Band-hop shortcuts (open issue #5); colormap cycling at runtime (plumbing exists).
- IMA ADPCM audio (decoder sits unused in kiwi/client.py) → ~4x less bandwidth to
  remote Kiwis.
- Calibrated dB spectrum trace (read fresh dB data instead of the quantized WF buffer).
- Replace pickle memory file with JSON.

## Project vision (2026-07)

A **home station server** attached to the main rig providing complete rig control,
usable identically from the rig-chair PC (local) and remotely (web access from
anywhere, including mobile), that combines an external KiwiSDR or other web SDR for
waterfall and RX audio. Local-first: full function with no internet dependency;
remote access is the same UI served over the network.

Reference project: **HamMixer** by Pedro Silva CT7BAC (ct7bac.com) — closed
freeware, Windows-only, Icom/CI-V-first (Yaesu FT-710 support only "in development"),
single-purpose native apps. It independently arrived at the same three-part shape
(home server + desktop client + mobile client), which validates the architecture.
Concepts worth adopting from it:

- **Delay-synchronized dual-channel audio mixing** — rig audio and KiwiSDR/WebSDR
  audio mixed with automatic latency alignment. The killer concept for this project:
  it turns the Kiwi from "second receiver you switch to" into a blended companion of
  the rig's own RX. (Directly relevant to the jitter-buffer latency work above — the
  mixer needs measured, controllable stream delays.)
- **PTT safety for remote TX**: heartbeat that releases PTT within seconds of client
  disconnect, plus an absolute TX watchdog timer. Non-negotiable for any remote path
  that can key a transmitter.
- **Single-client CAT arbitration** — one writer to the rig at a time, enforced
  server-side, to prevent CAT command collisions (or a broader "one controller,
  N observers" model).
- **Encrypted remote transport** (HamMixer: TLS control + AES audio). For a web app
  this is TLS + real authentication; see security note below.
- Station niceties that fall out of server-side design: voice keyer memories, CW
  macros/text-to-Morse, audio DSP chain (EQ/compressor/gate), ADIF logging.

Gaps HamMixer leaves that this project fills: Linux/macOS support, Yaesu-first
(FT-710), open architecture, browser-based client (no installed apps), and using a
remote Kiwi as the panadapter rather than requiring a rig with scope output.

**Security note (remote access):** avoid bare port forwarding for something that can
key a transmitter and expose a CAT channel. Prefer a WireGuard/Tailscale overlay, or
at minimum TLS with real authentication in front of the web UI, plus the PTT
watchdog regardless of transport.

### Candidate base: ft710ctl (existing project)

`ham/FT-710/ft710ctl/` — the user's working "local web control panel for the Yaesu
FT-710" (~2,000 lines + 9-file test suite, active as of June 2026). Not a locked-in
stack, but a strong head start; evaluate at the brainstorming session.

- Stack: FastAPI + uvicorn (asyncio), pyserial-asyncio, vanilla JS/HTML/CSS frontend.
  Python ≥3.11, pytest with a fake-serial harness.
- Already implements the station-server patterns docs/05 calls for: WebSocket state
  sync (snapshot on connect + deltas pushed on change, request_id acks —
  server.py:159-218), typed CAT command layer (radio/protocol.py 818 lines,
  commands.py 475 lines), serial auto-reconnect with probe-verified health, S-meter
  polling at 250 ms, VFO/mode + TX meters (ALC/PO/SWR) at 1 s.
- Design difference vs the roadmap's assumption: ft710ctl speaks **native Yaesu CAT
  over serial**, not hamlib rigctld. For a Yaesu-first personal project native CAT is
  arguably better (tighter control, access to FT-710 AI push mode which polling-only
  rigctld can't match); hamlib could become an optional second backend for other rigs
  later. The rigctld *client* option remains relevant only if multi-rig support ever
  matters.
- Its README notes AI (auto-information) push is off in v1, polling instead — turning
  AI on is the native-CAT answer to the VFO-update-speed problem (radio pushes
  changes; no poll loop at all).
- Missing for the full vision (i.e., the new work): Kiwi waterfall + audio client,
  audio streaming/mixing, PTT heartbeat/watchdog, auth/TLS for remote, mobile layout.

## Mobile: architectural reality check

- The browser can talk to a KiwiSDR directly (the stock Kiwi UI is a web app), but it
  **cannot open a raw TCP socket to rigctld** — CAT control from a browser or phone
  requires a bridge process running near the radio (websocket→TCP proxy at minimum).
- That constraint pushes toward a **station-server + thin-client architecture**: a
  Python daemon at the station owning rigctld (and optionally proxying/augmenting the
  Kiwi streams), with the UI as a web frontend (waterfall on canvas/WebGL, audio via
  Web Audio). Desktop use = same UI in a browser or a thin shell; mobile ≈ free
  (responsive layout + touch bindings, no app store needed).
- A native mobile app (Flutter/React Native/Kivy) is the high-cost path: second
  codebase or abandoning Python for the UI entirely. Only worth it for app-store
  distribution or offline-heavy use.
- Decision coupling: if mobile is even a maybe, it argues against investing deeply in
  a desktop-native toolkit (Qt/Dear PyGui) and for deciding the client/server split
  *before* writing UI code. A pygame or Qt desktop app makes mobile a rewrite; a
  web-frontend app makes desktop and mobile the same artifact.

## Larger feature directions

- **GUI for the CLI-only parameters.** Today only the Kiwi server is changeable at
  runtime (Q-key Tk dialog); everything else — CAT host/port, audio buffer, FPS,
  window size, callsign, colormap, initial freq/zoom — is optparse-only (see doc 04
  table) and requires a relaunch. A settings menu/dialog with persistence (a config
  file, e.g. JSON/TOML alongside `kiwi.list`) would replace most of the CLI surface
  and fix the awkward split where CAT "at least for now, you have to specify it from
  the command line" (README.md:48). Fits naturally with the tier-3 refactor: a
  session-state object makes live parameter changes (reconnect CAT, resize buffer,
  swap colormap) tractable.
- **Integrated full rig-control panel.** The `cat` class uses a tiny slice of the
  rigctld protocol: `\get/set_freq`, `\get/set_mode` (hardcoded 2400 Hz width),
  `\get_vfo`, `\get_ptt` (unused). Hamlib exposes far more over the same TCP socket:
  PTT (`\set_ptt`), VFO A/B select and split (`\set_split_vfo`, `\set_split_freq`),
  levels (`\set_level AF/RF/MICGAIN/KEYSPD/...`), functions (`\set_func NB/NR/TUNER`),
  memory ops, and `\dump_caps` to discover per-rig capabilities for building the UI
  dynamically. A rig panel (buttons/sliders for band, mode, split, power, NB/NR,
  tuner, PTT) would turn SuperSDR from a panadapter-with-sync into a full station
  front end. UI implications: pygame has no widget toolkit — options are a small
  immediate-mode widget layer drawn in pygame (keeps single-window feel), leaning
  further on Tk (clunky but zero new deps), or migrating the whole UI (Qt/Dear PyGui)
  as part of a tier-3 rewrite. Threaded CAT (above) is a prerequisite so panel
  interactions never block rendering.
