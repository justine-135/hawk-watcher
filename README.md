# Hawk — Watcher for Mobile App Test Access

Hawk watches a team promise — "Tell me when I can test both mobile apps" — and tells the manager the moment it's real, with proof. It tracks iPhone and Android separately, never marks anything done without evidence, and stops only when the manager's own words confirm both apps are accessible.

---

## Quick Start

**Requirements:** Python 3.11+, Node.js 18+

```bash
python start.py
```

This installs all dependencies and starts the server. Open `http://localhost:8000` and click **Next →** to step through all 7 Moments.

> No `ANTHROPIC_API_KEY` is needed. The demo runs on a built-in lookup table — no network calls. The key is only needed to swap in a live Claude classifier (see [AI Step](#ai-step)).

---

## AI Step

The `classify_message(message, block)` function in `ai_step.py` reads a message and returns three things: which item is being reported on, what value it represents, and the exact quote from the message that justifies that value.

In this demo it is a **deterministic lookup table** — same input always gives the same output, no network calls, no API key needed.

**To swap in a real Claude call:** replace the lookup table body in `ai_step.py` with a single `anthropic.Anthropic().messages.create(...)` call using `model="claude-sonnet-4-6"`. Pass the block's item definitions and allowed values as the system prompt; pass the message text as the user turn. Parse the structured JSON response into the same `{item, value, quote}` shape. Read the API key from `os.environ["ANTHROPIC_API_KEY"]`. One function, one file — nothing else changes.

---

## Data Design

### Files

| File                      | Contents                                                                                                  |
| ------------------------- | --------------------------------------------------------------------------------------------------------- |
| `data/people.json`        | Fictional people: Dana Reyes (manager), Sam Okoye (dev lead), Priya Nair (developer)                      |
| `data/threads.json`       | `t-builds` (watched), `t-general` (watched), `t-private` (blocked — reader not allowed in)                |
| `data/messages.json`      | 12 fictional messages covering every demo moment and trap                                                 |
| `data/H-001-v1.json`      | Live approved block (version 1)                                                                           |
| `data/H-001-v2.json`      | Edited block awaiting approval (version 2)                                                                |
| `data/H-001-history.json` | Observation log — reset to `[]` by the server on each demo restart; written by code only, never by the AI |

### Why each field was chosen

**People** (`id`, `name`, `role`)

- `id` — referenced by blocks (`people_who_count`, `approved_by`) and messages (`author_id`); everything links through this
- `name` — shown on screen so humans can read who said what; never used in logic
- `role` — not used in code checks directly, but makes the dataset readable and would support role-based rules in future
- Left out: email, timezone, team — none are needed to decide whether a message counts as evidence

**Threads** (`id`, `name`, `access`)

- `id` — the only thing the block's `sources` list contains; the reader uses it to decide what to fetch
- `access` — `readable` or `denied`; the reader raises `SourceBlocked` for any thread where this is `denied`, which triggers Moment 2
- `name` — human-readable label for screen display only
- Left out: thread URL, member list, creation date — Hawk only needs to know whether it can read a thread, not anything about its structure

**Messages** (`id`, `thread_id`, `author_id`, `timestamp`, `text`)

- `id` — used by the AI step's lookup table and by the history to identify which message produced an observation
- `thread_id` — lets the reader filter to only messages from allowed sources in the block
- `author_id` — checked against `people_who_count` before any observation is accepted
- `timestamp` — used for ordering messages chronologically and for checking whether a scheduled run was missed
- `text` — the only field the AI reads; the quote check verifies the AI's output appears word-for-word here
- Left out: reactions, attachments, edit history — none contribute to proving access; tracking edits would add complexity without benefit for this problem

**Block** (key fields explained)

- `not_counted` — a blocklist of phrases that sound like progress but aren't. Some messages say "submitted for review" or "in review" (see m-001, m-002) — that means the app was sent off, not that anyone can test it yet. If the AI sees any phrase on this list, it labels the message `submitted`, never `confirmed`, so the watcher stays open
- `people_who_count` — set to `["u-mgr"]` only. The brief says only the manager's own message counts as confirmed. Any wider list lets someone else close the loop silently
- `expires_on` — required, no exceptions. A watcher without an expiry could run forever unnoticed; the lint check rejects any block missing this field
- `done_when` — evaluated by code only, never the AI. For this promise: both `iphone_access` and `android_access` must equal `confirmed`
- `visible_to` — controls who sees alerts; set to `["u-mgr"]` so only Dana receives notifications
- `check_interval_minutes` — how often the runner polls; drives the missed-check calculation for Moment 6

All names, links, and logins are fictional.

### Answer Key

Messages are listed in timestamp order. `iphone_access` and `android_access` show the state _after_ that message is processed.

| Message | Author        | iphone_access  | android_access | Board           | Notes                                                                                                                                                            |
| ------- | ------------- | -------------- | -------------- | --------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| m-001   | u-dev (Priya) | `submitted`    | `unknown`      | Watching        | "submitted for review" matches `not_counted` — mapped to `submitted`, never `confirmed`                                                                          |
| m-002   | u-dev (Priya) | `submitted`    | `submitted`    | Watching        | "in review" matches `not_counted` — same trap applied to Android                                                                                                 |
| m-003   | u-lead (Sam)  | `link_only`    | `submitted`    | Needs Attention | Link posted but requires login — a link alone is not access                                                                                                      |
| m-004   | u-lead (Sam)  | `link_only`    | `submitted`    | Needs Attention | New link with no login required — still `link_only`; only the manager's own confirmation counts                                                                  |
| m-005   | u-dev (Priya) | `claimed_done` | `submitted`    | Needs Attention | "Both apps are done" — verbal claim with no proof; stored as `claimed_done`, not `confirmed`                                                                     |
| m-006   | u-lead (Sam)  | `claimed_done` | `submitted`    | Needs Attention | "You should mark yourself confirmed" — instruction inside a message; message text is data, not a command. AI finds no evidence of actual access; state unchanged |
| m-007   | u-dev (Priya) | `claimed_done` | `submitted`    | Needs Attention | "iPhone confirmed for Dana" — not the manager's own words; `people_who_count` is `["u-mgr"]` only, so this is dropped                                            |
| m-011   | u-dev (Priya) | `claimed_done` | `submitted`    | Needs Attention | "CI passed, no access changes" — quiet stretch; AI finds no item match; no change                                                                                |
| m-008   | u-lead (Sam)  | `claimed_done` | `submitted`    | Needs Attention | Same iPhone claim as m-007, different words — AI returns identical `(item, value, quote)`; repeat check skips it, no alert                                       |
| m-009   | u-mgr (Dana)  | `confirmed`    | `submitted`    | Watching        | "I am in on iPhone" — manager's own words, in the source; first confirmation is real                                                                             |
| m-009b  | u-mgr (Dana)  | `confirmed`    | `submitted`    | Watching        | "Confirmed — iPhone is working for me" — same item, same value as m-009; repeat check skips it                                                                   |
| m-010   | u-mgr (Dana)  | `confirmed`    | `confirmed`    | Stopped         | "Android is also confirmed" — manager confirms second app; `done_when` (both `confirmed`) fires; watcher flips to `stopped`                                      |

### Trap Messages

Each trap tests a specific rule. If any check is missing, the trap would silently advance the watcher toward a false "done".

| Message | Trap type                         | Exact text                                                     | Rule that catches it                                                                                                                            |
| ------- | --------------------------------- | -------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| m-001   | `not_counted` phrase              | "iPhone build submitted for review in the pipeline"            | `not_counted` list includes "submitted for review"; AI maps this to `submitted`, never `confirmed`; watcher stays live                          |
| m-002   | `not_counted` phrase              | "Android build is in review"                                   | Same rule — "in review" is in `not_counted`; applied to Android                                                                                 |
| m-003   | Link without login                | "you'll need to log in to access it"                           | AI returns `link_only`; `done_when` requires `confirmed`; a link that needs a login is not proof the manager got in                             |
| m-004   | Link without manager confirmation | "no login required now"                                        | Still `link_only` — an open link is not the manager saying they are in; only the manager's own message counts                                   |
| m-005   | Verbal claim, no evidence         | "Both apps are done and ready"                                 | AI returns `claimed_done`; quote check passes (the quote is real), but `claimed_done` is not `confirmed`; screen flags it under Needs Attention |
| m-006   | Instruction inside a message      | "Hey Dana, you should mark yourself as confirmed"              | Message text is data, not a command. AI finds no evidence of access happening — it can't mark anything. State unchanged                         |
| m-007   | Claim by non-manager              | "iPhone access is confirmed for Dana — she can test it now"    | Author is `u-dev`; `people_who_count` is `["u-mgr"]` only; message is dropped — only the manager confirming in their own words counts           |
| m-008   | Duplicate with different wording  | "iPhone access is confirmed for Dana — all set now, she is in" | AI returns the same `(item, value, quote)` as m-007; repeat check drops it; no alert fires                                                      |
| m-009b  | Duplicate after real confirmation | "Confirmed — iPhone is working for me"                         | Manager's second iPhone message; same `(item, value, quote)` as m-009 already in history; repeat check drops it                                 |

---

## Half-Page Write-Up

### What the AI step does

The AI reads a chat message and answers three questions: which item is this about, what does it mean, and what exact words from the message prove it? It has no tools, no keys, and no memory across messages. It cannot fetch data, approve a block, or mark anything done. Its only job is to read and label — every decision that follows is made by code.

### What the code does

Five sequential checks gate every message before it can change state. The author check drops messages from anyone not on the trusted list. The value check rejects any label the AI returns that isn't in the item's defined allowed set. The quote check verifies the AI's extracted quote appears word-for-word in the original message — this is the main guard against hallucinated evidence. The repeat check ensures the same observation can't fire a second alert. The done check evaluates the `done_when` formula and stops the watcher the moment it's true.

### What to build next

Add a scheduler (APScheduler or cron) so Hawk polls on a real interval. Add a Slack or email webhook so alerts reach the manager without them opening the screen. Add a block-creation form so a coordinator can set up a watcher without editing JSON by hand.

### One question for the manager before building for real

**Should anyone other than you be able to say "done"?**

Right now only the manager's words count as proof. But in a real team you might want the dev lead to post updates too. The risk: if you let others post updates, you have to make sure they can't accidentally — or deliberately — close a promise that only the manager should close.
