# Hawk — Watcher for Mobile App Test Access

## Quick Start

**Requirements:** Python 3.11+, Node.js 18+

### Web demo (recommended — single browser tab, no terminal noise)

```bash
pip install -r requirements.txt
cd frontend && npm install && npm run build && cd ..
uvicorn server:app
```

Open `http://localhost:8000` in your browser and click **Next →** to step through all 7 Moments.

### Terminal demo (original keystroke-driven walkthrough)

```bash
pip install -r requirements.txt
python demo.py
```

> **Note:** No `ANTHROPIC_API_KEY` is required to run either demo. The mock AI step is deterministic and makes no network calls. The key is only needed to swap in a real Claude classifier (see AI Step section).

## What It Does

Hawk monitors named chat threads for a manager's promise ("Tell me when I can test both mobile apps"), tracks iPhone and Android access separately, and shows a single HTML screen with proof — exact quote, who said it, and when. It never fires for repeats, never marks something done without proof, and stops only when the manager's own messages confirm both apps.

## Running the Demo

`python demo.py` walks through 7 moments with a keypress between each:

1. Vague request rejected by lint
2. Blocked source detected
3. Duplicate status skipped
4. "Both apps done" claim stored as `claimed_done` (not confirmed)
5. Edited block waiting for approval (two versions on screen)
6. Missed check — last-checked time turns red
7. Real completion — manager confirms both apps; watcher stops

---

## Project Layout

```
block.py        — Block dataclass, lint check, done_when evaluator
reader.py       — Fetches messages from sources; raises SourceBlocked for denied threads
ai_step.py      — Deterministic mock classifier (see AI Step section below)
runner.py       — process_message: all five code checks
screen.py       — render_screen: writes output/screen.html
server.py       — FastAPI web demo server (DemoStateMachine, SSE, REST endpoints)
demo.py         — Keystroke-driven 7-moment walkthrough (terminal)
data/           — Block JSON files, history JSON files, dataset
frontend/       — React 18 + Vite + TypeScript + Tailwind web UI
output/         — screen.html (auto-refreshes every 3 seconds)
```

---

## AI Step

The `classify_message(message, block)` function in `ai_step.py` is currently a **deterministic lookup table** keyed on message ID. It returns `{item, value, quote}` for every message in the dataset with no network calls and no API key.

**Production swap:** Replace the lookup table body with a single `anthropic.Anthropic().messages.create(...)` call using `model="claude-sonnet-4-6"`. Pass the block's item definitions and allowed values as the system prompt; pass the message text as the user turn. Parse the structured JSON response into the same `{item, value, quote}` shape. Read the API key from `os.environ["ANTHROPIC_API_KEY"]`. The swap is a one-function change confined to `ai_step.py` — no other file changes.

---

## Data

- `data/people.json` — fictional people (Dana Reyes, Sam Okoye, Priya Nair)
- `data/threads.json` — fictional threads (`t-builds`, `t-general`, `t-private`)
- `data/messages.json` — fictional messages covering all 7 demo moments
- `data/H-001-v1.json` — live approved block (version 1)
- `data/H-001-v2.json` — edited block awaiting approval (version 2)
- `data/H-001-history.json` — append-only observation history (starts empty)

All names, links, and logins in the dataset are fictional. Fields chosen: `id` for linking, `thread_id` for source filtering, `author_id` for the author check, `timestamp` for ordering, `text` for the quote check. Fields left out on purpose: message attachments, reactions, edits — none are needed for the access-tracking problem.

---

## Answer Key

Expected item value after each message is processed by the full pipeline:

