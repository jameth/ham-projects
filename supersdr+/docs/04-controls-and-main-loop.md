# 04 — Startup, Main Loop, Controls

References are `supersdr.py` unless noted.

## CLI options (optparse, lines 11-39)

| Flag | Default | Meaning |
|---|---|---|
| `-s/--kiwiserver` | `kiwisdr.local` | Kiwi hostname |
| `-p/--kiwiport` | `8073` | Kiwi port |
| `-w/--password` | `""` | Kiwi password |
| `-S/--radioserver` | `localhost` | rigctld host (CAT) |
| `-P/--radioport` | `4532` | rigctld port |
| `-z/--zoom` | `8` | initial zoom |
| `-f/--freq` | `None` → 14200 kHz (or CAT freq if connected) | center freq kHz |
| `-r/--fps` | `30` | target FPS |
| `-l/--large` | `1024` | window width px (1920 → fullscreen) |
| `-b/--buffer` | `10` | audio jitter buffer (frames) |
| `-c/--callsign` | `""` | DX cluster login |
| `-m/--colormap` | `cutesdr` | waterfall palette |

## Startup sequence

1. Parse args; `display_stuff(winsize)` computes layout; pygame window + splash
   (blocking `time.sleep(3)`). Key repeat: `pygame.key.set_repeat(200, 50)` — held
   keys are how continuous tuning works.
2. Load `eibi.csv`, `log.sdr`, `kiwi.list`; build colormap.
3. CAT probe (84-99): always attempted (radiohost defaults to localhost); bare
   `except` → `cat_radio = None`. A live CAT overrides `-f` freq and mode.
4. Waterfall connect loop (104-122): retry via Tk server-picker dialog on failure;
   then `kiwi_wf.run` daemon thread.
5. Audio: `kiwi_sound(...)` + `start_audio_stream` (busy-waits until buffer full,
   opens sounddevice stream). Its failure handling is commented out.
6. Seed sync flags from CAT presence: `wf_cat_link = cat_snd_link = bool(cat_radio)`,
   `wf_snd_link = False`.

## Main loop phases (`while not wf_quit:`, 179-1074)

1. Reset per-frame intent flags (`click_freq`, `manual_wf_freq`, `manual_snd_freq`,
   `manual_mode`, `force_sync_flag`...); sample RSSI history.
2. Event pump — sets intent flags (map below).
3. HELP hover check; DX-cluster connect-on-demand; server-change application (Q flow).
4. **Reconciliation block (798-924)**: applies intents to `kiwi_wf`/`kiwi_snd`/
   `cat_radio` and runs the sync state machine.
5. Render: waterfall blit (throttled to every `min(5, averaging_n)` frames), RSSI
   smoothing, bars, overlays, text-entry boxes, toast messages, S-meter.
6. `pygame.display.flip()`; `clock.tick(FPS)` — the only pacing; most timing is
   frame-counted, not wall-clock.
7. CAT health check (drop `cat_radio` if `cat_ok` went false); pump Tk dialogs
   manually (three try/except blocks, 1051-1073).

Cleanup after the loop (1076-1101): stop audio streams, set `terminate` flags,
`sleep(0.5)`, close sockets, `pygame.quit()`. No `Thread.join()`; daemon threads are
the backstop.

## Sync logic (the heart of the app, 798-921)

Three link flags on the `flags` singleton:

- `cat_snd_link_flag` (**S** key) — CAT ↔ active RX in lockstep. Local tune/mode
  changes are pushed to the rig; otherwise the loop **polls** rigctld each frame and
  diffs against `old_cat_freq/mode` to detect VFO turns, pulling them into the RX.
- `wf_cat_link_flag` — WF follows CAT: shifts span by half-span steps to keep the CAT
  freq visible; full re-center if it jumps > 5 spans (893-903). A parallel branch
  (905-921) handles WF-follows-CAT when RX sync is off (free-VFO mode).
- `wf_snd_link_flag` (**Z** key) — center-tune mode: WF re-centers on the RX as you tune.

**SPACE** forces an immediate resync (WF → CAT freq if linked, else WF → RX freq).

Dual RX (**Y**): `kiwi_snd2` created lazily, possibly on a *different* server; MAIN/SUB
switch swaps the Python object references (`kiwi_snd, kiwi_snd2 = kiwi_snd2, kiwi_snd`)
so `kiwi_snd` always means "the red, controlled RX". **SHIFT+Y** tears down the SUB.

## Complete key map

Gated off when a text-entry mode is active. Handlers read `pygame.key.get_pressed()`
(whole-keyboard snapshot), so simultaneously held keys can fire multiple branches.

| Key | Effect |
|---|---|
| LEFT/RIGHT | Tune ∓/±; step depends on mode+zoom (1 kHz; 0.1 kHz CW or zoom≥10); SHIFT = 10x, CTRL = 0.1x |
| UP/DOWN | Zoom in/out (2x span change) |
| PGUP/PGDN | Shift WF center ±span/4 (RX untouched) |
| SPACE | Force resync |
| Z | Toggle center-tune (WF follows RX) |
| U / L / C / A | Force USB / LSB / CW / AM (disables auto mode) |
| X | Toggle auto mode-by-bandplan |
| J / K | Low/high cut ∓/± 100 Hz (20 Hz CW); SHIFT inverts; CTRL moves both (width) |
| O | Reset passband; CTRL+O reset window size |
| F | Frequency entry (digits, ENTER commits, ESC cancels) |
| G / H | Waterfall averaging up/down (LINRAD-style, max 100) |
| V / B | Volume +/-10; SHIFT+V mute |
| 1 / 2 | AGC threshold ∓/±1 dBm; with SHIFT: AGC decay ∓/±100 ms |
| 3 | Toggle WF auto-scaling |
| . / , | WF max level ±1 dB; with SHIFT: min level |
| 4 | Toggle filled spectrum |
| 5 / 6 | Audio balance left/right |
| M | Toggle S-meter (README wrongly says mute) |
| Y | Enable SUB RX / swap MAIN↔SUB; SHIFT+Y disable SUB |
| N | Snap SUB RX to WF center |
| S | Toggle CAT↔RX sync (connects CAT if needed) |
| Q | Change Kiwi server (Tk dialog) |
| D | Toggle DX cluster (prompts for callsign if unset) |
| I | Toggle EIBI broadcast labels |
| W | Write memory slot; R recall (cycles); SHIFT+R reset all; SHIFT+M show memory labels |
| E | Start/stop WAV recording |
| 0 / 9 | QSO logger: add popup / search popup |
| SHIFT+ESC | Quit (plain ESC does nothing at top level) |
| T, SHIFT+W | Dead: memory disk load/save commented out |

Mouse: wheel = zoom centered between cursor and WF center; left-click on waterfall =
tune (CW pitch corrected); drag on spectrum scope = pan the WF span; hover bottom-right
= help overlay. Note the waterfall-click and drag-start region checks are independent
`if`s and can both fire from one click.

## Q-key server change flow (645-650 → 979-982 → 743-796)

Tk dialog picks/enters a server → `connect_new_flag` → next loop iteration: stop audio
streams, set `terminate` on all streams, **`sleep(1)`** (no join), close sockets, then
**re-run `__init__` on the existing `kiwi_wf`/`kiwi_snd` objects** (keeps external
references valid). On failure, falls back to reconnecting the old server; if that also
fails, `exit()`. SUB RX is unconditionally dropped. See doc 05 for the latent bugs in
this path.
