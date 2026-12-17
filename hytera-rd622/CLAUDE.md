# Hytera RD622 DMR repeater

Research, programming, and site projects for a Hytera RD622 U(1) digital repeater, which
will most likely become the **Zion Digital Link (ZDL) DMR repeater on Utah Hill**.

See parent `../CLAUDE.md` for workspace conventions (SI units, project layout). This file
scopes RD622-specific context.

## The unit (from the rear label, photo `images/2026-12-17-rear-label.jpg`)

| field | value |
|---|---|
| Model | RD622 U(1), "Digital Wall-mounted Repeater" |
| Band | 400–470 MHz (covers 70 cm, 420–450 MHz) |
| Power input | 13.6 V DC ±15 %, 5.5 A; or 100–240 V AC 50/60 Hz, 0.9–0.25 A |
| FCC ID / IC | YAMRD62XU1 / 8913A-RD622U1 |
| Model number | RD622-00000000-000000-U1-0-B |
| Firmware (label) | A7.06.04.000 = firmware 7.06, BrandMeister-tested (`research/01`) |
| Serial | 16713A0071 |
| Acquired | 2026-12 |

Firmware, CPS version and codeplug state: not yet read. Record them here after the first
bench session (`research/02` has the checklist).

## Related work elsewhere in this workspace

- `../allstar/research/07-zdl-utah-hill-fusion-analog-bridge.md` holds the ZDL Utah Hill
  design (W7ZDL 448.150 Fusion, WIRES-X 00857, YCS, DVSwitch, AllStar). Its DMR leg assumed
  an MMDVM repeater because ZDL "would not buy a commercial DMR repeater"; this Hytera
  replaces that assumption. Keep the two consistent: decisions about ZDL's network belong
  in the allstar project, decisions about this box belong here.
- `../allstar/research/08-site-routers.md`: Utah Hill site networking.
- `research/04-amcomm-network.md`: the target network is AmComm (Utah moved off BrandMeister).
- `../dm-1701/`: Baofeng DM-1701 DMR handheld, useful as a test radio.

## Rules

- Never commit codeplug passwords, AmComm or BrandMeister passwords, or network
  credentials. Codeplugs with secrets go in a gitignored path.
- Do not commit Hytera CPS or firmware binaries (licensing); record source and version only.
- Bench testing goes into a dummy load until the duplexer is in place; a repeater keys
  continuously, so never run it barefoot without a load.

## Layout

```
README.md          status and summary
research/          dated research notes (01 hardware, 02 programming, 03 networking)
reference/         manuals and FCC documents (PDFs)
cps/               codeplug exports and notes (no CPS binaries)
images/            photos of the unit
measurements/      bench results: power, deviation, BER, duplexer sweeps
```
