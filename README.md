# Hawk — Watcher for Mobile App Test Access

## Quick Start

**Requirements:** Python 3.11+

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=your_key_here   # Windows: set ANTHROPIC_API_KEY=your_key_here
python demo.py
```

> **Note:** The demo uses a mock AI step — no network calls are made and no real API key is required to run. The `ANTHROPIC_API_KEY` variable is noted here for the production swap described below.

## What It Does

Hawk monitors named chat threads for a manager's promise ("Tell me when I can test both mobile apps"), tracks iPhone and Android access separately, and shows a single HTML screen with proof — exact quote, who said it, and when.

## Running the Demo

`python demo.py` walks through 7 moments with a keypress between each:

1. Vague request rejected by lint
2. Blocked source detected
3. Duplicate status skipped
4. "Both apps done" claim stored as `claimed_done` (not confirmed)
5. Edited block waiting for approval (two versions on screen)
6. Missed check — last-checked time turns red
7. Real completion — manager confirms both apps; watcher stops

## Project Layout

```
block.py        — Block dataclass, lint check, done_when evaluator
reader.py       — Fetches messages from sources; raises SourceBlocked for denied threads
ai_step.py      — Deterministic mock classifier (see AI Step section below)
runner.py       — process_message: all five code checks
screen.py       — render_screen: writes output/screen.html
demo.py         — Keystroke-driven 7-moment walkthrough
data/           — Block JSON files, history JSON files, dataset
output/         — screen.html (auto-refreshes every 3 seconds)
```

## AI Step

The `classify_message(message, block)` function in `ai_step.py` is currently a **deterministic lookup table** keyed on message ID. It returns `{item, value, quote}` for every message in the dataset with no network calls.

**Production swap:** Replace the lookup table with a single Claude API call (`claude-sonnet-4-6`). Pass the block's item definitions and allowed values in the system prompt; pass the message text in the user turn. Parse the JSON response into the same `{item, value, quote}` shape. Set `ANTHROPIC_API_KEY` from the environment. The swap is a one-function change confined to `ai_step.py`.

## Data

- `data/people.json` — fictional people (Dana Reyes, Sam Okoye, Priya Nair)
- `data/threads.json` — fictional threads (`t-builds`, `t-general`, `t-private`)
- `data/messages.json` — fictional messages covering all 7 demo moments
- `data/H-001-v1.json` — live approved block
- `data/H-001-v2.json` — edited block awaiting approval
- `data/H-001-history.json` — append-only observation history

All names, links, and logins in the dataset are fictional.

## Write-Up

*(See bottom of this file — filled in after ticket 08)*

---

## Answer Key

*(Filled in after ticket 08)*

## Trap Messages

*(Filled in after ticket 08)*
