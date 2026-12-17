# Hytera RD622 U(1) — planned ZDL DMR repeater, Utah Hill

Status (2026-12-17): **acquired, not yet powered or read.** Research done; bench session next.

## Design parameters (target, not decided)

| | |
|---|---|
| Use | ZDL DMR repeater on Utah Hill, networked to AmComm (Utah's DMR repeaters moved there from BrandMeister) |
| Band | 70 cm, Utah −5 MHz convention (output 447–450 MHz, input 442–445 MHz) |
| Pair, color code | TBD (Utah coordination) |
| Power | 1–25 W adjustable, 100 % duty (Hytera claim) |
| Mode | DMR Tier II, both timeslots; analog/mixed is 12.5 kHz only (FCC grant lists 11K0F3E) |
| Network | Native Hytera IP Multi-Site to AmComm WEST (FreeSTAR System X), UDP 50000–50002 — to confirm with AmComm |
| Talkgroups | Utah convention: CC 1, 314901 static TS1; new ZDL TG static TS2 (optionally 31494 Southern Utah) |

## What the unit is

The RD622 is the North American name of the RD625 wall-mount family; the same service
manual covers both. This one is the **original 2014 model** (FCC ID YAMRD62XU1, Part 90,
400–470 MHz, 1–25 W), not the later RD622i. The label's `A7.06.04.000` is the **firmware
version** (7.06), which BrandMeister lists as tested (AmComm's System X has no published firmware list). The product is end-of-life
(2024-03-31); the successor is the HR652.

Rear panel: two N female ports (ANT/TX and RX), battery input with automatic changeover and
13.2 V float charge, ground, fuse, AC switch. Front: 8 LEDs, DB26 accessory/programming
port, RJ45. Programming cable: **Hytera PC40** (USB to DB26). CPS is Windows-only and
must match the firmware generation (V7.06-era CPS).

## Things to check before anything else

1. **IP Multi-Site Connect licence.** It was a paid option on this model (USD 334 at
   launch, part SW00008). Without it the network fields in CPS are greyed out and the
   repeater cannot be networked at all: AmComm native, IPSC2 and the HHB bridge all use
   the same IP Multi-Site stack. Check CPS > Tools > Feature Controls on the first read.
2. **Read password.** If the previous owner set one, do not guess: repeated wrong attempts
   are the suspected cause of the "radio is blocked" state. Ask the seller, then a dealer.
3. **Duplexer.** Optional and internal; the owner believes this unit has one (not yet
   opened). Read its label: a commercial unit is likely tuned to a 450–470 MHz pair, not a
   447/442 MHz amateur pair with 5 MHz split, and it would then need retuning or replacing.
   Even tuned right, a mini duplexer (~80 dB isolation at 5 MHz) is marginal on a busy site
   like Utah Hill; it is fine for bench and local testing, but budget for a cavity duplexer.
4. **Firmware.** Stay on 7.06 for now. BrandMeister recommends V8; never go to V9. Save
   the codeplug before touching firmware.

## Recommended ZDL architecture (from `research/04`, supersedes the BrandMeister plan in `research/03`)

The RD622 connects natively to **AmComm WEST** (FreeSTAR System X, which speaks Hytera IP
Multi-Site). A new ZDL talkgroup is static on TS2; 314901 static on TS1; color code 1.
DVSwitch on the Utah Hill Wyse joins the ZDL TG for AllStar/YCS (AmComm explicitly allows
AllStar/YSF bridging, so the BrandMeister policy worry is gone). Alternative cross-mode
path: AmComm's YCS-313 can take the DR-2X directly and map a DG-ID to the DMR TG. Pick
**one** cross-mode path, and use a dedicated ZDL TG: UHDARC's Utah Hill 224.900 already
links AmComm TG 313040 into AllStar 573470, so sharing a TG risks loops.

This replaces the MMDVM leg in `../allstar/research/07-zdl-utah-hill-fusion-analog-bridge.md`.
ZDL would be the first Southern Utah repeater on AmComm (the old St. George 448.050 DMR
machine was last seen in 2023).

**Unconfirmed:** the two Hytera repeaters already on AmComm WEST (RD622 314907 South Mtn,
HR652 314908 Promontory) report as "MMDVM_FreeDMR / DMRGateway", which suggests UtahDRN
fronts them with a Homebrew gateway rather than connecting natively. Ask before designing.

## Notes

| file | contents |
|---|---|
| `research/01-hardware-specs-and-docs.md` | specs, FCC grant, panels, DB26 pinout, accessories, known issues, prices |
| `research/02-programming-cps-firmware.md` | CPS, cable, firmware, licence, 70 cm setup, CW ID, passwords, bench checklist |
| `research/03-networking-brandmeister-zdl.md` | BrandMeister setup, HHB bridge, site networking/NAT (still relevant), original BM architecture |
| `research/04-amcomm-network.md` | AmComm and UtahDRN, servers, Utah TG plan, Hytera precedent, recommended AmComm architecture, questions for admins |
| `reference/` | service manual (256 pp, schematics and tuning), datasheet, brochure, EU DoC, HR65x guide |

FCC exhibits for YAMRD62XU1 (user manual, internal photos, test report) blocked automated
download; links are in `research/01` to open in a browser.

## Open questions for ZDL

First, two conversations (question lists in `research/04` §8–9):
- **AmComm helpdesk** (helpdesk.amcomm.network): native Hytera on WEST accepted? IP,
  ports, auth, NAT handling, a ZDL TG, DVSwitch sign-off.
- **UtahDRN** (Discord): how 314907/314908 actually attach, and whether ZDL joins the
  statewide set.

Then: licence present? Repeater DMR ID and trustee (W7ZDL?), frequency pair and coordination,
talkgroup plan, static
public IP vs Utah Hill's double NAT (fallback: TellusAgent on the Wyse), duplexer choice,
analog/mixed mode or DMR only. More in `research/03` and `research/04`.
