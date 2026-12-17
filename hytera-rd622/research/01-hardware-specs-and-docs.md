# 01 — Hytera RD622 U(1): hardware, specs and documents

Date: 2026-12-17. Scope: the hardware only (programming is note 02, networking note 03).
Unit facts come from the rear label (`../images/2026-12-17-rear-label.jpg`). Everything
else carries a source link. **[unconfirmed]** marks anything not backed by a primary
Hytera or FCC document.

## Summary

| item | value | source |
|---|---|---|
| Model / band | RD622 U(1): UHF band 1, 400–470 MHz | label; [service manual][svc] |
| Family | RD62X. RD622 (North America), RD625 (EMEA), RD626, RD628 are the **same wall-mount hardware**, differing by region | [svc] preface; [EU DoC][doc]; [BM wiki][bm] |
| Modes | DMR Tier II (ETSI TS 102 361-1/-2/-3), 2 time slots, plus analogue FM; auto-switching mixed mode | [svc]; [DE datasheet][de] |
| RF power | 1–25 W adjustable; FCC grant lists 25 W and 1 W | [svc]; [FCC grant][fccio] |
| Duty cycle | 100 % at 25 W (Hytera's claim) | [US brochure][us]; [Hytera EU RD625 page][eu625] |
| Channels | 16 (no zones) | [svc] |
| Spacing | 12.5 / 20 / 25 kHz | [svc] |
| Frequency stability | ±0.5 ppm (19.2 MHz TCXO) | [svc] |
| RX sensitivity | 0.3 µV digital (5 % BER); 0.3 µV analogue at 12 dB SINAD (0.22 µV typical) | [svc] |
| Duplexer | **Optional, internal** (factory or kit fit). Not standard. | [svc]; [US brochure][us] |
| Antenna ports | 2 × N female on rear: ANT/TX and RX | [svc] §1, §7.3–7.4 |
| Power | 90–264 V AC internal PSU, or 13.6 V DC ±15 %; < 5.5 A TX, < 0.5 A standby; auto AC→DC changeover with float charging of a lead-acid battery | [svc] |
| Cooling | Fan module, front inlet, rear outlet; alarm LED on fan failure; PA power fold-back at 85 °C PCB temperature | [svc] §5.3.1.5, §7.7 |
| Operating temp | −30 to +60 °C | [svc] |
| Size / mass | 348 × 210 × 108 mm, 5 kg (service manual). Other sources disagree (see Conflicts). | [svc] |
| Label version string | `A7.06.04.000` is a **firmware version** (R7.6 release, about Jan 2016), most likely the factory load | [RD980 upgrade guide][rd980up] |
| Status | Discontinued. RD625 EOL 2024-03-31; successor HR655 (EU) / HR652 (US) | [eu625]; [Atlantic Radio][atl] |
| FCC | YAMRD62XU1, granted 2014-01-22, Part 90, 400–406 and 406.1–470 MHz | [fccio] |

## 1. Identifying this unit

- **RD622 U(1)**: "U(1)" is Hytera's UHF band 1, 400–470 MHz. The service manual is split
  into "UHF1 (400–470 MHz)" and "VHF (136–174 MHz)" halves ([svc]). The band covers the
  US 70 cm allocation (420–450 MHz).
- **Not an RD622i.** The later "i" revision has its own FCC ID, YAMRD62XIU1, granted
  2018-04-25 ([fccid.io YAMRD62XIU1][fccioi]). This unit's FCC ID, YAMRD62XU1, is the
  original 2014 grant. The US brochure is titled RD622 but its body text says RD622i
  ([us]), so dealer material mixes the two.
- **Model number** `RD622-00000000-000000-U1-0-B`: the zeros look like the option-field
  block of Hytera's ordering code (all zeros suggests no factory options such as the
  internal duplexer). **[unconfirmed]**: no decoding table was found, and the only way to
  know whether a duplexer is fitted is to open the lid or look for a jumper cable between
  the rear N connectors.
