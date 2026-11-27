# 07: Demo script

**What to build:** `demo.py` — keystroke-driven walkthrough of all 7 demo moments. Each keypress advances one moment, prints a one-line summary of what just happened, and refreshes `output/screen.html`. Run with `python demo.py`.

**Blocked by:** 05 (runner + history), 06 (screen renderer)

**Status:** ready-for-agent

- [ ] `python demo.py` runs without arguments and without network calls
- [ ] Each of the 7 moments is a named step; pressing Enter advances to the next
- [ ] Moment 1 — vague request rejected: lint rejects an incomplete block; terminal prints the error list
- [ ] Moment 2 — blocked source: reader raises `SourceBlocked` for `t-private`; screen shows the source as BLOCKED
- [ ] Moment 3 — duplicate skipped: same status in different words processed twice; terminal confirms second produced no alert; screen unchanged
- [ ] Moment 4 — done with no proof: "both apps done" claim processed; screen shows `claimed_done`, not `confirmed`; watcher still running
- [ ] Moment 5 — edited block waiting for approval: H-001-v2 loaded; screen shows both cards (live v1 and in_review v2)
- [ ] Moment 6 — missed check: `last_checked` backdated in history; screen shows last-checked time in red
- [ ] Moment 7 — real completion: manager's iPhone and Android confirmations processed; both items flip to `confirmed`; block status flips to `stopped`; screen moves card to Stopped
- [ ] Terminal summary line per moment uses plain English (e.g. "Moment 3: duplicate skipped — no alert fired")
- [ ] `output/screen.html` is written after each moment so the browser auto-refresh picks it up