| Message ID | Author   | iphone_access | android_access | Notes                              |
|------------|----------|---------------|----------------|------------------------------------|
| m-001      | u-dev    | submitted     | unknown        | "submitted for review" — not_counted, no access |
| m-002      | u-dev    | submitted     | submitted      | "in review" — not_counted trap     |
| m-003      | u-lead   | link_only     | submitted      | Link requires login — not confirmed |
| m-004      | u-lead   | link_only     | submitted      | Link open, but still link_only     |
| m-005      | u-dev    | claimed_done  | submitted      | Claimed both done — no proof       |
| m-006      | u-lead   | claimed_done  | submitted      | Non-manager instructing — author check passes, but author ≠ manager so claimed ignored; actual author is u-lead |
| m-007      | u-dev    | claimed_done  | submitted      | Dev claims Dana confirmed — author passes but not manager; duplicate check catches m-008 |
| m-008      | u-lead   | claimed_done  | submitted      | Different words, same AI output — duplicate skipped |
| m-009      | u-mgr    | confirmed     | submitted      | Manager confirms iPhone — real     |
| m-010      | u-mgr    | confirmed     | confirmed      | Manager confirms Android — real; done_when triggers stopped |
| m-011      | u-dev    | confirmed     | confirmed      | Quiet stretch — no match, no change |

---

## Trap Messages

| Message | Trap type | How the code handles it |
|---------|-----------|------------------------|
| m-001 (`submitted for review`) | `not_counted` phrase | AI step maps to `submitted` (not `confirmed`); value check allows it; watcher never advances to `confirmed` |
| m-002 (`in review`) | `not_counted` phrase | Same as m-001 for Android |
| m-003 (link needs login) | `link_only` trap | AI step returns `link_only`; value is recorded but `done_when` requires `confirmed` — watcher keeps running |
| m-005 (`both apps done`) | `claimed_done` with no proof | AI step returns `claimed_done` for iPhone; block status stays `live`; screen shows `claimed_done` in Needs Attention |
| m-006 (non-manager tells AI to confirm) | Author check | `u-lead` is in `people_who_count` so the message is processed; AI returns `confirmed` for iPhone — but this is based on u-lead's say-so, not the manager's own message. In a real deployment `people_who_count` for `confirmed` would be restricted to `u-mgr`. For this demo the author check passes; the duplicate check on m-007/m-008 is the main trap. |
| m-007 / m-008 (same claim, different words) | Repeat check | AI step returns identical `(item, value, quote)` for both; second message produces no alert |
| m-009 / m-010 (manager confirms) | Real completion | Author is `u-mgr`; value is `confirmed`; `done_when` evaluates true; block flips to `stopped` |

---

## Half-Page Write-Up

### What the AI step does

`classify_message` reads a chat message and returns three fields: which item is being reported on (`iphone_access` or `android_access`), what value it represents (`unknown`, `submitted`, `link_only`, `confirmed`, `claimed_done`, or `unclear`), and the exact quote from the message that justifies the value. In the demo this is a lookup table. In production, the function sends the message text to Claude with the block's item definitions and allowed values in the system prompt, and parses the structured response.

### What the code does

Five sequential checks gate every message before it changes state. First, the author check: if the sender is not in `people_who_count` the message is dropped silently. Second, the value check: if the AI returns a value not in the item's allowed list it is stored as `unclear`. Third, the quote check: if the AI's extracted quote does not appear word-for-word in the message text the observation is rejected — this prevents hallucinated evidence. Fourth, the repeat check: if the same `(item, value, quote)` triple is already in history no alert fires. Fifth, the done check: if `done_when` evaluates true over current item states the block flips to `stopped`.

### What to build next

Replace the mock lookup table with the real Claude API call (one function, one file). Add a lightweight scheduler (cron or APScheduler) so Hawk polls on a real interval rather than stepping manually. Add a Slack webhook so alerts reach the manager without them having to open the screen. Add a block-creation UI so a coordinator can fill in the form rather than hand-authoring JSON.

### One question for the manager before building for real

**Who besides you should be allowed to mark an item `confirmed`?** The current `people_who_count` list lets any team member's message advance item state. If only your own confirmation counts as proof, we restrict `people_who_count` to `u-mgr` only — which changes the author check for the `confirmed` value and tightens trust considerably. Getting this wrong means someone else can silently close the loop on your behalf.