- **`A7.06.04.000`**: Hytera repeater firmware strings use exactly this format. The RD980
  upgrade guide (R7.6, Jan 2016) tells the user to confirm the firmware reads
  "A7.06.04.000, S7.06.04.000, N7.06.04.000 or C7.06.04.000" after upgrading, and to use
  CPS V7.06.02.006 or later afterwards ([rd980up]). Other RD62X owners quote firmware in
  the same form, for example "A8.01.03.001" ([RR firmware thread][rrfw]). So the label
  records the firmware the unit shipped with: **V7.06, "A" variant**. The letter prefix is
  undocumented. "A" is probably the standard/international build, but that is
  **[unconfirmed]**. The firmware actually loaded now must be read in CPS ("Radio
  Information → Firmware Version").
- **Build date [unconfirmed]**: V7.06 firmware dates from early 2016, so the unit was
  probably built in 2016. Reading the serial as a date code is a guess and is not
  documented anywhere found.
- The label also carries a CE mark and AC input 100–240 V, 50/60 Hz, 0.9–0.25 A.

## 2. Specifications (UHF1)

Primary source: RD62X service manual R5.6 (04-2014), §4, UHF1 table ([svc]), saved in
`reference/`. Cross-checked against the Hytera Mobilfunk RD625 datasheet ([de]) and the
Hytera America RD622 brochure ([us]).

### General

| parameter | value |
|---|---|
| Frequency range | 400–470 MHz |
| Channel capacity | 16 |
| Channel spacing | 12.5 / 20 / 25 kHz |
| Operating voltage | 13.6 V DC ±15 %; 90–264 V AC |
| Current | standby < 0.5 A; transmit < 5.5 A (at 13.6 V DC) |
| Frequency stability | ±0.5 ppm |
| Antenna impedance | 50 Ω |
| Operating / storage temp | −30 to +60 °C / −40 to +85 °C |
| ESD | IEC 61000-4-2 level 4 (±2 kV contact, ±4 kV air) |
| Ingress | IP2x ("IP2" in the manual): indoor only |
| Duty cycle | 100 % ([us], [eu625]); the service manual does not list it |

### Transmitter

| parameter | value |
|---|---|
| Power output | 1–25 W (adjustable) |
| Conducted/radiated spurious | −36 dBm < 1 GHz; −30 dBm > 1 GHz |
| FM emission | 11K0F3E at 12.5 kHz; 14K0F3E at 20 kHz; 16K0F3E at 25 kHz |
| 4FSK emission | 7K60FXD (data); 7K60FXW (data + voice) |
| Modulation limiting | ±2.5 / ±4.0 / ±5.0 kHz at 12.5 / 20 / 25 kHz |
| FM hum and noise | −40 / −43 / −45 dB at 12.5 / 20 / 25 kHz |
| Adjacent channel power | 60 dB at 12.5 kHz; 70 dB at 20/25 kHz |
| Audio response / distortion | +1 to −3 dB; analogue ≤ 3 %, digital ≤ 5 % |
| Vocoder | AMBE+2 ([us], [de]); the service manual says "AMBE++ or SELP" |

### Receiver

| parameter | value |
|---|---|
| Sensitivity, analogue | 0.3 µV (12 dB SINAD); 0.22 µV typical; 0.4 µV (20 dB SINAD) |
| Sensitivity, digital | 0.3 µV at 5 % BER |
| Adjacent channel selectivity | TIA-603: 65 dB at 12.5 kHz / 75 dB at 20/25 kHz; ETSI: 60 / 75 dB in [svc], 60 / 70 dB in [de] and [us] |
| Intermodulation | TIA-603 75 dB; ETSI 70 dB |
| Spurious response rejection | TIA-603 75 dB; ETSI 70 dB |
| Blocking | TIA-603 90 dB; ETSI 84 dB |
| Hum and noise | −40 / −43 / −45 dB |
| Audio power | internal (20 Ω) 8 W; external (8 Ω) 20 W (as printed in [svc]) |
| Conducted spurious | < −57 dBm |

### Not specified anywhere found

- **Minimum TX/RX split**: there is none for the radio itself, since it has separate TX
  and RX synthesizers ([svc] §5.3.3) and separate RX/TX OMAP processors. In practice the
  limit is the duplexer. No spec was found for Hytera's internal RD62X duplexer (part
  3804384770009, [svc] §3.2). The US 70 cm convention is ±5 MHz. Third-party mini
  duplexers made for this chassis exist, e.g. the Procom MPX 2/6, which has a "mounting kit
  for Hytera RD 625" (Datamatik part 200002515), but the sheet found covers VHF only
  (4–15 MHz spacing, < 1.5 dB loss, > 90 dB isolation single-channel) ([datamatik]). A UHF
  equivalent is **[unconfirmed]**.
