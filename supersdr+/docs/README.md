# SuperSDR Codebase Deep Dive

Documentation of [mcogoni/supersdr](https://github.com/mcogoni/supersdr) (cloned at
`supersdr/`, upstream HEAD `abebfd0`, v3.14, last code commit 2022-12-31), produced as
groundwork for a potential fork, modernization, or reuse of parts of the design.

| Doc | Contents |
|-----|----------|
| [01-overview.md](01-overview.md) | What it is, repo layout, dependencies, provenance of vendored code, licensing situation, project health |
| [02-architecture.md](02-architecture.md) | Class inventory, threading model, waterfall/audio data flow, rendering pipeline |
| [03-kiwi-protocol.md](03-kiwi-protocol.md) | The KiwiSDR websocket protocol as implemented (handshake, SND/W-F binary formats, SET commands, keepalives) |
| [04-controls-and-main-loop.md](04-controls-and-main-loop.md) | Startup sequence, CLI options, main event loop, complete keyboard/mouse map, CAT sync logic |
| [05-fork-roadmap.md](05-fork-roadmap.md) | Bugs found during review, dead code inventory, modernization options, licensing constraints |

All `file:line` references are into the `supersdr/` clone at commit `abebfd0`.
