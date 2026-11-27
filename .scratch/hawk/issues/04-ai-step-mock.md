# 04: AI step (mock)

**What to build:** `ai_step.py` — a deterministic mock that returns `{item, value, quote}` keyed on message ID. Covers every message in the dataset. The README explains what a production Claude API implementation would look like and what the swap costs.

**Blocked by:** 01 (block schema + dataset)

**Status:** ready-for-agent

- [ ] `classify_message(message, block) → {item: str, value: str, quote: str}` is the public function
- [ ] Returns the scripted response for every message ID in `data/messages.json`
- [ ] Returns `{item: None, value: None, quote: None}` (or a sentinel) for unrecognised message IDs
- [ ] No network calls, no API key required
- [ ] The mock lookup table covers: a submitted-for-review message, a link-only message, a link-with-login message, a claimed-done message, a non-manager confirm attempt, the manager's iPhone confirmation, the manager's Android confirmation, and duplicate-wording messages
- [ ] README section explains: the mock is a lookup table keyed on message ID; in production, `classify_message` would call `claude-sonnet-4-6` with the block's item definitions and allowed values in the system prompt; the swap is a one-function change; the API key would come from `ANTHROPIC_API_KEY`