- **High/low power presets**: CPS sets the power. The FCC grant lists 25 W and 1 W, and
  grant note BG says output is continuously variable down to 25–30 % of each listed value
  ([fccio]).

## 3. Front and rear panels, connectors

From [svc] §1 and §7. On the RD62X the Hytera docs call the LED/connector side the
"front panel". The US brochure says the RJ45 is "in the side" ([us]). Which side faces
outward depends on how the unit is wall-mounted.

### Front panel (8 LEDs + 2 connectors + fan inlet)

| # | item |
|---|---|
| 1 | Power LED |
| 2 | Digital mode LED |
| 3 | Analog mode LED |
| 4 / 5 | Slot A TX / Slot A RX LEDs |
| 6 / 7 | Slot B TX / Slot B RX LEDs |
| 8 | Alarm LED: abnormal VSWR, over/under voltage, over-temperature, TX unlock, RX unlock, **fan failure**, abnormal forward power |
| 9 | Fan inlet |
| 10 | Accessory connector, **DB26** (also the programming port via PC40) |
| 11 | Ethernet RJ45 (10/100, pins 1/2 TX, 3/6 RX) |

There is no display, speaker or keypad. All configuration goes through CPS.

### Rear panel

| # | item |
|---|---|
| 1 | DC power inlet (2-pin: battery / 13.6 V DC) |
| 2 | Fan outlet |
| 3 | Ground terminal |
| 4 | Fuse box |
| 5 | AC power inlet (IEC 3-pin, 90–240 V) |
| 6 | AC power switch |
| 7 | ANT/TX: N female |
| 8 | RX: N female |

**Duplexer wiring:** without a duplexer, TX and RX use separate N ports, so an external
duplexer (or two antennas) is needed. With the internal duplexer, the duplexer connects
internally and the ANT/TX port becomes the single antenna port ([svc] §2.1 steps 3–6; §7.3:
"Output/RX or TX of antenna signal").

**Battery port** ([svc] §7.6): with AC present, pin 1 *outputs* 13.2 V ±1 % to float-charge
a lead-acid battery. With AC lost, the same pin powers the repeater from the battery.
Changeover is automatic and "without interruption" ([us]). The charger is the "Floating
Charge PCB" ([svc] §1). Charge current is not specified **[unconfirmed]**, so size the
battery and charging expectations conservatively.

### DB26 accessory connector pinout ([svc] §7.1)

| pin | name | type | notes |
|---|---|---|---|
| 1 | RS232_TOUT | out | RS-232 level TX data |
| 2 | GND | digital ground | |
| 3 | DB26_GPIO4 | 5 V TTL | function set in CPS |
| 4 | SWB+ | power out | 13.2 V ±15 %, ≤ 1 A |
| 5 | NC | | |
| 6 | MIC_GND | analogue ground | |
| 7 | TX Audio | analogue in | 80 mV rms ±10 % at 1 kHz = 60 % deviation; DC 9.3 V; CPS-configurable |
| 8 | RX Audio | analogue out | 800 mV rms ±10 %, load > 1 kΩ; flat or filtered per CPS |
| 9 | GND | analogue ground | |
| 10 | USB D+ | USB | programming (PC40) |
| 11 | GND | digital ground | |
| 12 | DB26_GPIO2 | 5 V TTL | CPS |
| 13 | ACC_IO2 | in | accessory ID, reserved |
| 14 | PROM IN | in | not defined |
| 15 | ACC_IO3 | in | accessory ID, reserved |
| 16 | DB26_PTT_IN | in | external PTT, active low, CPS |
| 17 | GND | digital ground | |
| 18 | RS232_RIN | in | RS-232 level RX data |
| 19 | USB D− | USB | programming |
| 20 | DB26_GPIO3 | 5 V TTL I/O | CPS |
| 21 | GND | digital ground | |
| 22 | DB26_GPIO5 | 5 V TTL I/O | CPS |
| 23 | DB26_GPIO6 | 5 V TTL in | CPS |
| 24 | SlotA_Audio | analogue out | slot A RX audio (digital mode), 800 mV rms |
| 25 | SlotB_Audio | analogue out | slot B RX audio (digital mode), 800 mV rms |
| 26 | RSSI | analogue out | 0–5 V DC, "reserved" |

