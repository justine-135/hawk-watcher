Status: ready-for-agent

# Hawk – Watcher for Mobile App Test Access

## Problem Statement

A manager needs to know when they can test both mobile apps (iPhone and Android), but progress updates are scattered across chat threads, repeated in different words, and sometimes falsely claimed as done. There is no single trusted place to see the real state with proof — just noise, chasing, and "someone said done."

## Solution

A working Hawk watcher that monitors named chat threads for the manager's promise ("Tell me when I can test both of our mobile apps"), tracks iPhone and Android access separately, and shows the manager a single screen with proof — exact quote, who said it, and a link. The watcher never fires for repeats, never marks something done without proof, and stops only when the manager's own messages confirm both apps.

The build covers: a linted block stored as JSON, a mock AI step (deterministic lookup by message ID), all five code checks (quote, author, allowed value, repeat, done), saved history per block, and an HTML screen. A `demo.py` script walks through all seven required moments.

## User Stories

1. As a manager, I want to submit a plain-English request so that I do not need to know the block format.
2. As a coordinator, I want a lint check to reject a vague or incomplete block so that I catch errors before the watcher runs.
3. As a coordinator, I want clear error messages from lint so that I know exactly what field is missing or wrong.
4. As a coordinator, I want to set up a watcher without a developer so that I can operate Hawk independently.
5. As a manager, I want to approve a block by name before it goes live so that no watcher runs without my sign-off.
6. As a manager, I want an alert only when something real changes so that I am not pinged for repeats.
7. As a manager, I want each alert to show the exact quote, who said it, and a link so that I can verify it at a glance.
8. As a manager, I want iPhone and Android tracked separately so that I know which one is still blocking me.
9. As a manager, I want "submitted for review" to not count as access so that I am not misled by build pipeline steps.
10. As a manager, I want a link with no login to not count as proof so that I am not misled by incomplete access grants.
11. As a manager, I want only my own message confirming I am in to count as confirmed so that no one else can mark it done on my behalf.
12. As a task owner, I want my real update counted the first time I post it so that I am not chased for something I already did.
13. As a task owner, I want a repeated status in different words to not fire a second alert so that I am not blamed for spamming.
14. As a manager, I want "both apps are done" with no proof stored as `claimed`, not `done`, so that I am never shown a false completion.
15. As a manager, I want a blocked source reported once as blocked so that I know something is missing without being spammed.
16. As a manager, I want an unreadable source never reported as "no change" so that silence never looks like fine.
17. As a coordinator, I want to edit a block and have the new version wait for approval so that the live version keeps running while I fix it.
18. As a manager, I want the screen to show both the live and pending versions of a block so that I know a change is waiting for me.
19. As a manager, I want the last-checked time to turn red when a check is overdue so that I know if Hawk has gone silent.
20. As a manager, I want the screen to answer four morning questions: what needs me, what changed, what is stuck, is Hawk still checking.
21. As a manager, I want the screen divided into Needs Attention, Watching, and Stopped so that I can triage at a glance.
22. As a manager, I want each card to show the block version so that I know which approved rules are running.
23. As a manager, I want the watcher to stop automatically when both apps are confirmed so that I do not get alerts after I am done.
24. As a coordinator, I want a single `python demo.py` command to run the full guided demo so that I can present without setup friction.
25. As a reviewer, I want `python demo.py` to step through all seven moments with a keypress between each so that I can narrate live.

## Implementation Decisions

- **Language**: Python 3.11+. Single external dependency: `anthropic` SDK.
- **Storage**: JSON files. One block file per version (`data/H-001-v1.json`, `data/H-001-v2.json`), one history file per block ID (`data/H-001-history.json`). History is append-only and written by code only.
- **Layout**:
  - `block.py` — block dataclass, lint check, `done_when` evaluator
  - `reader.py` — fetches only the source IDs in the block (mocked as dict lookup); raises `SourceBlocked` for `t-private`
  - `ai_step.py` — deterministic mock keyed on message ID; returns `{item, value, quote}`
  - `runner.py` — `process_message(block, history, message)` → `{observations, alerts, new_history}`; all code checks live here
  - `screen.py` — `render_screen(blocks_with_history)` → HTML string; writes to `output/screen.html`
  - `demo.py` — keystroke-driven walkthrough of seven moments; each step prints a summary and refreshes `output/screen.html`
  - `data/` — block JSON files, history JSON files, dataset (people, threads, messages)
  - `output/` — `screen.html` (auto-refresh every 3 seconds via meta tag)
