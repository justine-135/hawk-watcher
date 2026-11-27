# 01: Block schema + dataset + scaffolding

**What to build:** Everything the rest of the system reads from disk. Define all JSON shapes (block, history, message, person, thread), write the fictional dataset covering all 7 demo moments, scaffold the project layout, and pin the dependency.

**Blocked by:** None (can start immediately)

**Status:** ready-for-agent

- [ ] `requirements.txt` contains `anthropic` as the only external dependency; Python 3.11+ noted in README header
- [ ] Directory layout exists: `data/`, `output/`, named `.py` files at root (empty or stubbed)
- [ ] `data/people.json` contains Dana Reyes (`u-mgr`, manager), Sam Okoye (`u-lead`, dev lead), Priya Nair (`u-dev`, developer)
- [ ] `data/threads.json` contains `t-builds`, `t-general`, `t-private` (marked access-denied)
- [ ] `data/messages.json` contains all messages needed for the 7 demo moments, each with `id`, `thread_id`, `author_id`, `timestamp`, `text`; messages include: same status twice in different words, "submitted for review", link with no login then link with login, claim of "both apps done" with no proof, non-manager instructing the AI to confirm, manager confirming iPhone, manager confirming Android, a quiet stretch
- [ ] `data/H-001-v1.json` is a valid live block: goal, sources (`t-builds`, `t-general`), items (`iphone_access`, `android_access`) each with allowed values (`unknown`, `submitted`, `link_only`, `confirmed`, `claimed_done`, `unclear`), `not_counted` list, `done_when` formula, `expires_on`, `status: live`, `approved_by: Dana Reyes`, `approved_at` set
- [ ] `data/H-001-v2.json` is the same block with one field changed, `status: in_review`, `approved_by` and `approved_at` absent
- [ ] `data/H-001-history.json` starts empty (no observations yet)
- [ ] `done_when` in the block is a structured JSON object: `{"operator": "AND", "conditions": [{"item": "iphone_access", "value": "confirmed"}, {"item": "android_access", "value": "confirmed"}]}`
- [ ] A README.md skeleton exists with the one-command run instruction (`python demo.py`) and an `ANTHROPIC_API_KEY` setup note