Pins 24/25 are the "digital audio streaming of dual time slots" feature in the brochure
([us]). They matter if this box is ever audio-bridged to the ZDL analogue/Fusion system
instead of networked over IP. One RD625 user found the repeater half-duplex on the
accessory port: no slot-1 RX audio out while the port's PTT is active
([RR accessory thread][rracc]).

## 4. Internal hardware ([svc] §5)

- **Baseband:** two TI OMAP5912 (ARM926 + C55x DSP), one per direction (RX OMAP, TX
  OMAP); TLV320AIC29 audio codec; AD9864 IF digitiser; 19.2 MHz TCXO; 32 MB SDRAM each.
- **PA:** 3 stages. BFG540W pre-driver (to 17 dBm), Mitsubishi RD01 LDMOS driver (to
  27 dBm), ST **PD85015TR-E** LDMOS final. 7th-order harmonic LPF; directional coupler for
  APC and VSWR.
- **Protection:** VSWR > 2:1 folds back power; PCB temperature near the final reaching
  85 °C folds back power and raises the alarm.
- **Power:** internal switching PSU module plus floating-charge PCB; RF rails 9.3 V via
  DC-DC + LDO.
- **Alignment:** needs Hytera's Tuner software and a service monitor (the manual names
  Aeroflex 3920 / HP 8921) ([svc] §8). Tuner is dealer-only **[unconfirmed]**.
- The service manual has full schematics, PCB views, block diagrams and parts lists for
  UHF1 and VHF (256 pages).

## 5. FCC filing YAMRD62XU1

From [fccid.io][fccio] (grant summary readable; exhibits are behind a Cloudflare check that
blocked automated download, so none are saved locally).

- Grantee: Hytera Communications Corporation Ltd. Application dated 2014-01-10; TCB grant
  (ACB, Inc.) and EAS record both dated **2014-01-22**.
- Description: "Digital Wall-mounted Repeater", model RD62XU1.
- Equipment class: fccid.io shows "All other signal boosters…", which looks like a
  site rendering error; the sibling grants YAMRD62XUHF and YAMRD62XIU1 show "Licensed
  Non-Broadcast Station Transmitter" (TNB) ([fccio-uhf], [fccioi]). **[unconfirmed]**
- **Rule part: 90 only.** Ranges 400.0–406.0 MHz and 406.1–470.0 MHz, each at 25 W and
  1 W; emissions 11K0F3E, 7K60FXD, 7K60FXW; frequency tolerance 1.01 ppm (shown as "PM").
  Grant notes BG (power continuously variable to 25–30 % of rated) and EF.
- Amateur use on 420–450 MHz falls under Part 97, which has no equipment certification
  requirement, so Part 90 certification does not restrict ham use.