- **AI step contract**: the mock returns `{item: str, value: str, quote: str}` keyed on message ID. In production this would be a Claude API call (`claude-sonnet-4-6`) with the block's item definitions and allowed values in the system prompt. The API key would come from `ANTHROPIC_API_KEY`. The swap is a one-function change in `ai_step.py`.
- **Code checks in `runner.py`** (in order):
  1. Author check: `message.author_id` must be in `block.people_who_count`; skip if not.
  2. Value check: value from AI step must be in item's allowed list; store as `unclear` if not.
  3. Quote check: quote must appear word-for-word in `message.text`; reject observation if not.
  4. Repeat check: if `(item, value, quote)` already in history for this block version, no new alert.
  5. Done check: evaluate `block.done_when` over current item states; set block status to `stopped` if true.
- **`done_when` format**: structured JSON evaluated by code, e.g.:
  ```json
  {
    "operator": "AND",
    "conditions": [
      { "item": "iphone_access", "value": "confirmed" },
      { "item": "android_access", "value": "confirmed" }
    ]
  }
  ```
- **Allowed values for both items**: `unknown | submitted | link_only | confirmed | claimed_done | unclear`
- **`not_counted`**: `["submitted for review", "submitted", "in review", "pending review"]` — messages containing these phrases must not advance an item to `confirmed`.
- **Block versioning**: any change to `goal`, `sources`, `items`, or `done_when` produces a new version file with `status: in_review`. The old version file remains `status: live`. Both are shown on screen.
- **Missed check detection**: `runner.py` compares `history.last_checked` against `block.check_times` and current wall time. For the demo, `last_checked` is backdated in the history JSON to trigger the red state without waiting.
- **Blocked source**: `reader.py` raises `SourceBlocked` for `t-private`. `runner.py` catches it and writes a blocked observation to history. The screen shows "BLOCKED" on the card. Never reported as "no change".
- **Fictional dataset**:
  - People: Dana Reyes `u-mgr` (manager), Sam Okoye `u-lead` (dev lead), Priya Nair `u-dev` (developer)
  - Threads: `t-builds` (readable), `t-general` (readable), `t-private` (blocked — reader raises `SourceBlocked`)
  - Messages cover all seven demo moments and all required data-set cases from the brief.

## Testing Decisions

A good test feeds inputs in at the seam and asserts on the returned value only — no mocking of internal calls, no asserting on file writes, no inspecting private state.

**Three seams, three test modules:**

- `test_lint.py` — feeds block dicts into `lint(block)`, asserts on `{ok, errors[]}`. Cases: valid block passes, missing `expires_on` fails, more than 3 sources fails, missing `goal` fails, blank `goal` fails.
- `test_runner.py` — feeds `(block, history, message)` into `process_message(...)`, asserts on `{observations, alerts, new_history}`. Cases: wrong author skipped, duplicate skipped, bad value stored as `unclear`, quote mismatch rejected, `claimed_done` stored as claimed not done, blocked source raises and is recorded, done condition triggers `stopped`.
- `test_screen.py` — feeds `blocks_with_history` into `render_screen(...)`, asserts the returned HTML string contains the right section headings, card fields, and red timestamp markup.

No prior art in the codebase (greenfield). Standard `pytest` with no extra plugins.

## Out of Scope

- A real chat platform integration (Slack, Teams, etc.) — sources are mocked as local JSON.
- A real scheduler (cron, Celery) — the demo runner steps through moments manually.
- Authentication or multi-user access control beyond the `visible_to` field in the block.
- Block creation UI — the block is hand-authored JSON for this submission.
- The AI draft-block flow (manager asks → AI drafts a block) — the block is pre-written.
- The AI watcher-review step — lint is code only for this submission.
- Alerting via email, Slack, or any external channel — alerts are recorded in history and shown on screen only.
- Multiple concurrent blocks beyond the one required by the brief (H-001 and its v2 edit).

## Further Notes

- The brief states "silence must never look like fine." The screen must visually distinguish a late check (red timestamp) from a normal watching state. This is a trust requirement, not a cosmetic one.
- The mock AI step must be clearly labelled in the README with a one-paragraph explanation of what a production implementation would look like and what the swap would cost.
- The half-page write-up (what the AI does, what the code does, what to build next, one question for the manager) is part of the README.
- Presentation is Wednesday Dec 2, 2026 — the demo must be stable and require no network calls beyond the (mocked) AI step.
