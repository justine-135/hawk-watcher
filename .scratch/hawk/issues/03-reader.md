# 03: Reader

**What to build:** `reader.py` — fetches messages for the source IDs listed in a block, read-only. Raises `SourceBlocked` for any source the reader is not permitted to open (`t-private`). Never fetches a source not in the block.

**Blocked by:** 01 (block schema + dataset)

**Status:** ready-for-agent

- [ ] `fetch_messages(block) → list[message]` returns only messages whose `thread_id` is in `block.sources`
- [ ] Raises `SourceBlocked(thread_id)` immediately when the thread is `t-private`
- [ ] Never returns messages from threads not listed in `block.sources`
- [ ] Messages are loaded from `data/messages.json` (no network calls)
- [ ] `SourceBlocked` is a named exception class, not a bare `Exception`
- [ ] Independently testable: a test can call `fetch_messages` with a block dict and assert on the returned list or the raised exception