- Exhibits (links only, not downloaded):
  - [User Manual](https://fccid.io/YAMRD62XU1/User-Manual/YAMRD62XU1-User-Manual-2162493)
  - [Internal photos](https://fccid.io/YAMRD62XU1/Internal-Photos/YAMRD62XU1-Internal-photos-of-the-EUT-2162472)
  - [External photos](https://fccid.io/YAMRD62XU1/External-Photos/YAMRD62XU1-External-photos-of-the-EUT-2162470)
  - [Label and location](https://fccid.io/YAMRD62XU1/Label/YAMRD62XU1-Label-and-Label-Location-2162471)
  - [Test report TRE1310003101](https://fccid.io/YAMRD62XU1/Test-Report/YAMRD62XU1-TRE1310003101-Test-Report-2162480)
  - [RF exposure TRE1310003102](https://fccid.io/YAMRD62XU1/RF-Exposure-Info/YAMRD62XU1-TRE1310003102-Test-Report-2162491)
  - [Test setup photos](https://fccid.io/YAMRD62XU1/Test-Setup-Photos/YAMRD62XU1-Test-Setup-Photos-of-The-EUT-2162492)
  - Letters: [product declaration](https://fccid.io/YAMRD62XU1/Letter/YAMRD62XU1-Product-Declaration-2162469),
    [frequency attestation](https://fccid.io/YAMRD62XU1/Letter/YAMRD62XU1-Frequency-Attestation-Letter-2162467),
    [justification](https://fccid.io/YAMRD62XU1/Letter/YAMRD62XU1-Justification-Letter-2162468)
  - fcc.report mirror: `https://fcc.report/FCC-ID/YAMRD62XU1/<id>` (same IDs); FCC's own
    EAS search: grantee code `YAM`, product code `RD62XU1`.
  - No block diagram exhibit was listed (confidential). The service manual has one anyway.
- **Continuous duty per the FCC test report: not verified.** The test report could not be
  read (bot protection). Open TRE1310003101 in a browser and look for the duty-cycle /
  "continuous transmission" statement in the output-power section.
- Related grants: **YAMRD62XUHF** (450–527 MHz, 25 W / 1 W, Part 90, 2015-02-12,
  [fccio-uhf]); **YAMRD62XIU1** (RD622i, 400–470 MHz, 25 W, Parts 22/74/90, 2018-04-25,
  [fccioi]).
- EU: Declaration of Conformity dated 2014-02-28 covers "RD622 U(1) / RD625 U(1) /
  RD626 U(1) / RD628 U(1)" and the VHF versions under R&TTE (EN 300 086, EN 300 113,
  EN 300 219, EN 301 489, EN 60950-1) ([doc]). This is where the RD622-equals-RD625 hardware
  identity is clearest.

## 6. Documents and accessories

### Saved in `reference/`

| file | what | source |
|---|---|---|
| `hytera-rd62x-rd625-service-manual-r5.6-2014-uhf1-vhf.pdf` | RD62X service manual R5.6, 256 pp: specs, disassembly, exploded views and part numbers, circuit description, **DB26 pinout**, tuning, schematics, parts list. Applies to RD622/5/6/8. PDF is copy-protected (text extraction still works). | [svc] |
| `hytera-rd622i-brochure-hytera-america-EN20181108B.pdf` | Hytera America RD622/RD622i brochure, specs and accessories | [us] |
| `hytera-rd625-datasheet-hytera-mobilfunk-de-v04.pdf` | Hytera Mobilfunk (DE) RD625 datasheet, English | [de] |
| `hytera-rd62x-eu-declaration-of-conformity-2014-02-28.pdf` | EU DoC listing RD622 U(1) / RD625 U(1) / RD626 / RD628 | [doc] |
| `hytera-hr65x-hr652-successor-user-guide-v00-2023.pdf` | Successor HR65X/HR652 user guide, for comparison | [hr652] |

### Not obtained (links)

- **Owner's / user manual (RD62X series):** [manualslib RD62 series manual][mslib62],
  [manualslib RD625 owner's manual](https://www.manualslib.com/manual/1376717/Hytera-Rd625.html),
  [manualslib RD622i owner's manual](https://www.manualslib.com/manual/2667889/Hytera-Rd622i.html),
  [manualzz RD62 series](https://manualzz.com/doc/62050602/hytera-rd62-series--rd622--rd625--rd628-manual),
  [manualmachine RD62](https://manualmachine.com/hytera/rd62/21260578-user-manual),
  [manuals.plus RD625](https://manuals.plus/hytera/rd625-digital-wall-mounted-repeater-manual).
  All were bot-protected or HTML-only. The FCC user-manual exhibit above is the same
  document.
- **Installation guide:** none found separate from the owner's manual.
- No repeater-builder.com page on the RD62X was found.

### Accessories ([eu625], [us], [de])

| part | description |
|---|---|
| PWC03 | AC power cord (standard) |
| PWC06 | DC power cord |
| **PC40** | Programming cable, USB to DB26 |
| PC75 | Programming cable (USB) with toggle switch for RD625 (EOL) |
| PC49 | Back-to-back data cable, DB26 to DB26 (two repeaters / cross-band link) |
| BRK21 | Wall-mount bracket (sold separately) |
| BRK23 | Built-in duplexer mounting kit for RD625 |
| POA15 | Fine-wire fuse |
| — | Internal mini duplexer (US price in 2014: USD 357 option, [falcon]) |

Licences: IP multi-site connect was a paid option on the RD622 at launch ("IP
connectivity option … USD 334", [falcon]). A dealer lists "Multiple DMR Sites via IP
(License Required) SW00008" and "AES256 (License Required) SW00018" for the RD622i
(search-result snippet from [twowayradiocenter], not visible on the live page).
**Whether this unit has the IP multi-site licence matters for BrandMeister / IPSC
networking. Check in CPS or RDAC [unconfirmed].**

## 7. RD622 vs RD625 vs RD982/RD985 vs successors

| | RD622 / RD625 (RD62X) | RD982 / RD985 (RD98X) | HR652 / HR655 (successor) |
|---|---|---|---|
| Form | Wall-mount / desktop box, 348 × 210 × 108 mm | 19-inch rack, 2U (88 × 483 × 366 mm) | Compact wall/desk |
| Power | 1–25 W, 100 % duty | 5–50 W, 100 % duty | HR652/HR655 high-power 25 W with fan; low-power 10 W without fan |
| Duplexer | Optional internal | Optional internal (RD985 DT23) | Optional internal |
| Channels | 16 | more, multi-zone [unconfirmed] | [unconfirmed] |
| Display | LEDs only | front panel display/keys | 7-segment LED + keys |
| Region | 622 = N. America, 625 = EMEA | 982 = N. America, 985 = EMEA | 652 = N. America, 655 = EMEA |
| Status | EOL (RD625 2024-03-31) | EOL → HR1062/HR1065 | current |

Sources: [eu625]; [BM wiki][bm] (model-number scheme: last digit 2 = North America,
5 = EMEA); [RD982 search sources][rd982] (Twowaydirect / Atlantic listings); [hr652]
(fan note: "the low-power HR652 features no fan but the high-power HR65X features one").

**Correction to the task brief:** the RD625 is not a desktop sibling. It is the EMEA
designation of the same wall-mounted RD62X hardware ([doc], [svc], [eu625] "Compact,
wall-mountable DMR Repeater").

## 8. Prices

- 2014 US launch: USD 1,903 including programming; internal duplexer + USD 357; IP option
  + USD 334 ([falcon]).
- New RD622i, late list price: USD 1,999 ([Rassbach](https://www.rassbachcommunications.com/solutions/two-way-radios/hytera/product/613-hytera-rd622i-dmr-digital-repeater)).
- Pre-owned RD622i from a dealer: USD 1,195 ([Atlantic Radio preowned][atlpre]).
- eBay / private used prices for the RD622: no listings found in this search, so the
  range is **[unconfirmed]**.

## 9. Known issues and field reports

Ham reports specific to the RD62X are thin; no Reddit or QRZ threads turned up.

- **False VSWR alarms on A8 firmware:** BrandMeister's Hytera page reports false VSWR
  alarms "with latest firmware (A8)" and suggests unchecking the forward-power / VSWR alarm
  options ([bm]). This is a firmware bug, not hardware, but keep it in mind when reading
  the Alarm LED.
- **BrandMeister firmware advice:** BM lists the RD-622 and RD-625 as tested, with
  firmware 6.00–8.05, and recommends staying on v8 ([bm]). This unit's label firmware,
  7.06, is in the tested list.
- **Mixed mode lost after power blip:** an RD625 on a remote hill (firmware 9.00.10.100)
  came back DMR-only after a short power failure and needed a manual restart; an RD965 on
  the same firmware did not have the problem. No fix was posted
  ([RR mixed-mode thread][rrmix]). This is relevant to a mountaintop site that runs on
  battery changeover: test the AC→DC→AC transitions on the bench.
- **Firmware update lockout:** an RD625 VHF on A8.01.03.001 ended up "Radio Blocked"
  after a failed update attempt (8.05.07.004, then V9). Replies blamed a password lockout
  ([rrfw]). Lesson: read and save the codeplug and note the passwords before touching
  firmware.
- **Codeplug conversion after a 7.0 → 7.6 upgrade:** BM dashboard kept showing the old
  frequency until a fresh codeplug was built ([bm]).
- **Heat / fan:** no failure reports found. The design facts matter on a hot hilltop:
  forced-air fan (front-to-back), an alarm on fan failure, power fold-back at 85 °C PCB
  temperature, a −30 to +60 °C rating, and Hytera's warning not to stack equipment on top
  ([svc]; RD625 owner's manual via [search result](https://all-guidesbox.com/manual/904358/hytera-rd625-owner-s-manual-10.html?page=8)).
  The enclosure is IP2x, indoor only. **[unconfirmed]**: no data on long-term 25 W
  continuous operation at high ambient. Running at 10–15 W on a hot site is a cheap safety
  margin. Measure case temperature on the bench at full power (`measurements/`).
- **PA / PSU failures:** none reported in the sources found **[unconfirmed]**. The final is
  a common ST PD85015TR-E part.

## 10. Conflicts between sources

| item | values | sources |
|---|---|---|
| Dimensions | 348 × 210 × 108 mm | [svc], [eu625], [de] |
| | 11.85 × 7.24 × 2 in (301 × 184 × 51 mm) | [us] (2 in depth is implausible) |
| Weight | 5 kg | [svc], [eu625] |
| | 2.87 kg | [de] |
| | 6.61 lb (3.0 kg) | [us] |
| | 5.25 kg (shipping?) | [Commex](https://commex.net.au/?p=1388) |
| ETSI adjacent-channel selectivity at 20/25 kHz | 75 dB | [svc] |
| | 70 dB | [de], [us] |
| Vocoder | AMBE++ or SELP | [svc] |
| | AMBE+2 | [de], [us] |
| AC input | 90–264 V AC | [svc] spec table, [us], [de] |
| | 90–240 V | [svc] §7.5 |
| | 100–240 V | unit label |
| Frequency tolerance | ±0.5 ppm | all Hytera docs |
| | 1.01 ppm | FCC grant ([fccio]) |
| Channel spacing | 12.5/20/25 kHz | [svc], [de], [us] |
| | 25/20 kHz only | [eu625] spec box |
| Successor | HR655 (EU) / HR652 (US) | [eu625], [atl] |
| Equipment class on FCC grant | "signal booster" vs TNB | [fccio] vs sibling grants |

## 11. Follow-ups for the bench session

1. Open the lid: duplexer fitted or not? Photograph the internals into `images/`.
2. Read in CPS: firmware version, CPS version needed, licences (IP multi-site), and
   whether a codeplug/password is set.
3. Measure forward power at 25 W and at the planned setting into a dummy load, plus case
   temperature after 30 min key-down (`measurements/`).
4. Test AC→battery→AC changeover in mixed mode (see §9).
5. Get the FCC test report TRE1310003101 by hand in a browser and confirm the duty-cycle
   statement.

[svc]: https://www.radiotronics.co.uk/pdf/hytera/rd625/hytera-rd625-service-manual-r5.6.pdf
[us]: https://cdn.shopify.com/s/files/1/0062/0845/4744/files/RD622i_Brochure.pdf
[de]: https://integra-pro.dev.nologostudio.ru/storage/app/uploads/public/67d/c23/879/67dc238794d2f351973325.pdf
[doc]: http://karisma.pl/front/content/download/doc_rd625.pdf
[eu625]: https://www.hytera.com/eu/products/dmr-system/rd625
[fccio]: https://fccid.io/YAMRD62XU1
[fccioi]: https://fccid.io/YAMRD62XIU1
[fccio-uhf]: https://fccid.io/YAMRD62XUHF
[bm]: https://wiki.brandmeister.network/index.php/Hytera/Repeaters
[rd980up]: https://www.manualslib.com/manual/1734111/Hytera-Rd980.html
[rrfw]: https://forums.radioreference.com/threads/some-one-ed-up-a-hytera-rd625-vhf-repeater-when-trying-to-update-the-firmware.490636/
[rrmix]: https://forums.radioreference.com/threads/rd625-does-not-start-in-mixed-mode.396192/
[rracc]: https://forums.radioreference.com/threads/no-duplex-operation-repeater-hytera-rd625-accessory-connector.472064
[falcon]: https://falconinfo.blogspot.com/2014/03/new-hytera-low-cost-wall-mount.html
[twowayradiocenter]: https://twowayradiocenter.com/hytera-rd622i
[atl]: https://www.atlanticradiocorp.com/products/hytera-rd622
[atlpre]: https://reach.dog/shop/atlantic-radio-communications-corp/products/hytera-rd622i-repeater-preowned
[hr652]: https://cdn.shopify.com/s/files/1/0528/3964/5380/files/Hytera-HR652-Compact-DMR-Repeater-User-Manual-V02.pdf
[mslib62]: https://www.manualslib.com/manual/1510161/Hytera.html
[datamatik]: https://www.datamatik.no/media/produkt/200001619.pdf
[rd982]: https://www.twowaydirect.com/hytera-rd982-dmr-uhf-50-watt-repeater/
