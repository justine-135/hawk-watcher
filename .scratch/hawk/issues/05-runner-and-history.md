# 05: Runner + history

**What to build:** `runner.py` — `process_message(block, history, message) → {observations, alerts, new_history}` with all five code checks, plus `test_runner.py`. Demo moments 2 (blocked source), 3 (duplicate skipped), 4 (claimed-not-done), and 7 (real completion) all work.

**Blocked by:** 02 (lint), 03 (reader), 04 (AI step mock)

**Status:** ready-for-agent

- [ ] Author check: message whose `author_id` is not in `block.people_who_count` produces no observation and no alert
- [ ] Value check: value from AI step not in item's allowed list is stored as `unclear`; an alert fires for the value change
- [ ] Quote check: quote from AI step not found word-for-word in `message.text` → observation rejected; no state change
- [ ] Repeat check: `(item, value, quote)` already in history for this block version → no new alert fired
- [ ] Done check: when `done_when` evaluates true over current item states, block status is set to `stopped`
- [ ] Blocked source: `SourceBlocked` from reader is caught; a blocked observation is written to history; the source is never reported as "no change"
- [ ] `claimed_done` value: a message claiming done with no link/proof lands as `claimed_done`, not `confirmed`; watcher keeps running
- [ ] `new_history` is the previous history with the new observation(s) appended; never mutates the input
- [ ] `test_runner.py` covers each check with a focused test; each test calls `process_message` only — reader and AI step are injected as simple callables so tests stay fast and deterministic
- [ ] History is persisted to `data/H-001-history.json` by the runner after each call (append-only)
