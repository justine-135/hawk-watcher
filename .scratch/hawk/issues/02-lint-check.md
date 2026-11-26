# 02: Lint check

**What to build:** `lint(block) → {ok: bool, errors: list[str]}` in `block.py`, plus `test_lint.py`. A vague or incomplete block is rejected before it can be approved or run. Demo moment 1 (vague request rejected) works end-to-end.

**Blocked by:** 01 (block schema + dataset)

**Status:** ready-for-agent

- [ ] `lint(block)` returns `{ok: True, errors: []}` for a valid block
- [ ] Rejects a block missing `expires_on` with a clear error string
- [ ] Rejects a block with more than 3 sources
- [ ] Rejects a block missing `goal`
- [ ] Rejects a block whose `goal` is blank or whitespace-only
- [ ] Rejects a block missing `done_when`
- [ ] Rejects a block missing `items`
- [ ] Rejects a block missing `people_who_count`
- [ ] Returns all errors found, not just the first
- [ ] `test_lint.py` covers each rejection case and the happy path; tests call `lint()` only — no file I/O in tests
