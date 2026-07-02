# 01 — Overview

## What SuperSDR is

A Python desktop client for [KiwiSDR](http://kiwisdr.com/) receivers by Marco Cogoni
(IS0KYB). It renders a realtime spectrum scope + waterfall from any KiwiSDR's `W/F`
stream, plays one or two independent audio channels from `SND` streams, and can
synchronize tuning bidirectionally with a physical transceiver through Hamlib's
`rigctld`. The pitch: use a KiwiSDR (yours or a public one) as a panadapter and
second/third receiver for a radio that lacks one.

Three independently tunable entities, linkable in any combination:

1. **Waterfall (WF)** — the spectrum display span/center
2. **Kiwi RX** — one or two audio receivers (MAIN/SUB), each with its own
   mode/passband/volume, optionally on *different* Kiwi servers
3. **CAT radio** — a physical rig polled/driven via `rigctld` TCP

## Repo layout

```
supersdr/
  supersdr.py           1101 lines  entry point: CLI, startup, pygame event loop
  utils_supersdr.py     2129 lines  everything else: all classes, DSP, protocol, rendering
  qrz_utils.py            73 lines  QRZ.com XML lookup for the QSO logger
  qrz_settings.cfg                  plaintext QRZ credentials template
  eibi.csv                          EiBi shortwave broadcast schedule snapshot
  kiwi/                 ~1400 lines vendored from jks-prv/kiwiclient (mostly UNUSED, see below)
  mod_pywebsocket/      ~3300 lines vendored Google websocket lib (only framing code used)
  TerminusTTF*.ttf                  bundled fonts
  flag.png, icon.jpg, SuperSDR_screenshot.png
```

Key structural fact: **the live application is just two files.** `supersdr.py` does
`from utils_supersdr import *` (which itself star-imports tkinter, pygame.locals, and
qrz_utils), so the whole app runs in one flattened namespace. `pygame.init()` fires as
a side effect of importing `utils_supersdr` (utils_supersdr.py:106).

## Dependencies

Runtime: `pygame`, `sounddevice` (PortAudio), `numpy`, `scipy` (resample_poly, FIR
design), `matplotlib` (imported but only marginally used), `requests` + `xmltodict`
(QRZ lookup only), `tkinter` (modal dialogs: server picker, QSO logger). Python 3;
carries vestigial Python 2 shims.

**Known breakage**: upstream issue #21 — crashes on Python 3.13+ because the stdlib
`chunk` module was removed (used via `kiwi/wavreader.py`). Confirmed relevant for any
modern-Python fork.

## Provenance of vendored code

- `kiwi/` is a snapshot of **jks-prv/kiwiclient** (the reference KiwiSDR client
  toolkit by John Seamons). Ironically, SuperSDR does **not** use its protocol classes
  (`KiwiSDRStream`, `KiwiWorker`, the IMA ADPCM decoder) — `utils_supersdr.py`
  reimplements the protocol itself. The only load-bearing file is `kiwi/wsclient.py`
  (websocket client handshake). `kiwi/rigctld.py` is a rigctld **server** emulator
  (GPLv2+, © 2020 Rik van Riel) that is also unused — SuperSDR's CAT feature is a
  rigctld **client** (`cat` class in utils_supersdr.py). Easy to conflate; opposite roles.
- `mod_pywebsocket/` is Google's old Apache websocket test library (BSD-3-Clause,
  © 2011-2012 Google). Only the HyBi-13 framing (`stream.py`/`_stream_hybi.py`),
  constants, and exceptions are exercised; the extension negotiation and Hixie-75
  machinery are inert.
- 14 stale `.pyc` files are tracked in git (committed before `.gitignore` was added).

## Licensing situation (matters for the fork decision)

- **No LICENSE file and no license statement** for the SuperSDR-authored code
  (`supersdr.py`, `utils_supersdr.py`, `qrz_utils.py`, `kiwi/client.py` et al.).
  Default copyright applies. GitHub's ToS permits forking *on GitHub*, but
  redistributing a modified standalone version is not clearly permitted.
- `kiwi/rigctld.py` is GPLv2+; `mod_pywebsocket/` is BSD-3-Clause.
- Practical options: (a) contribute patches upstream, (b) ask the author to add a
  license (he has been responsive historically and contributed to kiwiclient
  upstream), (c) treat the codebase as a *design reference* and reimplement — the
  protocol itself is not copyrightable and is independently documented in
  jks-prv/kiwiclient (which has its own licensing) and in doc 03 here.

## Project health (as of 2026-07)

- 55 stars, 21 forks, 7 open issues; last code commit 2022-12-31, README edits
  through 2024-09. Effectively dormant.
- Open issues include the Python 3.13 crash (#21), a launch failure (#20), an
  unmerged rx-modes PR (#17), and feature requests (band shortcuts, PTT mute via CAT).
