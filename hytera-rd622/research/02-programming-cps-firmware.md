# 02: Programming, CPS, firmware and amateur setup (RD622 U(1))

**Date:** 2026-12-17
**Unit:** Hytera RD622 U(1), 400–470 MHz, label version **A7.06.04.000**, FCC ID YAMRD62XU1
**Goal:** a 70 cm DMR repeater for ZDL on Utah Hill, likely on BrandMeister.

Confidence tags: **[confirmed]** = stated by Hytera, the FCC, or a primary doc;
**[reported]** = forum or ham write-up, one or more users; **[unconfirmed]** = inference or
conflicting sources, verify on the bench.

## TL;DR

- The RD622 is the US-market sibling of the RD625 (same FCC family "RD62X"). Hytera
  documents the RD625 far better, so most guidance below is RD625/RD98x material applied
  by analogy.
- **Programming is over USB through the rear DB26 accessory port** with Hytera's **PC40**
  (USB to DB26). Hytera's RD622 brochure lists PC40 as the programming cable. No source
  documents programming over Ethernet.
- **CPS must match the firmware.** A7.06.x firmware almost certainly needs a **V7.06-era
  CPS** to read the unit. Newer CPS (V8.x, V9.x) can convert codeplug *files* but will
  not talk to an A7 radio. Get CPS and firmware from a Hytera dealer.
- **BrandMeister recommends staying on V8 firmware** (tested list: 6.00–8.05). V8.05 is
  also the last that supports RDAC. A7.06 is on BrandMeister's tested list as "7.06",
  so **do not upgrade before you have tried connecting it as is**.
- **IP Multi-Site Connect may need a paid licence key** (SW00008 on "i" models). Whether
  this pre-"i" RD622 has it standard is unknown: check *Feature Controls* on first read.
- Utah uses **−5 MHz on all 70 cm repeaters**: output 447–450 MHz, input 442–445 MHz.
  In CPS the repeater's **TX = output**, **RX = output − 5 MHz**.
- The FCC grant for this exact FCC ID lists **11K0F3E only** for analog, so analog/mixed
  mode is **12.5 kHz narrowband**.
- Identification: use the CPS **CWID** (10 min interval), which BrandMeister's own Hytera
  guide includes as a step.

---

## 0. What the label tells us

