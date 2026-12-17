# 03 — Networking the RD622 into BrandMeister for ZDL (Utah Hill)

> **2026-12-17 update:** Utah DMR repeaters have moved to AmComm; the recommended network
> is now AmComm (see `04-amcomm-network.md`). The Hytera IP Multi-Site settings, NAT and
> HHB findings here still apply.

Research note, 2026-12-17. Question: now that ZDL has a Hytera RD622 instead of the MMDVM
repeater assumed in `../../allstar/research/07-zdl-utah-hill-fusion-analog-bridge.md` (§4,
design D), how does the DMR leg get onto a network, and how does it tie into the
Fusion/AllStar side?

Sources are linked inline. **[unconfirmed]** marks a claim I could not pin to a source, or
that rests on one forum post. The BrandMeister wiki sits behind an Anubis bot wall; wiki
quotes below come from the Wayback snapshot of
[Hytera/Repeaters, last edited 2026-04-28](http://web.archive.org/web/20260428211549/https://wiki.brandmeister.network/index.php/Hytera/Repeaters)
(live URL: <https://wiki.brandmeister.network/index.php/Hytera/Repeaters>).

## TL;DR

- BrandMeister **still accepts Hytera repeaters natively** over Hytera's IP Multi-Site
  Connect protocol, with the repeater as a *slave* and the BM master acting as *master*. The
  RD-622 is on BM's tested-model list, and **firmware 7.06 is on the tested list**. Our
  label reads `A7.06.04.000`, which is probably 7.06 (verify in CPS). No proxy or gateway
  is needed. I found no announcement that BM is dropping Hytera.
- **Blocker to check first:** on the RD622, IP Multi-Site Connect is reportedly a **paid
  licence (Hytera SW00008, "Repeater IP Connect")**. Without it the IP Connect fields are
  greyed out in CPS. Check *CPS > Tools > Feature Controls* on the bench before anything
  else.
- The repeater makes the outbound connection and BM does NAT traversal for Hytera, so **no
  public IP and no port forwards** are needed. What it does need is a stable address: a
  static LAN IP on the repeater and, ideally, a static public IP. Hytera repeaters are known
  to lose BM when the DHCP lease or the public IP changes.
- The cross-mode tie-in stays as note 07 planned it: **BrandMeister is the meeting point**.
  The RD622 sits on a ZDL talkgroup, and the mini-PC's DVSwitch joins the same talkgroup
  from the AllStar/YSF side. Do not bridge the repeater locally.
- The Hytera-to-Homebrew converter (HHB, OK-DMR/smarek) exists but is beta. It has open
  audio-breakup issues, targets firmware 8.x/9.x, and has not been pushed since April 2025.
  It is not the primary path; keep it as a later experiment.

## 1. BrandMeister native Hytera support

### 1.1 Status in 2025–2026

- The BM wiki (rev. 2026-04-28) lists the tested repeaters as RD-622, RD-625, RD-962,
  RD-965, RD-982(S), RD-985(S), HR1062 and HR1065. The tested firmwares are 6.00, 6.05,
  7.00, 7.06, 8.00 and 8.05. The wiki adds: *"Until further notice, we highly recommend
  sysops to keep Hytera repeaters on firwmare v8 when connecting to BrandMeister. Updating to
  a non tested version may break connectitvity"*
  ([wiki snapshot](http://web.archive.org/web/20260428211549/https://wiki.brandmeister.network/index.php/Hytera/Repeaters)).
- Both the BM USA connection guide and the international help site document Hytera as a
  first-class repeater type alongside Motorola and MMDVM
  ([BM USA: Connecting Repeaters](https://help.brandmeister.us/repeaters/connecting-repeaters),
  [BM USA: Hytera](https://help.brandmeister.us/repeaters/connecting-repeaters/hytera),
  [BM help: Hytera](https://help.brandmeister.network/repeaters/connecting-repeaters/hytera/)).
- I found no BM notice deprecating Hytera, and no requirement to use a proxy for new Hytera
  repeaters. TellusAgent (§1.4) is an optional proxy for difficult NAT. **[unconfirmed
  negative: absence of evidence; ask the BM USA team when requesting sysop rights.]**
- For RD622 firmware, 7.06 is tested. v8 is "recommended" but needs a firmware and CPS
  upgrade from a Hytera dealer. v9 is untested on BM: the wiki only has a v9 note about
  dropped calls, and one RD-982 builder warns not to go past 8.05 if you want RDAC
  ([repeater-builder RD-982i build](https://www.repeater-builder.com/other-mfrs/pdfs/hytera-rd-982i-dmr-build.pdf)).
  **Do not upgrade to v9.**
- The RD622 is end-of-life; Atlantic Radio names the HR652 as its replacement
  ([Atlantic Radio RD622i](https://www.atlanticradiocorp.com/products/hytera-rd622i)). Expect
  no new firmware.

### 1.2 Licence: IP Multi-Site Connect (SW00008)

- Atlantic Radio's RD622i listing gives multi-site IP as "License Required" SW00008
  ([Atlantic Radio RD622i](https://www.atlanticradiocorp.com/products/hytera-rd622i)).
  Radioparts says the IP Connect upgrade is required on the RD982, RD962 and RD622
  ([Radioparts: Hytera IP Connect Upgrade](https://www.radioparts.com/hytera-ip-connect-upgrade)).
- Without the key the CPS fields are greyed out. The key is generated per serial number, so
  you send the codeplug and serial to a dealer, then install it under *CPS > Tools > Feature
  Controls* ([RadioReference thread, Jan 2025](https://forums.radioreference.com/threads/active-ip-multi-sit-conect.483872/)).
  One user quotes $250 for the RD-982 key **[unconfirmed, single post, different model]**.
  The RD-982i builder says the "IP Multi Site Entitlement key MUST be installed" for BM
  ([repeater-builder](https://www.repeater-builder.com/other-mfrs/pdfs/hytera-rd-982i-dmr-build.pdf)).
- Used repeaters often already carry the key. **Bench check #1: read Feature Controls on
  serial 16713A0071.** If the key is missing, get a quote from a dealer; the RD-982i writeup
  names NX7R in Henderson, NV.

### 1.3 CPS settings (RD62x)

From the BM USA guide, the BM help site and the BM wiki (the three agree):

| CPS location | Setting | Value |
|---|---|---|
| Common > Setting > Radio Alias | callsign first | `W7ZDL` or `W7ZDL Utah Hill`. **Must match RadioID.net**, or BM refuses the connection |
| Conventional > Digital Common > Basic | Radio ID | ZDL's 6-digit repeater ID from RadioID.net, set **On Air** there |
| Conventional > General Setting > Network | IP | static LAN IP preferred (see §3); DNS if using a domain master |
| … > IP Connect / IP Multi-Site Connect | Repeater Type | **Slave** |
|  | Jitter Buffer Length | **8** |
|  | Master UDP Port | **50000** |
|  | IP Connect Net. UDP Port | **50000** |
|  | Voice & Data Service / IP Multi-Site Service | on, UDP **50001** |
|  | RDAC Service | on, UDP **50002** |
|  | Master Domain Name | off with the master IP entered, unless site DNS is reliable |
| Conventional > Channel > Digital Channel | Digital IP Multi-Site Connect | **Slot 1 & Slot 2** |
| Conventional > Zone | members | channel must be in a zone |
| Conventional > General Setting > Setting | Power On channel | the digital channel (matters in mixed mode) |
| Conventional > General Setting > Accessories | Path Priority / Repeat Request Priority | **Repeat Request / IP Connect Repeating** (the BM wiki also lists this as the fix for dropped calls on v9) |
| Conventional > General Setting > Access Manager | Multisite Access Management | **Disabled** (otherwise "connected but no audio": BM wiki; also the HHB FAQ) |
| Network Authentication Key | | **blank**, see gotcha below |
| CWID | | callsign, 10 min |

Sources: [BM USA Hytera](https://help.brandmeister.us/repeaters/connecting-repeaters/hytera),
[BM help Hytera](https://help.brandmeister.network/repeaters/connecting-repeaters/hytera/),
[BM wiki snapshot](http://web.archive.org/web/20260428211549/https://wiki.brandmeister.network/index.php/Hytera/Repeaters).
Field names differ by CPS version; the guides were written against RD98x screens.

- **Authentication.** BM USA says Hytera authentication keys are "not functional at this time"
  ([BM USA](https://help.brandmeister.us/repeaters/connecting-repeaters)); only Motorola
  (hex key) and MMDVM (device password) get one. The repeater is identified by Radio ID plus
  alias. Gotcha: a cleared key field can keep sending encrypted requests. The fix is to write a
  dummy key, then clear it and write again
  ([BM wiki](http://web.archive.org/web/20260428211549/https://wiki.brandmeister.network/index.php/Hytera/Repeaters),
  [W7CIA notes](https://www.commswg.site/w7cia.php)).
- **Master choice.** The BM API lists three US masters
  ([api.brandmeister.network/v2/master](https://api.brandmeister.network/v2/master/)). BM USA
  gives 3102 Dallas `74.91.114.19`, **3103 San Jose `74.91.118.251`** and 3104 Chicago
  `162.248.88.117`, with domains `310x.repeater.net`
  ([BM USA Hytera](https://help.brandmeister.us/repeaters/connecting-repeaters/hytera)).
  3103 is the nearest to St. George. Check which master Utah repeaters use (open question).
- **Sysop rights.** Once the repeater shows on brandmeister.network, the RadioID trustee is
  auto-assigned sysop. Older guidance says to open a ticket at support.brandmeister.network
  with the repeater ID, master, and the trustee's ID and call. Rights are verified against
  the FCC database ([BM USA](https://help.brandmeister.us/repeaters/connecting-repeaters),
  [BM USA Hytera step 21](https://help.brandmeister.us/repeaters/connecting-repeaters/hytera)).
- **Alarms.** Uncheck the forward-power and VSWR alarms. A8 firmware raises false VSWR
  alarms, and alarms go to BM
  ([BM wiki](http://web.archive.org/web/20260428211549/https://wiki.brandmeister.network/index.php/Hytera/Repeaters),
  [repeater-builder](https://www.repeater-builder.com/other-mfrs/pdfs/hytera-rd-982i-dmr-build.pdf)).
- **Codeplug conversion.** An RD625 upgraded from 7.0.x to 7.6.x kept reporting its old
  frequency to BM. The fix was to start from a fresh codeplug
  ([BM wiki](http://web.archive.org/web/20260428211549/https://wiki.brandmeister.network/index.php/Hytera/Repeaters)).
  If ours came from another owner, consider building a clean codeplug.
- **SNMP.** SNMP is only for the HR106x series, which lacks RDAC. The RD622 uses RDAC on
  50002.

### 1.4 TellusAgent (BM's own Hytera proxy)

*"To avoid problems with strong NAT or multiple repeaters behind single IP we created special
tool TellusAgent… can run on very cheap hardware such as Raspberry Pi and act as a proxy
server for repeater. TellusAgent supports single port IPv4/IPv6 connection on the uplink
side"*. Run one instance per repeater. The arguments are `--connect-port`, `--control-port`,
`--media-port`, `--server-address`, `--server-port` and `--service-mode`
([BM wiki](http://web.archive.org/web/20260428211549/https://wiki.brandmeister.network/index.php/Hytera/Repeaters)).
The source is at <https://git.brandmeister.network/public/TellusAgent> (C, 41 commits,
Dockerfile present). With it, the repeater points at the Wyse on the LAN, and the Wyse
holds the single upstream UDP flow to BM. It is the BM-sanctioned answer if ZDL's double NAT
(§3) misbehaves. **[unconfirmed: the uplink server port number, and whether current US
masters expect it; ask BM.]**

### 1.5 Timeslots, static and dynamic TGs, the sysop dashboard

- In BM's sysop dashboard ("Self Care"), statics are set per timeslot. BM recommends three or
  fewer, with TS2 often holding one or two
  ([BM static TGs](https://help.brandmeister.network/repeaters/sysop-dashboard/static-talkgroups/),
  [BM USA](https://help.brandmeister.us/repeaters/sysop-dashboard/static-talkgroups)).
- On US masters, dynamic TGs time out after 15 min and the hold-off is 5 min. Auto-static
  applies to hotspots only. Users should key dynamics on TS1
  ([BM USA Dynamic vs Static](https://help.brandmeister.us/talk-groups/dynamic-vs-static)).
- **Clusters** link repeaters on the same master on TG 2, are reachable only by RF, and do
  not cross masters
  ([BM USA Clusters](https://help.brandmeister.us/repeaters/sysop-dashboard/clusters)).
  They are an option if ZDL adds a second DMR site later.
- **Both timeslots** go over IP once the channel is set to "Slot 1 & Slot 2". Hytera has no
  one-slot limitation on BM; the limitation in HHB-land is a bug (§2.3).
- **Talker alias:** BM lists "Hytera Repeaters (firmware 7.06 and later)" as supporting TA
  ([BM wiki Talker Alias, snapshot 2026-03-01](http://web.archive.org/web/20260301232609/https://wiki.brandmeister.network/index.php/Talker_Alias)).
  7.06 just qualifies.
- **Voice prompts / parrot:** BM's Parrot (TG 9990) and info services work per call on any
  connected repeater. Nothing Hytera-specific was found **[unconfirmed]**.

## 2. Alternatives

### 2.1 TGIF

TGIF's help pages cover only hotspot, MMDVM and DMRGateway connections with a per-user
network password; Hytera and Motorola are not mentioned
([TGIF help](https://tgif.network/help.php)). Treat TGIF as **Homebrew-only**, so a Hytera
would need HHB **[unconfirmed]**. TGIF does matter on the DVSwitch side: one ASL user moved
DVSwitch to TGIF after warnings that BM disables DVSwitch accounts on some TGs (§4).

### 2.2 DMR+ / IPSC2 / FreeSTAR

The IPSC2 servers spoke Hytera natively. FreeSTAR's UK IPSC2 closed on 12/10/2026 (likely
12 Oct) in favour of FreeSTAR **SystemX**, which advertises *native Hytera* connectivity
with self-care on ports 50000–50002
([FreeSTAR notice](https://freestar.network/?p=5100)). The settings are the same as for BM.
This is a UK-centric network with little US traffic, so it is not useful as ZDL's primary.
BM USA also will not bridge to DMR+/FreeDMR
([BM USA bridging rules](https://help.brandmeister.us/bridges/bridging-to-brandmeister)).

### 2.3 Hytera Homebrew Bridge (HHB) → HBlink3 / FreeDMR / DMRGateway / BM

- HHB is a protocol translator from Hytera IP Multi-Site to MMDVM/Homebrew; the repeater
  connects to it as a slave on 50000/50001/50002. The README says *"tested RD625 and
  RD985"*, and the repo description says *"[BETA] … Hytera repeaters 8.x and 9.x"*
  ([GitHub OK-DMR/Hytera_Homebrew_Bridge](https://github.com/OK-DMR/Hytera_Homebrew_Bridge),
  [PyPI](https://pypi.org/project/hytera-homebrew-bridge/)). It is AGPLv3 and runs on Python
  3.7+. The last tagged release is 2021.2 (2021-07); the last push was 2025-04-09. It has
  14 open issues (GitHub API, checked 2026-12-17).
- Upstream `protocol` choices are `homebrew` (2015 spec, *"for Brandmeister"*), `mmdvm`
  (HBlink3) and `dmrgateway`. The `timeslots` setting takes 1, 2 or 3, and a `password`
  field carries the BM device password
  ([settings.ini.default](https://raw.githubusercontent.com/OK-DMR/Hytera_Homebrew_Bridge/master/settings.ini.default)).
  Through HHB, the RD622 would show up on BM as an **MMDVM/Homebrew repeater with a device
  password**. That would give the authentication the native Hytera path lacks.
- Open issues that matter here:
  - [#19](https://github.com/OK-DMR/Hytera_Homebrew_Bridge/issues/19) (RD625 v8.5): MMDVM→Hytera audio "broken".
  - [#22](https://github.com/OK-DMR/Hytera_Homebrew_Bridge/issues/22) (RD980 v8.05, 2025): repeater hears only the first 1–3 s.
  - [#16](https://github.com/OK-DMR/Hytera_Homebrew_Bridge/issues/16): all traffic lands on TS2.
  - [#17](https://github.com/OK-DMR/Hytera_Homebrew_Bridge/issues/17): no connection through double NAT.
  - [#11](https://github.com/OK-DMR/Hytera_Homebrew_Bridge/issues/11): RD625 9.02 via DMRGateway never reached BM.
  - [#21](https://github.com/OK-DMR/Hytera_Homebrew_Bridge/issues/21): fw 6.00.5 logs in but passes nothing.
  - [#14](https://github.com/OK-DMR/Hytera_Homebrew_Bridge/issues/14): `dmrgateway` mode broken, `mmdvm` mode works.
  - [#25](https://github.com/OK-DMR/Hytera_Homebrew_Bridge/issues/25) (2025-07): asks which commit works at all.
- **Does HHB let the repeater be a BM peer and also feed local DVSwitch?** In principle,
  yes. Chain HHB → DMRGateway (Network 1 = BM, Network 2 = a local HBlink3 or MMDVM_Bridge)
  and DMRGateway's rewrite rules split TGs. **But:** (a) 7.06 is outside HHB's stated 8.x/9.x
  target; (b) the voice-direction bugs above hit exactly the path ZDL needs (network → RF);
  (c) feeding DVSwitch locally *and* through BM is a second path, which is the loop note 07
  warns about; (d) BM USA's "no peer bridging" rule bars MMDVM-protocol software that
  bridges to other servers
  ([BM USA bridging rules](https://help.brandmeister.us/bridges/bridging-to-brandmeister)).
  The only thing HHB buys is authentication and a local tap, and ZDL needs neither.
  **Not recommended** except as a bench experiment.
- **Local HBlink3/FreeDMR as ZDL's own master** (repeater → HHB → HBlink3, with an
  OpenBridge to BM) is the "own your network" option. BM USA grants OpenBridge case by case,
  at most 5 BM-hosted TGs, with no re-bridging
  ([BM USA bridging rules](https://help.brandmeister.us/bridges/bridging-to-brandmeister)).
  It is overkill for one repeater.

## 3. Network requirements at Utah Hill

Site plan (`../../allstar/research/08-site-routers.md` §5): InfoWest routed public IP →
site **UniFi Dream Machine** (NAT) → **MikroTik hEX** link router (`ether1` WAN on a UDM LAN
port, *masquerade outbound*) → LAN `10.64.2.0/24` (Utah Hill). Anything on that LAN sits
behind **two NATs**.

- **Public IP / port forwards:** not required. The repeater originates UDP to the master's
  port 50000, and *"BrandMeister has NAT traversal mechanism for Hytera repeaters. If you have
  experience with network DMR+ you need to switch off all existing rules of port
  forwarding."*
  ([BM wiki](http://web.archive.org/web/20260428211549/https://wiki.brandmeister.network/index.php/Hytera/Repeaters)).
  Hytera's own IP Connect design requires a static IP or domain only for the *master*, which
  is BM here
  ([BM help](https://help.brandmeister.network/repeaters/connecting-repeaters/hytera/);
  Hytera IP Connect docs filed with the FCC, per search summary **[unconfirmed]**).
- **Ports:** UDP 50000 (P2P/control), 50001 (voice and data), 50002 (RDAC), all outbound
  to the master. Do not forward them inbound. Allow them outbound on the MikroTik firewall,
  which per 08 §5 drops inbound only; replies to established flows are fine.
- **Static addressing:** use a **static IP on the repeater's LAN side**. Every real-world
  writeup says Hytera repeaters stay connected more reliably that way, and some need a reboot
  when the DHCP lease or the public IP changes:
  - W7CIA built an Arduino that reboots the repeater on a public-IP change ([W7CIA](https://www.commswg.site/w7cia.php)).
  - The RD-982i builder says *"The Hytera seems to work much more reliable with a static IP
    assigned. Otherwise, when the DHCP lease expires, you will need to reboot the repeater."*
    ([repeater-builder](https://www.repeater-builder.com/other-mfrs/pdfs/hytera-rd-982i-dmr-build.pdf)).

  So: a fixed LAN address (e.g. `10.64.2.x`), and ideally a static public IP from InfoWest.
  08's open question on static vs DHCP WAN now matters for the repeater too.
- **Double NAT:** BM's NAT traversal *probably* copes, since the flows are outbound and
  kept alive. If the dashboard shows flapping, the fallbacks are:
  1. Raise UDP timeouts on both NAT boxes.
  2. Exempt the repeater from MikroTik masquerade by routing `10.64.2.0/24` on the UDM, so
     there is only one NAT.
  3. Run **TellusAgent** on the Wyse.

  **[unconfirmed: no source tests Hytera through two consumer NATs on BM; the HHB double-NAT
  failure, #17, was HHB and not BM.]**
- **Latency/jitter:** the jitter buffer is 8, per BM. I found no published BM latency or
  jitter limit for Hytera **[unconfirmed]**. A terrestrial InfoWest path to San Jose (3103)
  should be tens of ms, well inside what DMR over IP tolerates. The DragonWave microwave to
  Webb adds negligible delay, but only matters if Utah Hill's Internet exits at Webb. Watch
  the repeater's **loss rate** on the BM dashboard; BM's own troubleshooting starts from RSSI
  and loss rate.
- **DNS:** use the master IP rather than a domain unless site DNS is reliable. Consider
  `3103.repeater.net` only if BM renumbers masters.
- **Power and outage:** an Internet outage leaves the repeater working locally on RF.
  Hytera's IP Connect repeats locally when the master is down **[unconfirmed for the RD622]**.

## 4. Cross-mode: tying DMR to the Fusion/AllStar side

Note 07's design D already puts the meeting point on BrandMeister: the DMR repeater on a BM
talkgroup, with DVSwitch MMDVM_Bridge on the Wyse joining the same TG, and YCS staying
YSF-only. Swapping MMDVM for the Hytera changes **only the DMR repeater box**: no MMDVM
modem, and no MMDVMHost on the Wyse. That removes one USB device from the Wyse 3040, a
problem 07 had flagged.

- **Which TG.** Use a **ZDL-owned TG** (a 5–7 digit TG ZDL requests, or the repeater ID
  used as a TG) for the cross-mode traffic, and set it **static on TS2** of the RD622. Do
  not put cross-mode audio on Utah statewide 3149 or on 3100/91/93. BM USA reserves 3100 as
  DMR-only, and ASL users report BM disabling DVSwitch accounts on 3100, 91 and 93
  ([BM USA bridging rules](https://help.brandmeister.us/bridges/bridging-to-brandmeister),
  [ASL community thread, Aug 2025](https://community.allstarlink.org/t/asl3-dvswtich-dropping-dmr-tg-dynamic-link-audio-after-initial-transmission/23674)).
  3149 is the Utah TG by the 31+FIPS convention **[unconfirmed for BM USA's list]**.
- **Policy risk.** BM USA forbids *"Peer Bridging … the use of either the MMDVM or DM
  protocols by using a hotspot or other software … to bridge reflectors or servers"*
  ([BM USA](https://help.brandmeister.us/bridges/bridging-to-brandmeister)). A DVSwitch node
  carrying AllStar and YSF audio onto a BM TG is common practice. Third parties treat
  cross-mode to AllStar or YSF as allowed
  ([N6JET explainer](https://www.n6jet.com/multimode-linking.html)), but I found no BM USA
  statement that blesses it. **Ask the BM USA master team before going live**, and register
  the DVSwitch client under its own ID (ZDL club ID + SSID), not the repeater's.
- **MMDVM_Bridge vs STFU.** One ASL3 sysop's BM TG audio stopped after the first over on
  MMDVM_Bridge. Moving DVSwitch's BM leg to **STFU** (the Open DMR Terminal client) fixed it,
  and he was told not to run both against BM at once
  ([ASL community, 2025-08-27](https://community.allstarlink.org/t/asl3-dvswtich-dropping-dmr-tg-dynamic-link-audio-after-initial-transmission/23674)).
  Plan on STFU for the BM leg if MMDVM_Bridge misbehaves.
- **The audio-loop warning from 07 still applies, and grows by one path.** There must be
  exactly one path between each pair of networks:
  1. DVSwitch on the Wyse links {AllStar, YCS group, BM ZDL-TG}.
  2. The **YCS sysop must not also link the ZDL group to the BM TG**, and **BM must not
     also carry a YSF or WIRES-X bridge for that TG**. Either one closes a loop: Hytera →
     BM → DVSwitch → YCS → BM → Hytera.
  3. **Do not bridge the RD622 locally** (accessory-port analog into AllStar, or HHB into
     DVSwitch) while it is also on the BM TG. That is a second DMR↔AllStar path.
  4. On RF, the RD622 (DMR, UHF) and the 448.150 DR-2X (C4FM) share no audio path. Keep
     it that way, and keep the duplexer and channel plan apart (see 01/02).
- **Local analog fallback.** If the Internet is down, the DMR leg is just a local repeater.
  The RD622's 26-pin accessory port can carry analog audio and COS/PTT to an AllStar URI.
  The pinout was done for an RD-982 by Chris Hood
  ([chrishoodblog](https://www.chrishoodblog.com/add-allstar-to-hytera-982-repeater/), cited in
  [repeater-builder](https://www.repeater-builder.com/other-mfrs/pdfs/hytera-rd-982i-dmr-build.pdf)).
  But the repeater cannot run in a "base station" mode for a controller, and this is a
  double vocode. Keep it as a documented emergency option, **mutually exclusive** with the BM
  link (point 3).

## 5. Real-world Hytera-on-BM examples and gotchas

| Who / what | Gotchas reported |
|---|---|
| **W7CIA**, RD-982, Cascade ID, on BM since 2017, fw 7.06.02.006, CPS V8.0.09.007.NA2 ([page](https://www.commswg.site/w7cia.php)) | Public-IP change on DSL drops BM until reboot, fixed with an Arduino reset box. Empty auth key needs the write/clear/write trick. Disable automatic GPS beaconing. TS2 holds the local TG static only; TS1 is for dynamics. CPS TOT set to 600 s. Request admin from BM to set statics. |
| **RD-982i build** ([repeater-builder PDF](https://www.repeater-builder.com/other-mfrs/pdfs/hytera-rd-982i-dmr-build.pdf)) | IP Multi-Site entitlement key mandatory. Don't pass v8.05 if you want RDAC; "New XNMS software is not supported by BrandMeister". Uncheck alarms. Static IP strongly preferred; used an LTE hotspot plus router for a fixed LAN IP. Wide-band analog in mixed mode needs another dealer-installed key. |
| **BM wiki known issues** ([snapshot](http://web.archive.org/web/20260428211549/https://wiki.brandmeister.network/index.php/Hytera/Repeaters)) | No audio → disable Multisite Access Management. False VSWR alarms on A8. Stale frequency after a 7.0→7.6 codeplug conversion. v9 dropped calls → IP Connect Repeating priority. |
| **HHB users** (§2.3) | Network→RF audio breakup, everything on TS2, double-NAT failure. |

I found no published RD622 (as opposed to RD625/RD98x) BM writeup; the RD62x and RD98x
share the IP Connect CPS screens **[unconfirmed for RD622 CPS menus; verify on the bench]**.

## 6. Recommended architecture for ZDL

**Native Hytera → BrandMeister 3103, with a ZDL TG static on TS2 as the meeting point.**
DVSwitch on the Wyse joins that TG for AllStar and YCS. There is no local DMR bridge and no
HHB.

```
                         Internet (InfoWest routed public IP, ideally static)
                                        │
                              UniFi Dream Machine (NAT #1)
                                        │
                              MikroTik hEX (masquerade = NAT #2; WG/OSPF to Webb)
                                        │  LAN 10.64.2.0/24 (Utah Hill)
          ┌─────────────────────────────┼───────────────────────────────┐
          │                             │                               │
 Hytera RD622 (static 10.64.2.x)   Dell Wyse mini-PC                 (optional)
 IP Multi-Site SLAVE               [ASL3 node | DVSwitch:            TellusAgent on
  UDP 50000/50001/50002 outbound    Analog_Bridge + MMDVM_Bridge     the Wyse if double
  │                                 or STFU (BM) + YSF client        NAT flaps; repeater
  │                                 (YCS) + ThumbDV]                 then points at it
  │                                   │         │          │
  ▼                                   ▼         ▼          ▼
 BrandMeister master 3103  ◄───── BM ZDL-TG   YCS ZDL   AllStarLink
 (San Jose, 74.91.118.251)         (own ID)    group     network
  TS2: ZDL-TG static  ◄── meeting point for DMR users, hotspots, DVSwitch
  TS1: dynamic (15 min), optional 3149 Utah static
                                                ▲
 448.150 DR-2X ── LAN-01A/IMRS ─────────────────┘  (unchanged from note 07 design D)
 449.350 DR-2X ── URI201 ── ASL3 node on the Wyse
```

Rules of the diagram:

- **One path per network pair.** DVSwitch is the only DMR↔{YSF, AllStar} path. YCS is not
  cross-linked to BM, BM has no YSF bridge on the ZDL TG, and the RD622 is not bridged
  locally.
- Timeslots:
  - **TS2** carries the ZDL TG static and nothing else static.
  - **TS1** is for user dynamics, with at most one regional static (Utah 3149 or a southern
    Utah TG) if the club wants one.
  - Keep total statics ≤ 3 (BM guidance).
- Bench order:
  1. Read the firmware, CPS version and Feature Controls (SW00008).
  2. Get the repeater ID from RadioID (On Air).
  3. Build a clean codeplug per §1.3.
  4. Bring it up on BM from a test LAN, as a dummy-load bench test with RF off-air or into
     a load.
  5. Get sysop rights, then set the statics.
  6. Add DVSwitch on the ZDL TG.
  7. Deploy to Utah Hill and watch the loss rate.

## 7. Open questions for ZDL

1. **SW00008 present?** Does this RD622 already have the IP Connect licence (CPS > Tools >
   Feature Controls)? If not, budget for the key through a Hytera dealer.
2. **Firmware.** Is the label's `A7.06.04.000` the running firmware? Stay on 7.06 (BM-tested,
   TA-capable) or pay a dealer for 8.05? Never v9.
3. **Repeater ID and trustee.** Which callsign and RadioID account (W7ZDL club?) owns the
   repeater ID? The trustee gets BM sysop rights automatically.
4. **TG plan.** Which ZDL talkgroup (request a new BM TG, or use the repeater ID)? Which
   statics on TS1? Is Utah 3149 wanted, and is the 3149 number right on BM USA?
5. **BM USA policy.** Will the BM USA master team accept a DVSwitch AllStar/YSF bridge on the
   ZDL TG under the no-peer-bridging rule? Is an OpenBridge needed instead? Ask before go-live.
6. **Master.** 3103 San Jose (nearest) versus whatever other Utah repeaters use. Does BM
   still recommend IP entry over the `310x.repeater.net` domains?
7. **Site addressing.** Static public IP from InfoWest at Utah Hill (also 08's open
   question)? Will the repeater sit behind both UDM and MikroTik NAT, or can one NAT be
   removed for it?
8. **TellusAgent.** Needed at all? If so, which uplink port does BM USA expect?
9. **DVSwitch leg.** MMDVM_Bridge or STFU toward BM? Which DMR ID or SSID does the bridge
   use?
10. **YCS sysop.** Confirm in writing that the ZDL YCS group will not be cross-linked to any
    BM TG, the loop guard.
11. **RF coexistence.** Which UHF pair and colour code will the RD622 use? Duplexer and
    isolation from 448.150/443.150 at the same site? (Belongs in 01/02.)
12. **Mixed mode.** Is analog FM on the RD622 wanted at all? The note 07 design already has
    449.350 for FM, so digital-only is simpler. Wide-band analog may need another key.
