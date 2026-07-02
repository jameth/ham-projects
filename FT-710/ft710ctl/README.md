# ft710ctl

Local web control panel for the Yaesu FT-710 transceiver.

## Quick start

    python -m venv .venv
    . .venv/bin/activate
    pip install -e ".[dev]"
    ft710ctl --port /dev/ttyUSB0

Open http://localhost:8710/ in a browser.

See `../research/2026-05-14-ft710-control-app-design.md` for design.

## Notes

- AI (auto information) push is off in v1; the server polls instead so
  front-panel changes reach the UI: S-meter every 250 ms, VFO/mode and the
  TX meters (ALC / PO / SWR via `RM`) every 1 s.
- After a USB unplug the server reconnects automatically; the banner turns
  green only after the radio answers a probe read.
- `POST /api/raw` is for Read frames. Set frames produce no answer (AI is
  off), so they return 408 even when the radio accepted them.
