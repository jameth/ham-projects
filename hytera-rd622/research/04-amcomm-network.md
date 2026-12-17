# 04 — AmComm: what it is, and how the RD622 joins it for ZDL

Research note, 2026-12-17. Question: Utah DMR repeaters have reportedly moved from
BrandMeister to "AMCOMM". What is that network, how would a Hytera RD622 (original 2014
model, firmware A7.06.04.000, 70 cm) connect to it, and what does that change in the
BrandMeister plan in `03-networking-brandmeister-zdl.md`?

**[unconfirmed]** marks a claim I could not pin to a source. **[inferred]** marks my
reading of live data, not a statement by anyone. The live data was pulled on 2026-12-17
from AmComm's dashboard JSON (`http://<server>.amcomm.network/api/{site,status,service,matrix,bridge}`),
the BrandMeister device API (`https://api.brandmeister.network/v2/device/<id>`) and the
RadioID repeater API (`https://radioid.net/api/dmr/repeater/?state=Utah`). Expect it to drift.

## TL;DR

- **The name is "AmComm"** (AmComm DMR/C4FM Network, <https://amcomm.network>). It is a
  US-wide hobby network, not a Utah club. Its sysop is Curtis, N9INK (Arkansas), and it runs
  about ten regional servers with a toll-free support line. Utah is one user of it, and Utah
  traffic is concentrated on the **AmComm "WEST" server** (`31010` and `3105` are two names
  for the same box).
- **The software is not c-Bridge and not BrandMeister.** The WEST, Central and EAST servers
  run **FreeSTAR "System X" / RYSEN DMRMaster+** (dashboard v1.6.6). The Arkansas master and
  some others are FreeDMR-type. There is also a DMR+ **IPSC2** server and a **YCS-313**
  C4FM server. System X advertises **native Hytera IP Multi-Site Connect** (UDP
  50000/50001/50002), native MOTOTRBO, and MMDVM Homebrew (62031).
- **The Utah move is real but partial.** The DMR-Utah/UtahDRN repeaters stopped reporting
  to BrandMeister in Sep–Oct 2025 and are on AmComm WEST today. Some Utah repeaters are still
  on BM (Logan 314902, Woods Cross 314915, the Packet Intertie). I found no written
  announcement or reason.
- **A Utah RD622 already made this move.** Repeater 314907 (Tooele/South Mtn) was reported
  to BM as an **RD622** until 2025-10-25 and is connected to AmComm WEST now. Promontory
  314908, which BM saw as a **Hytera HR652**, is there too.
- **Southern Utah has nothing on AmComm today.** The only St. George DMR repeater of note,
  448.050 (312399), was last seen on BM on 2023-08-06. AmComm already has a **"Southern Utah"
  TG 31494**. ZDL on Utah Hill would be the first Southern Utah repeater on AmComm.
- **The SW00008 IP Multi-Site Connect licence still matters, more than before.** Every IP
  path out of a Hytera, including native System X, IPSC2 and the HHB bridge, uses IP
  Multi-Site Connect. Without the licence the RD622 cannot be networked at all.
- **Cross-mode is easier on AmComm.** AmComm says outright *"YES we allow bridging to ASL,
  XLX, YSF, URF and more"*, with no registration and no TG time limits. A DVSwitch
  MMDVM_Bridge joins like any hotspot. AmComm also runs its own YCS-313 that takes a **DR-2X
  directly over IMRS** and already pairs some DMR TGs with YCS DG-IDs. That is useful, and it
  is also a loop hazard (§5).

## 1. What AmComm is

### 1.1 Identity, operator, contact

| | |
|---|---|
| Name | "AmComm DMR/C4FM Network" ([amcomm.network](https://amcomm.network)); also written "AMCOMM" ([LMARC](https://lmarc.net/club/dmr/), net-schedule entries) |
| Operator | Master dashboard footer: *"SYSOP Curtis - N9INK"*; WEST/Central/EAST `api/site` lists contact "Curtis", `admin@amcomm.network`. The Alabama server lists *"SYSOP Doug - W4DBG"* ([3101 dashboard](http://3101.amcomm.network)). N9INK holds an Arkansas licence and runs a Washington County, AR node ([RepeaterBook FCC record](https://www.repeaterbook.com/fcc/record.php?call=N9INK)) |
| Self-description | *"AmComm DMR Project Created for Amateur Radio Operators By and for Hams that want to be treated fairly with respect."* ([3101 dashboard](http://3101.amcomm.network)) |
| Stance | *"No Brandmeister Bullshot! No sign up or registration required to use our network… No 'HotSpot Security' password… No Time Limits on any talkgroup. YES we allow bridging to ASL, XLX, YSF, URF and more. YES, You can request a talk group."* ([wiki: Get Started](https://wiki.amcomm.network/en/eget-connected)) |
| Support | Toll-free **1-888-944-4334 ext 103** (US/Canada) ([wiki: Contact](https://wiki.amcomm.network/en/contact)); osTicket helpdesk <http://helpdesk.amcomm.network> (register first; it warns that iCloud/Comcast addresses do not receive its mail); Facebook group <https://www.facebook.com/groups/250218514693291>; Telegram link on the [master dashboard](http://31051.amcomm.network) |
| Fees, membership | None found. "No sign up or registration required" (wiki). **[unconfirmed for repeaters; ask]** |
| History | No founding date or history found. The site and helpdesk are © 2026, and the wiki assets date from 2025 **[unconfirmed]**. Outside Utah it shows up in Tennessee ([LMARC](https://lmarc.net/club/dmr/), TG 43389 "SouthEast Link"), Alabama, Arkansas, Florida, New England and Michigan (net schedule) |

There is no Utah AmComm organisation. The Utah side is **UtahDRN** (Utah Digital Repeater
Network, <https://utahdrn.org>), which absorbed DMR-UTAH: *"DMR-UTAH is now part of the Utah
Digital Repeater Network (UtahDRN)"* ([dmr-utah.net](http://www.dmr-utah.net/)). UtahDRN
calls itself a non-profit ([utahdrn.org](https://utahdrn.org/)). Its DMR pages are still
marked "Legacy reference — maintainer verification needed", its contact form is not wired
up (it returns a config error), and its codeplugs are 2019–2022 BrandMeister files
([codeplugs](https://utahdrn.org/dmr/codeplugs.php)). The only live contact is its
**Discord** (<https://discord.gg/n4baqnDFkN>). The **Utah VHF Society** coordinates
frequencies; I found no UVHFS statement about AmComm ([utahvhfs.org](https://utahvhfs.org/)).

### 1.2 When and why Utah moved

No announcement found (searched UtahDRN, UVHFS, RepeaterBook, Reddit, RadioReference, ASL
forum). The evidence is circumstantial:

- **BrandMeister last-seen dates** (BM device API, 2026-12-17):

  | ID | Site | BM hardware | Last on BM | On AmComm WEST now |
  |---|---|---|---|---|
  | 314900 | N6DVZ Salt Lake / Ensign Pk | Motorola M27… | 2025-09-22 | yes |
  | 314901 | KC7WSU/KC7WST West Mtn | Motorola M27… | 2025-10-16 | yes |
  | 314904 | NU7TS Riverside | Motorola M27… | 2025-09-19 | (314902 "Riverside" is) |
  | 314907 | N6DVZ Stockton/Tooele, South Mtn | **RD622** | 2025-10-25 | yes |
  | 314908 | WA7KMF Promontory | **Hytera HR652** | 2026-02-10 | yes |
  | 312462, 314140 | NG6K Cedar Hills, Provo (900 MHz) | Motorola M27… | Oct 2025 | yes |
  | 314902 | NU7TS Logan | Motorola | **today** | listed (see below) |
  | 314915 | K7BBR Woods Cross | MMDVM | **today** | no |

  So the DMR-UTAH/UtahDRN core moved in **Sep–Oct 2025** **[inferred]**. (Both BM and
  AmComm list "314902": BM says Logan and AmComm says "Riverside, UT". That looks like a
  re-used or mislabelled ID; ask.)
- **NG6K's RadioID entries** say: *"AmComm DMR is the primary network… BrandMeister
  accessible through DMRGateway and appending 8 (eight) in front of a talkgroup ID… BM Utah
  Statewide 3149 becomes 8003149"* ([RadioID 314961/315069](https://radioid.net/api/dmr/repeater/?state=Utah)).
  RadioID marks 312462, 314031, 314140, 314781, 314845, 314961, 315069, 315097 and 315195
  as `ipsc_network: AmComm`.
- **Holdouts and pushback.** The Packet Intertie (KK7GKG) DMR page: *"This is NOT AmComm
  DMR… an independent system… on the Brandmeister network… please use one of the Utah DRN
  repeaters instead"* ([pin.kk7gkg.com/dmr](http://pin.kk7gkg.com/dmr/)). RepeaterBook notes
  on KK7GKG changed to "Brandmeister - Not AMCOMM" on 2026-05-25 (per search summary
  **[unconfirmed]**). BARC's Cache Valley list mixes "Amcomm Server Dashboard" and
  "BrandMeister Dashboard" links ([barconline.org](https://barconline.org/repeaters/)).
- **Why:** not stated anywhere I found. AmComm's own pitch (no TG time limits, no hotspot
  passwords, bridging to ASL/YSF allowed) answers the restrictions note 03 ran into on BM
  USA: the 15-min dynamic timeout, the peer-bridging ban, and DVSwitch accounts disabled on
  3100/91/93. That a 2025 BM USA policy change triggered the move is plausible but
  **[unconfirmed]**. Ask UtahDRN.

**Conclusion:** "Utah switched to AmComm" is true of the UtahDRN (ex-DMR-UTAH) statewide
network, which is the network most Utah DMR users mean. It is not true of every Utah DMR
repeater.

### 1.3 Utah and Southern Utah repeaters

The AmComm WEST `api/status` on 2026-12-17 showed **82 peers**: 12 repeaters (10 in Utah,
2 in Idaho) and 70 hotspots. Utah repeaters: KC7WSU West Mtn 314901; N6DVZ Ensign Pk 314900
and South Mtn 314907; NG6K Cedar Hills 312462, Provo BYU 314140, Lake Mtn 314961, Cache
315069 and Shepard Pk 315097; NU7TS Riverside 314902; WA7KMF Promontory Pt 314908. **None
are south of Utah County.**

Southern Utah DMR status:

- 312399, 448.050 −5 CC1 St. George (RadioID: *"TS1 - 3149 Utah Static // TS2 - 31494 So
  Utah Static"*). Last on BM **2023-08-06**, master 3103. Not on AmComm. Appears dark
  **[inferred]**.
- 314911/314912 (St. George 448.475/447.800) and 314914 (St. George 447.350, CC3): last seen
  on BM 2022-07-19. Dead.
- 313836 "Washington County" 224.740: last seen on BM 2024-04-13. Dead.
- **UHDARC** runs a 224.900 repeater on **Utah Hill** in its AllStar-linked system (master
  node 573470). Its site says *"AmComm is linked; BrandMeister TG 313040 is active but
  standalone"* ([uhdarc.org](https://uhdarc.org/)). AmComm lists TG **313040 "Utah High
  Desert Amateur Radio Club"**. So an AmComm DMR↔AllStar link already reaches Utah Hill
  through UHDARC. That matters for loop planning (§5).

## 2. Technical: servers, protocols, bridging, TGs

### 2.1 Servers

From [amcomm.network/dashboards](https://amcomm.network/dashboards), the [wiki server
list](https://wiki.amcomm.network/en/servers), each server's `api/site`, the Pi-Star host file
([DMR_Hosts.txt](https://www.pistar.uk/downloads/DMR_Hosts.txt), updated 17-Dec-2026) and DNS:

| Name(s) | IP (2026-12-17) | Software (evidence) | Notes |
|---|---|---|---|
| **31010 "Seattle" = 3105 "Los Angeles"** → "AmComm DMR/C4FM-**WEST**" | 172.232.161.144 | System X / RYSEN (`IPSC2-MONITOR dashboard client © 2026 Shane Daley, M0VUB`, version 1.6.6) | **Utah lives here.** 82 peers, about 44 bridges |
| 3102 "Atlanta" = 3106 "Miami" → "Central" | 45.79.217.167 | System X 1.6.6 | Has **native Motorola IPSC repeaters** connected (`"ser": "Motorola IPSC Repeater"`, fw 04.02.04.01) |
| 3108 "New Jersey" = 3109 "DC" → "EAST" | 172.104.11.160 | System X 1.6.6 | |
| 31051 Arkansas ("AmComm - Master"), 3101 Alabama, 3103 Chicago, 3104 Dallas | 86.63.149.47 (31051) | FreeDMR-type: Pi-Star names them `FD_AmComm_*`; FDMR-Monitor-style dashboard | Pi-Star port 62031 |
| `ipsc2.amcomm.network` | 45.33.17.82 | **DMR+ IPSC2** (DG1HT/DL5DI/OE1KBC dashboard) | Pi-Star `DMR+_IPSC2-AmComm`, ID 169720, port 55555 |
| `imrs.amcomm.network` / YCS-313 | 139.177.204.137 (DR-2X IMRS target) | YCS (DG1HT/DL5DI/OE1KBC) | C4FM; DR-2X connects over IMRS ([PDF](https://amcomm.network/downloads/Connecting_DR2-X_to_YCS-313.pdf)) |

Hotspot connection is plain MMDVM Homebrew on **62031** with a generic password published in
the Pi-Star host file ([Pi-Star guide PDF](https://amcomm.network/downloads/Configure_Pi-Star_to_connect_to_AmCommNetwork.pdf),
[wiki: Pi-Star](https://wiki.amcomm.network/en/pi-star)). The System X dashboards have a
"Selfcare" login (`/dashboard/sslogin.php`) for statics. The wiki says the "PASS=" options
string is "No longer needed" there ([wiki: servers](https://wiki.amcomm.network/en/servers)).

**System X protocol support**, from FreeSTAR, whose network the software comes from: *"The
master server core runs RYSEN DMRMaster+"*, with *"Hytera IP Site Connect Native
Connectivity"* as a *slave-type* connection on **P2P 50000, voice 50001, RDAC 50002**;
*"Motorola MotoTRBO Native Connectivity"* on 56002; and HomeBrew/MMDVM on 62031
([freestar.network/systemx-dmr](https://freestar.network/systemx-dmr/)). FreeSTAR closed its
own IPSC2 server in favour of System X ([FreeSTAR notice](https://freestar.network/?p=5100)).
IPSC2 is the older platform.

### 2.2 How Utah's repeaters attach (important nuance)

Every Utah repeater on WEST, including the Motorola XPRs and the Hytera RD622/HR652,
reports `"hardware": "MMDVM"`, `"ser": "MMDVM_FreeDMR"`, `"firm": "DMRGateway-20200421"`,
with frequency strings like `447.8125@+0.5` (`api/service`). The two Motorolas on the
Central server instead report `"Motorola IPSC Repeater"`. So **Utah's commercial repeaters
are not attached natively. Something speaking Homebrew sits in front of them.** Candidates:
a UtahDRN-run FreeDMR/HBlink-family server (FreeDMR/HBlink peers send configurable
SOFTWARE_ID/PACKAGE_ID strings), or per-site DMRGateway, as NG6K describes
**[inferred; ask UtahDRN]**. NG6K's notes show DMRGateway doing AmComm primary plus BM on
prefix 8. UtahDRN also runs a multi-mode bridge (§2.4).

So the RD622 has two possible ways in: **native to AmComm System X** (as the Central
Motorolas do), or **through UtahDRN's layer** (as the other Utah Hyteras appear to). Which
one fits depends on what UtahDRN runs. That is the first question to ask.

### 2.3 Bridging and BrandMeister

- AmComm is **not bridged to BrandMeister**. TG bridge requests to other networks are
  welcome by ticket, *"( sorry no brandmeister )"*
  ([wiki: request](https://wiki.amcomm.network/en/request)). BM USA bars bridging to it
  anyway (note 03 §2.2).
- AmComm TGs are bridged to TGIF, ADN, DMR Central, HAM United and others case by case
  (net schedule: TG 31850 ↔ TGIF 850; TG 310124 ↔ TGIF 31011; 73237 shared with ADN/TGIF/DMR
  Central) ([net schedule](https://amcomm.network/net_schedules)).
- **BM access from an AmComm repeater** is a client-side choice: DMRGateway with BM as a
  second network on a prefix (NG6K's 8xxxxxx scheme). It only works with MMDVM/DMRGateway in
  the path.

### 2.4 Talkgroups, timeslots, colour code

AmComm Utah TGs ([amcomm.network/talkgroups](https://amcomm.network/talkgroups), 1140 TGs):

| TG | Name | Use on Utah repeaters (WEST matrix) |
|---|---|---|
| 3149 | Utah State Wide | TS2 static on most. NG6K: "rarely used – use 314900" |
| **314900** | Utah Ragchew-1 (UtahDRN "Utah 00") | **TS2 static** on all UtahDRN repeaters |
| **314901** | Utah Ragchew-2 (UtahDRN "Utah 01") | **TS1 static** on all UtahDRN repeaters |
| 314905 | Utah EmComm ("Utah 05") | dynamic |
| 31490 | UTAH Link | |
| **31494** | **Southern Utah** | none at present |
| 31499 | Utah 900 | TS2 on NG6K 900 MHz |
| 313040 | Utah High Desert ARC (UHDARC) | linked to AllStar 573470 |
| 314908 | Utah Promontory | |
| 31088 | Colorado Digital ("Digital Zombie" net) | TS1 static on several |

- **UtahDRN multi-mode bridge** ([utahdrn.org/bridge.php](https://utahdrn.org/bridge.php)):
  AmComm **314900/314901/314905** ↔ P25 31490/1/5, YSF-narrow 31490/1/5, YSF-wide
  31590/1/5, NXDN 31490/1/5, M17 UT0 B/C/D, D-Star REF029 B/C/D, **ASL 29630/29631/29635**.
  Nets: "Utah DRN Multi-Mode Net" Sun 6 pm MT on 314900; "Northern Utah Digital Radio Net"
  Sun 8 pm on 314901 (net schedule).
- **Colour code 1** on every Utah repeater listed (UtahDRN legacy list, BARC, RadioID).
- **Timeslot convention:** legacy DMR-UTAH put 3149/314900 on TS2 and 314901/91/93/3100/31499
  on TS1 ([UtahDRN talkgroups](https://utahdrn.org/dmr/talkgroups.php)). DMR-UTAH dropped
  3149 as a static on 2022-06-01 in favour of 314900/314901 (search summary of dmr-utah.net
  **[unconfirmed]**).
- **Published codeplug:** none for AmComm. UtahDRN's codeplugs are BrandMeister-era
  (2019–2022) ([codeplugs](https://utahdrn.org/dmr/codeplugs.php)). The AmComm downloads
  page has hotspot/OpenSpot/DR-2X guides only ([downloads](https://amcomm.network/downloads)).
- **TG requests:** *"Yes, we will assign a TG for you or your group… We try to stay within
  the MCC format… 31xxx. All requests must come in the form of a support ticket"*
  ([wiki: request](https://wiki.amcomm.network/en/request)).

## 3. Hytera on AmComm

- **Native:** System X advertises native Hytera IP Multi-Site Connect, repeater as slave,
  50000–50002 ([FreeSTAR](https://freestar.network/systemx-dmr/)). IPSC2 has also always
  accepted Hytera natively. AmComm publishes **no Hytera or Motorola repeater guide** (wiki
  page list via the Wiki.js API: Get Started, Talk Groups, Pi-Star, WPSD, OpenSpot, DR2-X,
  WIRES-X, BlueDV, servers, dial, IMRS, clear-node, D-APRS). So the exact master IP, ports,
  whether an auth key is needed, and which server takes Hytera are **[unconfirmed; ask]**.
- **Precedent:** an RD622 (314907) and an HR652 (314908) from Utah are on AmComm WEST now,
  apparently through a Homebrew front-end (§2.2). Two Motorola IPSC repeaters sit natively on
  AmComm Central. I found **no natively attached Hytera on any AmComm server** in today's
  data.
- **Options for the RD622:**
  1. **Native to AmComm System X WEST** (preferred if AmComm confirms it). These are the same
     CPS settings as note 03 §1.3, but the master IP is AmComm WEST (172.232.161.144 today;
     prefer whatever hostname AmComm gives). No extra box is needed.
  2. **Join UtahDRN's front-end the way 314907/314908 do.** This may put ZDL into the
     statewide bridge plumbing and UtahDRN's management. Their method is unknown.
  3. **HHB → DMRGateway on the Wyse** (Network 1 AmComm on 62031, optional Network 2 BM on
     prefix 8). This is the only way to get both networks from one Hytera, but HHB carries
     the beta caveats from note 03 §2.3 (network→RF audio breakup, TS2-only bug, 8.x/9.x
     target). Bench experiment only.
  4. **IPSC2-AmComm** is a fallback native target, but IPSC2 is the platform FreeSTAR just
     retired.
  5. Replacing the RD622 with MMDVM is not needed.

## 4. Does the IP Multi-Site Connect licence (SW00008) still matter?

**Yes.** System X's Hytera mode, IPSC2's Hytera mode and HHB all talk to the repeater's
IP Multi-Site Connect stack on UDP 50000–50002. If the licence is missing, those CPS fields
stay greyed out (note 02/03), and **no network option exists** short of replacing the
repeater or its controller. The DB26 accessory port carries analog audio and COS/PTT, not
DMR. Bench check #1 is unchanged: CPS > Tools > Feature Controls.

## 5. Cross-mode: DVSwitch, AllStar, YCS

- **Technically:** DVSwitch MMDVM_Bridge is a Homebrew client. It joins AmComm exactly as a
  Pi-Star does: an AmComm server on 62031 with the published password, and its own DMR ID +
  SSID. Same for STFU. **[unconfirmed by test]**, but it is the same protocol the 70 hotspots
  on WEST use.
- **Policy:** allowed. *"YES we allow bridging to ASL, XLX, YSF, URF and more"*
  ([wiki](https://wiki.amcomm.network/en/eget-connected)). UtahDRN already bridges AmComm
  314900/1/5 to ASL 29630/1/5 and YSF, and UHDARC links AmComm 313040 into AllStar 573470.
  A courtesy ticket telling AmComm what the bridge is would still be wise.
- **New option: AmComm's YCS-313.** It takes a **DR-2X directly over IMRS**
  ([PDF](https://amcomm.network/downloads/Connecting_DR2-X_to_YCS-313.pdf)) and maps some
  DG-IDs to DMR TGs: "AmComm DMR Talkgroup 31088 or 'YCS313' with DG-ID 88"; "YCS-313 DG-ID
  55, DMR TG 31551" ([net schedule](https://amcomm.network/net_schedules)). If AmComm mapped
  a ZDL TG ↔ a YCS-313 DG-ID, ZDL's DR-2X (IMRS) and the RD622 would meet **inside AmComm**
  with no DVSwitch YSF leg at all. Whether ZDL's YCS would then be replaced by or linked to
  YCS-313 is a decision for the club, not this note.
- **Loop rules (extends note 03 §4).** One path per network pair:
  - If AmComm maps ZDL-TG ↔ YCS-313 DG-ID, then DVSwitch must not also link the same TG to
    YSF/YCS.
  - Do not put the ZDL bridge on 314900/314901/314905, 313040 or 31494 if they are already
    bridged to ASL/YSF. UtahDRN's bridge (ASL 2963x) and UHDARC's (573470) would form a second
    DMR↔AllStar path. Use a **dedicated ZDL TG** for the cross-mode leg.
  - Do not link ZDL's AllStar node to UHDARC 573470 or UtahDRN 2963x while the RD622 carries
    those TGs.

## 6. Recommendation

**Native Hytera → AmComm System X WEST, ZDL TG static on TS2, Utah TGs on TS1, CC1;
DVSwitch (or AmComm's YCS-313 mapping) is the only cross-mode path.** This is subject to
AmComm confirming that it accepts a native Hytera on WEST. If it says Hytera must come in
through UtahDRN's front-end or a Homebrew translator, use that path instead. HHB stays a
bench experiment.

```
                       Internet (InfoWest public IP, ideally static)
                                      │
                         UDM (NAT #1) → MikroTik hEX (NAT #2)   LAN 10.64.2.0/24
             ┌────────────────────────┼──────────────────────────────┐
             │                        │                              │
  Hytera RD622 (static 10.64.2.x)  Dell Wyse (ASL3 + DVSwitch)    DR-2X 448.150 (IMRS)
  SW00008 IP Multi-Site, SLAVE     MMDVM_Bridge → AmComm :62031    │ (option B: IMRS
  UDP 50000/50001/50002 out        own ID+SSID, ZDL-TG only        │  straight to YCS-313)
             │                        │        │        │          │
             ▼                        ▼        ▼        ▼          ▼
   ┌───────────────────────────────────────┐  YCS     AllStar   AmComm YCS-313
   │ AmComm System X "WEST" (31010/3105)   │  (ZDL)   network   DG-ID ↔ ZDL-TG
   │  TS2: ZDL-TG static ◄── meeting point │  (opt A)           (only if option B;
   │  TS2: (opt) 31494 Southern Utah       │                     then DVSwitch drops YSF)
   │  TS1: 314901 Utah Ragchew-2 static    │
   │       + user dynamics (no time limit) │
   │  (Utah: 314900 TS2 / 3149 on others)  │
   └───────────────────────────────────────┘
        ▲ not bridged to BrandMeister (AmComm policy)
        │ BrandMeister only via DMRGateway prefix 8, which needs MMDVM/HHB in path: not planned
```

Proposed slot plan (an opening offer to UtahDRN/AmComm, not settled):

- **TS1:** 314901 (UtahDRN statewide, matches the other repeaters) plus user dynamics.
- **TS2:** ZDL TG (new, by AmComm ticket) and 31494 Southern Utah. 314900 is an option if
  UtahDRN wants ZDL in its statewide set.
- **CC1.** At most 3 statics.

Bench order (replaces note 03 §6):

1. Read the firmware, CPS version and Feature Controls (SW00008).
2. Get a repeater ID on RadioID with `ipsc_network` AmComm.
3. Open an AmComm helpdesk ticket and ask on UtahDRN's Discord (questions below).
4. Build a clean codeplug with the note 03 §1.3 settings and AmComm's master IP/ports.
5. Bring it up on the bench into a dummy load and watch it appear on
   <http://31010.amcomm.network> (STATUS shows HARDWARE).
6. Set statics in Selfcare.
7. Add DVSwitch on the ZDL TG.
8. Deploy.

## 7. What changes in note 03

| Note 03 said | Now |
|---|---|
| Master = BrandMeister 3103 San Jose | **AmComm System X WEST** (or UtahDRN's front-end). BM drops out unless the club wants it |
| BM sysop rights, Self Care, 15-min dynamics, ≤3 statics | AmComm Selfcare; **no TG time limits**; TG requests by helpdesk ticket |
| BM USA "no peer bridging" risk for DVSwitch; ask BM before go-live | **Gone.** AmComm explicitly allows ASL/YSF bridging. The loop rules stay and grow (§5) |
| ZDL TG = new BM TG; avoid 3149/3100/91/93 | New **AmComm 31xxx ZDL TG** by ticket; 31494 Southern Utah already exists; avoid TGs already bridged by UtahDRN/UHDARC |
| BM NAT traversal for Hytera; TellusAgent fallback | System X NAT behaviour for Hytera **unknown**; TellusAgent is BM-only. Fallbacks: one NAT only, static public IP, or a Homebrew front-end on the Wyse |
| Firmware: stay on 7.06 (BM-tested) | 7.06 is still the default. Whether System X has a tested-firmware list is **unknown**. Do not upgrade |
| SW00008 licence check first | **Unchanged and still blocking** |
| HHB not recommended | Still beta, but it becomes the only way to reach AmComm **and** BM from one Hytera (via DMRGateway). Bench-only |
| DVSwitch YSF leg to ZDL YCS | Still valid. New alternative: DR-2X → AmComm YCS-313 over IMRS with a DG-ID↔TG map |

## 8. Questions for AmComm (helpdesk ticket / 888-944-4334 x103)

1. Do you accept a **native Hytera IP Multi-Site Connect** repeater on System X WEST
   (31010/3105)? Which hostname/IP and ports (50000/50001/50002?), and is an auth key or
   option string used?
2. Does System X handle Hytera behind NAT, and behind double NAT, without inbound forwards?
3. Any tested Hytera firmware list (RD622 on 7.06)? Known issues with talker alias, RDAC or
   alarms?
4. Please assign a **ZDL TG** (31xxx). Can it be mapped to a **YCS-313 DG-ID**, or not, if
   we keep our own YCS?
5. Confirm a DVSwitch MMDVM_Bridge (own ID+SSID) bridging the ZDL TG to AllStar/YSF is fine.
   Any requirements?
6. Is 31494 "Southern Utah" owned by anyone? Can ZDL carry it static?
7. Any fees, membership or repeater registration?
8. Statics for a native Hytera: through Selfcare like MMDVM peers, or set by you?

## 9. Questions for UtahDRN (Discord) and UVHFS

1. How do 314907 (RD622) and 314908 (HR652) attach to AmComm? Native, or through your own
   server/DMRGateway (they show as `MMDVM_FreeDMR`/`DMRGateway-20200421`)? Should ZDL join
   the same way?
2. Do you want ZDL in the statewide set (314900/314901, bridged to ASL 2963x/YSF/P25/D-Star),
   and on which slots? If yes, ZDL's own DVSwitch must not carry those TGs.
3. When and why did UtahDRN leave BrandMeister? Any plan for BM access (prefix 8 via
   DMRGateway as NG6K does)?
4. Is 312399 (St. George 448.050) gone? Is anyone else planning Southern Utah DMR on AmComm?
5. UVHFS: pair and colour-code coordination for Utah Hill 70 cm DMR. Is CC1 expected
   statewide?
6. UHDARC: its Utah Hill 224.900 system links AmComm 313040 to AllStar 573470. Agree that ZDL
   will not carry 313040 or link to 573470, to avoid a loop.