| field | value | note |
|---|---|---|
| Model | RD622 U(1) | U(1) = UHF 400–470 MHz |
| FCC ID | YAMRD62XU1 | granted 2014-01-22; 400–406, 406.1–470 MHz; 1–25 W; emissions 11K0F3E, 7K60FXD, 7K60FXW [confirmed, [fccid.io](https://fccid.io/YAMRD62XU1)] |
| Model number | RD622-00000000-000000-U1-0-B | |
| Version | A7.06.04.000 | Factory firmware at build time [unconfirmed]; see §3 |
| Serial | 16713A0071 | |

There is a later grant, **YAMRD62XIU1** (2018-04-25), for the "i" model. It adds
16K0F3E (25 kHz analog) [confirmed, [fccid.io](https://fccid.io/YAMRD62XIU1)]. That is
not this unit.

Another RadioReference user with a US Hytera repeater (RD982S/"RD782S") reports the
**same nameplate version A7.06.04.000** [reported,
[RR thread, 2025-03](https://forums.radioreference.com/threads/rd982s-password-help.485732/)].
A7.06.04.000 looks like a common US-market build of ~2014–2016, not something peculiar
to this box.

---

## 1. CPS (Customer Programming Software)

### Which CPS

- Hytera does **not** have a separate "Repeater CPS" for the RD62x/RD98x generation.
  The same DMR conventional CPS programs portables, mobiles and repeaters. Hytera's Dec
  2018 upgrade notes list one CPS, **V9.00.07.512**, for PD6xx/7xx/9xx, X1, MD655,
  MD785, **RD625, RD965, RD985** [confirmed, distributor doc:
  [TW-Comms Dec 2018 PDF](https://tw-comms.co.uk/wp-content/uploads/2020/03/TW-Comms-Ltd-CPS-Firmware-Upgrade-Dec-18.pdf)].
  (The later HR-series repeaters use a different V3.x CPS/firmware line
  [reported, [RR 2025–26](https://forums.radioreference.com/threads/hytera-cps-and-fw-update.494229/latest)].)
- **CPS version must match the firmware version.** The same Hytera doc says: "CPS
  V9.00.07.512 is only compatible with radios running on firmware versions V9.00.04.405
  (portable/mobile) or V9.00.08.508 (repeater), but can upgrade any configuration files
  from older versions" (Tools > *Upgrade CPS_Data*). A newer CPS opens older codeplug
  *files*; an older CPS cannot open newer files.
  **Inference:** to read an A7.06.04.000 repeater you need a **V7.06.xx CPS** [unconfirmed
  as to exact minor version]. Forum users repeat the same rule: "each specific CPS for each
  specific firmware pairing" matters, and "Please upgrade CPS software!" means the CPS is
  too old [reported,
  [RR search summary](https://forums.radioreference.com/threads/hytera-pd362i-cps-ver-needed-for-5-01xx-fw.480898/latest)].
- **Region builds.** CPS comes in regional variants (e.g. NA). A mismatch gives "CPS area
  doesn't match" [reported,
  [RR](https://forums.radioreference.com/threads/hytera-hp602um-cps-area-dosent-match.443312/)].
  This is a US unit, so ask for the **North America (NA/US)** build.
- **Several CPS versions side by side** are fine: copy the install folder before
  installing the next version, per Hytera's notes (`C:\Program Files (x86)\Hytera\...`)
  [confirmed, TW-Comms PDF above]. Plan on keeping a V7.06 CPS (to read the radio as
  delivered) and, if you upgrade, a V8.05 CPS.

### Where hams legitimately get it

- **Hytera dealers only.** CPS and firmware sit behind the dealer portal. Hytera's own
  guidance is that end users get software "from the provider or local dealer"
  [confirmed, [Hytera blog](https://www.hytera.com/en/connect/blog/how-to-use-hytera-digital-radio-customer-programming-software-cps)].
- **Ham-friendly dealer:** the repeater-builder.com RD982i build article recommends
  **Terry Gillard, NX7R** (Hytera dealer, Henderson NV) for cable, firmware, CPS and
  licence keys [reported,
  [repeater-builder RD982i build PDF](https://www.repeater-builder.com/other-mfrs/pdfs/hytera-rd-982i-dmr-build.pdf)].
- **US resellers** that list Hytera software and licences: Atlantic Radio
  ([software and licences](https://www.atlanticradiocorp.com/collections/hytera-software)).
- **Avoid** Dropbox/Telegram packages passed around on forums. RadioReference bans
  requests for paid vendor software, and the circulating packages have unknown origin
  and, often, no release notes
  [reported, [RR](https://forums.radioreference.com/threads/hytera-cps-and-fw-update.494229/latest)].
- Per this project's rules: **do not commit CPS or firmware binaries**. Record filename,
  version and source in `cps/README` or the project CLAUDE.md.

### Versions to avoid

- **Anything past V8.05 firmware/CPS** if you want BrandMeister and RDAC. BrandMeister
  recommends keeping Hytera repeaters on V8 until further notice, and the repeater-builder
  article says not to go past V8.05 if you want RDAC (XNMS replaces it and BrandMeister
  does not support XNMS) [reported, BrandMeister wiki via search snippet
  ([Hytera/Repeaters](https://wiki.brandmeister.network/index.php/Hytera/Repeaters), page
  bot-blocked when fetched); repeater-builder PDF above].
- **A8 false-VSWR alarms**: "With the latest firmware (A8) there seems to be some bug
  with false VSWR alarms"; workaround is to uncheck the forward power and VSWR alarm options
  [reported, [dmrnet.org](https://www.dmrnet.org/hytera-repeater)].
- **7.0.x to 7.6.x codeplug conversion bug** on an RD625: after a frequency change, the
  BrandMeister dashboard kept showing the old frequency. Fixed by building the codeplug
  from another repeater's file; "the probable cause ... was the upgrade from version 7.0.x
  to 7.6.x" [reported, [dmrnet.org](https://www.dmrnet.org/hytera-repeater)]. This unit
  is 7.06, so if the previous owner's codeplug behaves oddly, start from a clean default.

### Windows compatibility

- CPS is Windows-only. popbox and probe are Linux, so this needs a **Windows PC or a
  Windows VM with USB passthrough** [unconfirmed whether VM passthrough is reliable with
  the Hytera USB driver; a bare-metal Windows laptop is the safer first try].
- Driver: "Hytera Digital USB Driver". Forum users name **V5.30.42.0** and, for Windows 11,
  **USB_Driver_V5_38_20_0**; one says firmware up to V9 worked only with an older driver.
  If the repeater shows a yellow triangle in Device Manager, swap drivers
  [reported, [RR RD982S thread, 2025-09](https://forums.radioreference.com/threads/need-help-hytera-rd982s.491974/page-2)].
- Power the repeater fully before plugging in the cable [reported, same thread].
- Old V7-era CPS on Windows 11 is untested here. One RD625 owner using Windows 11 saw the
  programming software crash and had to kill it in Task Manager
  [reported, [RR RD625 thread, 2025-07](https://forums.radioreference.com/threads/some-one-ed-up-a-hytera-rd625-vhf-repeater-when-trying-to-update-the-firmware.490636/latest)].
  Windows 10 is the conservative choice [unconfirmed].

---

## 2. Programming cable

| part | what it is | RD62x? | source |
|---|---|---|---|
| **PC40** | USB to **DB26**, 1.2 m, "DB26 plug for mobile radios and repeater" | **Yes.** Hytera lists RD625; the **RD622 brochure names PC40** as its programming cable | [Hytera PC40](https://www.hytera.com/eu/products/cables/pc40), RD622 brochure ([PDF](https://cdn.shopify.com/s/files/1/0062/0845/4744/files/RD622i_Brochure.pdf)) |
| **PC75** (EOL) | USB programming cable **with toggle switch**, 26-pin D-sub | Hytera's RD625 accessory list includes it; Passion Radio sells it as the RD625 cable "to program ... as well as update the firmware" | [Hytera RD625 page](https://www.hytera.com/eu/products/dmr-system/rd625), [Passion Radio](https://www.passion-radio.com/hytera/rd625-cable-709.html), [Lieske](https://industry-electronics.com/hytera/pc75-programming-cable-dmr-repeater-toggle-connection-26-pin-sub-lieske_1628342.htm) |
| PC47 | USB to **10-pin aviation** connector, CPS/DL toggle | **No.** It fits the RD98x front panel and mobiles, not the RD62x | [Hytera PC47](https://www.hytera.com/eu/products/cables/pc47), repeater-builder RD982i PDF |
| PC49 | DB26 to DB26 back-to-back data cable | Linking two repeaters, not programming | Hytera RD625 page |

**Conflict:** PC40 vs PC75. Reading the two Hytera listings together: PC40 is the plain
programming cable; PC75 adds a toggle, which on Hytera cables usually selects CPS vs
firmware **download** mode (as on PC47, "toggle switch CPS/DL"). **Inference:** PC40 is
enough for programming, and PC75 may be needed for firmware upgrades or recovery
[unconfirmed]. Ask the dealer before buying, and buy the one that does both if available.

- **Generic cables:** Hytera programming is native USB, so a DB26 cable that carries the
  repeater's USB D+/D− lines works; there is no serial chip involved [unconfirmed]. Users
  report mixed luck with aftermarket cables ("real and aftermarket cables each work on some
  radios and not others") [reported,
  [RR](https://forums.radioreference.com/threads/need-help-hytera-rd982s.491974/page-2)].
  Buy a genuine PC40.
- **Pinout:** no published DB26 pinout was found for the RD62x. Hytera's service manual is
  the authoritative source. Not needed if you buy PC40.
- **Ethernet programming: no evidence.** The RJ45 port (on the side of the RD622, per the
  brochure) serves IP Multi-Site Connect, RDAC remote monitoring/control, and dispatch.
  No source documents CPS reads or writes over IP for the RD62x [unconfirmed]. RDAC
  (≤V8.05) offers remote monitor, enable/disable and channel change, which helps on a
  hilltop, but codeplug changes need the cable on site.

---

## 3. Firmware

### Version history (what is known)

| version | source / note |
|---|---|
| 6.00, 6.05, 7.00, **7.06**, 8.00, 8.05 | BrandMeister's tested Hytera firmware list [reported, [dmrnet.org](https://www.dmrnet.org/hytera-repeater); BrandMeister wiki snippet] |
| **A7.06.04.000** | this unit's label; also on another US repeater's nameplate (RR 2025-03) |
| A8.01.03.001 | an RD625 VHF's original firmware [reported, RR 2025-07] |
| V8.05.07.004 | upgrade an RD625 owner attempted (failed) [reported, RR 2025-07] |
| **V9.00.08.508** | Hytera Dec 2018 release for RD625/RD965/RD985, paired with CPS V9.00.07.512 [confirmed, TW-Comms PDF] |

There is no public Hytera release-note history for the RD62x. One RR poster says Hytera
stopped publishing release notes [reported].

The "A" prefix: seen on Swedish (A8.01.03.001) and US units, so it is not a US region
marker [unconfirmed what it denotes].

**Which version fixes IP Multi-Site / BrandMeister?** No source names one. The
practical guidance is that **V6–V8.05 work with BrandMeister**, V8 is recommended, and V9
needs `Repeat Request Priority = IP Connect Repeating` to stop dropped calls [reported,
BrandMeister wiki snippet]. BrandMeister's 2024 changelog notes "improved support of
fresh Hytera Repeater firmwares" without naming versions
([Changelog](https://wiki.brandmeister.network/index.php/Changelog)).
**Recommendation:** try A7.06 on BrandMeister first. Upgrade to V8.05 only if something
specific fails, and with dealer-supplied files.

### Reading the current firmware

Read the repeater with matching CPS, then look at **Radio Information** (Firmware Version,
Model Number). Hytera's upgrade guide says to check both before any upgrade and warns
that "if the firmware version is not applicable, do not upgrade, as the repeater may be
damaged" [confirmed, Hytera RD98X Upgrade Manual via
[ManualsLib](https://www.manualslib.com/manual/2296829/Hytera-Rd98x.html), now 410 Gone;
quoted from search summary].
That same RD98X guide's applicable-version table includes **A7.06.04.000** and
A8.00.09.001. That is RD98x, not RD62x, so it does not by itself prove the RD622 can
upgrade from A7.06.04.000 [unconfirmed for RD62x].

### Upgrade procedure and tool

- Tool: Hytera **Radio Upgrade Kit** ("FK", firmware upgrade kit), installed per version
  under `C:\Program Files (x86)\Hytera RCPs\UpgradeKit` [confirmed, TW-Comms PDF].
- Order: (1) read and save the codeplug with the *old* CPS, (2) run the upgrade kit,
  (3) open the saved file in the *new* CPS, run Tools > Upgrade CPS_Data, (4) write it
  back [confirmed, TW-Comms PDF].
- **Licences can be lost or need re-entry after a major upgrade** [unconfirmed]. Record
  Feature Controls before upgrading.

### Risks

- **"Radio is blocked!"** An RD625 owner tried V8.05.07.004, then V9; the repeater stopped
  booting and CPS reported "radio is blocked!". Replies blamed a read/write password
  entered wrong too many times, or a prior disable command, rather than the firmware; it was
  later fixed privately [reported,
  [RR 2025-07](https://forums.radioreference.com/threads/some-one-ed-up-a-hytera-rd625-vhf-repeater-when-trying-to-update-the-firmware.490636/latest)].
  **Do not guess passwords repeatedly.**
- **Boot/recovery mode** exists on RD98x: power off, ground a pin via an SM16A1 mic, hold
  PTT, power on, LED turns red [reported, RR RD982S thread, from the service manual].
  Not verified for the RD62x.
- **Region locks:** none reported for the RD62x, but region-mismatched CPS refuses to
  read [reported].
- Power interruption during flashing is the classic bricking cause. Run on a bench supply,
  not on the site's AC.

### Licence keys (feature controls)

- **IP Multi-Site Connect = SW00008** on current/"i" models. Without it the IP settings
  are greyed out. The dealer needs the codeplug and serial number, then you install the key
  in CPS under **Tools > Feature Controls** [reported,
  [RR](https://forums.radioreference.com/threads/active-ip-multi-sit-conect.483872/)].
  One poster priced it at **US$250** for the RD982 line [reported, same thread].
  The RD622i dealer listing says "Multiple DMR Sites via IP (License Required) SW00008"
  [reported, [Atlantic Radio](https://www.atlanticradiocorp.com/products/hytera-rd622)].
- The repeater-builder RD982i guide: the IP Multi-Site Entitlement key "MUST be
  installed" for BrandMeister and can be emailed and self-installed; the **WB (25 kHz)
  entitlement** requires a dealer's service software [reported, repeater-builder PDF].
- **This RD622 (pre-"i", 2014 FCC grant): unknown.** It may have IP Connect standard or
  may need SW00008. **Check on first read**: Tools > Feature Controls, and whether the IP
  Connect fields are greyed out [unconfirmed].
- Another optional licence, **SW00156 "Terminal Disable CPS read"**, blocks reading
  entirely ("Radio reading not allowed") [reported,
  [RR](https://forums.radioreference.com/threads/need-help-hytera-rd982s.491974/page-2)].

---

## 4. Amateur setup specifics

### Frequencies and offset

- **Utah: "a negative 5 MHz split for all repeater operation"** on 70 cm. Repeater
  outputs **447.000–450.000 MHz**, inputs **442.000–445.000 MHz**, 25 kHz channels
  [confirmed, [Utah VHF Society band plan](https://utahvhfs.org/bandplan1.html)].
  The page does not cover St. George or Washington County specifically. Coordinate through
  UVHFS. ZDL's existing machine is 448.150 out / 443.150 in (see
  `../../allstar/research/07-zdl-utah-hill-fusion-analog-bridge.md`).
- In Hytera CPS, each channel has separate **Tx Frequency** and **Rx Frequency**, from
  the repeater's point of view [unconfirmed exact field names]:
  - **Tx = output** (e.g. 448.xxx MHz)
  - **Rx = input = output − 5.000 MHz** (e.g. 443.xxx MHz)
  Entering them from the user radio's perspective (swapped) is a common mistake.
- **Channel spacing:** 12.5 kHz for digital. Analog on this FCC ID is 11K0F3E only,
  i.e. **12.5 kHz narrowband** [confirmed by the grant; the 25 kHz WB option is a
  dealer-installed entitlement on later "i" models].

### Duplexer

- The RD622 is "3 in 1: RF, power supply, & **optional** duplexer" with an "optional mini
  duplexer" [confirmed, RD622 brochure]. Owner believes this unit has one fitted
  (2026-12-17, not yet opened). Counting ports does not tell: the rear always has two N
  ports (ANT/TX and RX); with the internal duplexer fitted, ANT/TX becomes the single
  antenna port (service manual §2.1, §7.3; see note 01). Open the lid to confirm.
- A factory internal duplexer is tuned to one sub-band and split. A commercial unit is
  likely tuned somewhere in 450–470 MHz, not 442/447 MHz with 5 MHz spacing [unconfirmed].
  Read the duplexer's own label.
- Compact external duplexers at 5 MHz spacing on 70 cm are marginal for a busy hilltop.
  Example: Procom MPX 70/6 L, 406–440 MHz (H: 430–470 MHz), 5–7 MHz spacing option,
  isolation **>80 dB at 5–7 MHz**, 25 W max, N connectors
  [confirmed, [Amphenol Procom](https://amphenolprocom.com/products/filters/353-mpx-70-6)].
  Hytera lists **BRK23** as a "built-in duplexer mounting kit" for the RD625
  [confirmed, Hytera RD625 page]. For Utah Hill, plan on a proper cavity duplexer (site
  RF environment is the subject of research note 01/03).

### DMR identity, color code, timeslots

- **Repeater Radio ID:** request a **repeater ID** (6 digits) from
  [RadioID.net](https://radioid.net) under the trustee's call (ZDL club call, W7ZDL).
  Enter it in **Conventional > Digital Common > Basic > Radio ID**
  [confirmed, [BrandMeister Hytera guide](https://help.brandmeister.network/repeaters/connecting-repeaters/hytera/)].
- **Radio Alias:** callsign first, e.g. `W7ZDL` or `W7ZDL-UH`
  (Common > Setting > Basic) [confirmed, BM guide].
- **Color code:** 0–15, set per digital channel. A repeater has one color code
  [reported, general DMR]. CC1 is the usual ham default; ask UVHFS whether it assigns one.
- **Timeslots:** for BrandMeister, set **Digital IP Multi-Site Connect = Slot 1 & Slot 2**
  on the digital channel [confirmed, BM guide]. Talkgroup-to-slot mapping (static TGs,
  e.g. statewide on TS1, local TG 9 / cluster on TS2) is set in BrandMeister SelfCare, not
  in the codeplug [unconfirmed which TGs ZDL wants; decide in the allstar project].
  An RD982i ham owner notes that restricting talkgroups via the repeater's contact list
  doesn't stop users with the right CC and slot [reported,
  [RR](https://forums.radioreference.com/threads/understanding-the-hytera-contact-list-repeater-side-r982i.467233)].

### BrandMeister CPS settings (from BrandMeister's Hytera guide)

| CPS path | setting |
|---|---|
| Conventional > General Setting > Network > Basic Setting | DHCP or **static IP** (static strongly recommended: "when the DHCP lease expires, you will need to reboot the repeater" [reported, repeater-builder]) |
| ... > Network > IP Connect Configuration | Repeater Type **Slave** (IP Multi-Site Slave); Jitter Buffer **8**; Master UDP Port **50000**; IP Connect Net UDP Port **50000**; Voice & Data on, UDP **50001**; RDAC on, UDP **50002**; Master Domain Name on only with reliable DNS, else master IP |
| Conventional > Channel > Digital Channel | Digital IP Multi-Site Connect: **Slot 1 & Slot 2** |
| Conventional > Zone | channel must be a zone member |
| Conventional > General Settings > Setting > Power On | default channel = the digital (or mixed) channel |
| Conventional > General Setting > Accessories > Priority Control | Path Priority **Repeat Request**; Repeat Request Priority **IP Connect Repeating** |
| Conventional > General Setting > CWID | callsign, TX interval **10 min** |

Source: [help.brandmeister.network Hytera](https://help.brandmeister.network/repeaters/connecting-repeaters/hytera/)
[confirmed], with [dmrnet.org](https://www.dmrnet.org/hytera-repeater) giving the same
ports [reported]. Choose the US master from BrandMeister's master list.

Gotchas:
- **Network Authentication Key** must end up blank, and Hytera mishandles an empty field.
  Workaround: type something, write, clear it, write again [reported, dmrnet.org and
  repeater-builder]. Do not touch the Air Interface Authentication Key or XNMS access code
  [reported, repeater-builder].
- Uncheck the alarm settings (forward power/VSWR); they spam BrandMeister and A8 has false
  VSWR alarms [reported].
- Behind NAT, remove old port forwards and use BrandMeister's **TellusAgent** where
  multiple repeaters share one IP [reported, dmrnet.org].

### Station identification (FCC §97.119)

- §97.119(a): ID "at the end of each communication, and at least every 10 minutes";
  §97.119(b)(1) allows CW ID, and "when keyed by an automatic device used only for
  identification, the speed must not exceed 20 words per minute"; (b)(2) allows phone in
  English [confirmed, [47 CFR 97.119](https://www.law.cornell.edu/cfr/text/47/97.119)].
- DMR embedded data and talker alias are not among the ID methods in (b). Users speaking
  their call satisfy their own ID; the **repeater** must still ID under the trustee call.
- Hytera's CPS has a **CWID** function (callsign + TX interval) that BrandMeister's guide
  tells sysops to set to 10 minutes [confirmed, BM guide]. The repeater-builder RD982i
  article notes the repeater "has a built-in CW ID", so no external controller is needed
  [reported]. Set the CWID callsign to the repeater licensee's call and the interval to
  10 minutes or less. Keep the speed at or below 20 WPM if CPS exposes it [unconfirmed
  whether it does].
- The CWID is sent as tone-modulated FM on the output [unconfirmed]; on a digital-only
  channel, check that it actually transmits (watch a scanner or SDR).
- BrandMeister does not ID the repeater for you.

### Mixed mode, power, hang time, TOT

- **Mixed mode:** the RD62x "auto switch[es] between Analog and Digital mode" [confirmed,
  RD622 brochure]. The repeater-builder article sets Power On mode to **DMM (Dynamic
  Mixed Mode)** for FM plus DMR [reported]. Analog here is 12.5 kHz only. For a BrandMeister
  machine, digital-only is simpler. Mixed mode lets an analog carrier hold off DMR traffic.
- **TX power:** 1–25 W continuous, "RF power is switchable from 1 W to the 25 W rated
  power" [confirmed, FCC grant and brochure]. CPS exposes per-channel High/Low;
  the actual High/Low levels may be a dealer tuning setting [unconfirmed]. 100 % duty
  cycle is rated. Behind a duplexer and feedline, 25 W at the repeater still makes ~15 W at
  the antenna port.
- **Hang time and TOT:** digital repeater hang time (call hang / channel hang) lives
  under Digital Common or the channel; TOT per channel [unconfirmed exact paths]. Starting
  values: TOT 180 s, call hang 3–5 s; keep BrandMeister's own timers in mind.

---

## 5. Read password / factory reset on a used unit

Options, in order:

1. **Ask the seller** for the codeplug file and passwords.
2. **Try a read with matching CPS once.** If it asks for a password, stop. Repeated wrong
   attempts are the suspected cause of "radio is blocked!" [reported, RR 2025-07].
3. **Dealer.** The official path. A dealer can supply matching CPS and firmware, and
   possibly service tools. Some suggest Hytera's repair depot with proof of purchase
   [reported, [RR search summary](https://forums.radioreference.com/threads/hytera-md782.500396/)].
4. **Firmware upgrade then "Reset Default Data"** with the matching CPS, then power cycle.
   Reported to clear the read password on some Hytera mobiles (MD782), but not on newer
   firmware and needs the exact matching CPS [reported, RR MD782 threads]. Unverified on
   RD62x repeaters, and it risks the "blocked" state.
5. An RD982S/RD782S with **the same A7.06.04.000 label** was password-locked; CPS "wipe"
   failed with a mismatch error. A forum member resolved it privately, with no method
   posted [reported, [RR 2025-03](https://forums.radioreference.com/threads/rd982s-password-help.485732/)].
6. **SW00156** "Terminal Disable CPS read" licence, if installed, blocks reads regardless;
   only writing a saved codeplug works [reported].

RadioReference moderators do not allow discussion of password bypasses, so details there
are thin.

---

## Open questions (resolve on the bench)

- Exact firmware and CPS version from Radio Information. Does A7.06.04.000 = the running
  firmware?
- Is IP Multi-Site Connect enabled, or does it need SW00008?
- Internal duplexer fitted? If so, its band and split.
- PC40 vs PC75 for firmware download.
- Does CWID transmit on a digital-only channel, and at what speed?
- Is a read password set?

---

## First bench session checklist

Prereqs: Windows PC (Win 10 preferred) with Hytera USB driver; **CPS V7.06.xx (NA)** and,
if available, V8.05 CPS; genuine **PC40** cable; 13.6 V bench supply ≥ 8 A (label: 5.5 A
TX); **dummy load rated ≥ 50 W** on the TX/antenna port; in-line wattmeter; a DMR handheld
(e.g. `../dm-1701/`); SDR or scanner; notebook.

1. **Photograph** the unit: front panel, rear ports, side RJ45, antenna port(s),
   duplexer label if visible. Save to `images/`.
2. **Open the lid** and confirm the internal duplexer (believed fitted). Photograph its
   label: part number, TX/RX frequencies, split. Note which rear N port is the antenna.
3. **Connect the dummy load** before applying power. Never power up barefoot: a repeater
   can key on power-up (CWID, beacon).
4. Power from the **bench supply** (not AC) so a flash can't be interrupted by an outlet.
   Watch the front LEDs; note the boot sequence.
5. Power fully on, **then** plug in PC40. Check Device Manager for the Hytera USB device.
6. **Read** with the matching CPS. If it prompts for a password: stop, do not guess,
   go to §5.
7. **Save the codeplug immediately**, untouched, as
   `cps/2026-12-17-as-received-A7.06.04.000.<ext>`. If it contains passwords or
   network keys, keep it in the gitignored path.
8. **Record** from Radio Information: model number, serial, firmware version, CPS
   version used, band range, and **Tools > Feature Controls** (IP Multi-Site, WB,
   anything else). Put these in `../CLAUDE.md` and `README.md`.
9. **Screenshot** every page of the as-received codeplug (channels, zones, network,
   CWID, alarms, accessories/priority, passwords page) into `cps/screens/`.
10. **Check for passwords** set in the codeplug (read/write password, Network
    Authentication Key, Air Interface key). Note which are set; do not commit values.
11. Make a **working copy** of the codeplug. Change only:
    - one digital channel: Tx = planned output (e.g. 44x.xxx MHz), Rx = Tx − 5.000 MHz,
      colour code, 12.5 kHz
    - power = **Low**
    - Radio ID (if issued yet) and Radio Alias = callsign
    - CWID callsign, 10 min interval
    - power-on channel = this channel
12. **Write** the working copy, power cycle, re-read, and diff against what you wrote.
13. **Key up** with the handheld on the input frequency (low power, close range, into the
    repeater's RX port or with the dummy load on TX and a short antenna on RX if
    separate). Confirm the repeater keys, and read forward power on the wattmeter.
14. Switch power to **High** briefly; record forward power at High and Low. Record supply
    current. Log to `measurements/2026-12-17-power.md`.
15. **Listen** on an SDR at the output: confirm DMR bursts on the right frequency and the
    CWID (record its speed and whether it goes out on a digital-only channel).
16. Note **TOT and hang time** defaults; test TOT by holding PTT.
17. **Do not upgrade firmware this session.** Connecting to BrandMeister (static IP,
    settings table in §4) is the next session's job; upgrade only if A7.06 fails there.
18. Write up results in `research/` or `measurements/` and update the open questions above.
