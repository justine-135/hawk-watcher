# 06: Screen renderer

**What to build:** `screen.py` — `render_screen(blocks_with_history) → str` writes `output/screen.html`. Three lists (Needs Attention, Watching, Stopped), cards with all required fields, red timestamp for late checks, auto-refresh. Demo moments 5 (two version cards) and 6 (red timestamp) are visible on screen.

**Blocked by:** 01 (block schema + dataset)

**Status:** ready-for-agent

- [ ] `render_screen(blocks_with_history)` returns an HTML string and writes it to `output/screen.html`
- [ ] HTML includes `<meta http-equiv="refresh" content="3">` for auto-refresh
- [ ] Screen has three sections: **Needs Attention**, **Watching**, **Stopped**
- [ ] A block with `status: stopped` appears in Stopped
- [ ] A block with a blocked source or unresolved `claimed_done` appears in Needs Attention
- [ ] A block actively watching with no issues appears in Watching
- [ ] Each card shows: block ID and version, goal, state of each item (with current value), last changed quote + author, proof link, last-checked time
- [ ] Last-checked time is rendered in red when overdue (more than the expected check interval since `last_checked`)
- [ ] A block with `status: in_review` renders as a distinct "awaiting approval" card alongside its live version
- [ ] `test_screen.py` calls `render_screen(...)` and asserts the returned HTML string contains the correct section headings, card fields, and red-timestamp markup; no file I/O assertions
- [ ] Screen answers the manager's four morning questions: what needs me, what changed, what is stuck, is Hawk still checking
