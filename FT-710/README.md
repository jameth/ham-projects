# FT-710

The FT-710 control app (`ft710ctl`) grew into **shackd**, a full station
server (rig control + KiwiSDR waterfall/audio web UI), and was extracted
to its own repo on 2026-07-02 with full history via git-filter-repo:

    https://github.com/jameth/shackd

The pre-extraction `ft710ctl/` copy was removed from this repo after
shackd's M1 merge. What remains here: the Yaesu manuals (CAT + operation
PDFs, still referenced by shackd's HANDOFF.md) and the original research
and design notes under `research/`.
