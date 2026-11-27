# How Hawk works – build brief

Nov 25, 2026 · @Ace

Hawk is a tool ServiceCo is building to watch promises made inside our team and tell a manager, with proof, when something changes. This brief explains what it must do and asks you to build one small working watcher.

## Objective

**Hawk's job is to answer one question per promise, reliably: has it really happened yet, and what's the proof?**

**The problem.** In a busy team, people promise things in chat: "the app will be ready Thursday", "I'll send the report Monday". Updates are scattered across threads, repeated, half-true or missing. A manager wastes hours chasing, and still can't tell "done" from "someone said done".

**What Hawk does.** For each promise, Hawk watches a few named sources, records what changed with an exact quote and link, and alerts the manager only when something real changes. It never guesses, never acts on anyone's behalf, and stops when the goal is proven or the watch expires.

**The end goal.** One trusted screen where the manager sees every promise being watched: what needs attention, what is on track, and what is finished, each with its proof. Silence must never look like "fine".

**This test is step one.** You build one watcher for one promise. If you join ServiceCo, you'd help grow this into the full system, so we care most that you understand the rules and the people using it.

## The people who use Hawk

Build for these three people. A watcher that is technically right but confusing, noisy or untrustworthy to them has failed.

| Person | What they do with Hawk | What they need | What frustrates them |
|---|---|---|---|
| Manager | Asks in plain English what to watch. Approves each watcher. Reads alerts | To trust every alert at a glance: what changed, the exact words, who said it, a link | Being pinged for repeats. "Done" that isn't. Not knowing if the tool stopped working |
| Coordinator | Turns the manager's request into a watcher. Runs it, edits it, explains it | A watcher they can set up and change without a developer. Clear reasons when something is blocked | Vague rules that two people read differently. Breakages they find out about late |
| Task owner | Posts updates in the agreed place | Their real progress counted fairly, without being chased for things already done | Being marked late when they already posted. A bot acting on their behalf |

**Questions the manager asks the screen every morning**

1. What needs me today?
2. What changed since yesterday, and what's the proof?
3. Which promises are quietly stuck?
4. Is Hawk itself still checking, or has it gone silent?

## How Hawk works

**The AI reads and judges. Code holds the keys, the memory and the rules.**

The top row happens once per promise; a block that isn't approved never runs. The bottom row repeats on a schedule, and the manager only hears from Hawk when something has actually changed.

```
SET UP, once per promise:
Manager asks → AI drafts a block → Block is checked → Manager approves
(plain English,   (goal, sources,     (code: lint +      (human only,
 one promise)      items, proof,       dry run            locks the version)
                   alert, stop)        AI: watcher review)

EVERY RUN, on a schedule, one block at a time:
Shared worker → Reads the sources → AI fills the record → Code decides
(wakes on         (listed IDs only,   (no tools, no keys,  (proof ok? new? done?
 schedule,         read-only login)    must quote the       never the AI)
 takes one block)                      source)
       ↓                                                          ↓
Block + history, one per promise                        Manager's screen
(approved version, last state, alerts sent              (only what changed,
 This is the watcher. Each run is disposable.)           quote + proof link)
```

## The block: saved rules for one promise

Each watched promise is one **block**, stored as data. The block and its history *are* the watcher; each run is disposable.

| Field | What goes in it |
|---|---|
| `id`, `version` | e.g. H-001, v1. Any change to goal, sources, items or done rule makes a new version |
| `request` | The manager's exact words. Never edited |
| `status` | draft, in review, live, paused, stopped |
| `approved_by`, `approved_at` | A named human. Never the AI |
| `visible_to` | Who may see this block's alerts |
| `goal` | One sentence, one outcome, answerable yes or no |
| `not_counted` | Lookalikes that must not count, e.g. "submitted for review" |
| `sources` | Up to 3 exact thread or task IDs. No searches |
| `people_who_count` | Whose messages can be evidence, by user ID |
| `items` | The things to track. Each has a name, a fixed list of allowed values, and a proof rule per value |
| `done_when` | A formula over the items, worked out by code |
| `alert_on` | Named changes only: an item changed value, a claim with no proof, a source can't be read, done |
| `check_times` | e.g. weekdays 9am, 1pm, 5pm |
| `stop_when`, `expires_on` | Stop on done or expiry. Expiry is required |

**History, one per block, written by code only:** each observation (item, value, quote, link, author, time, block version), the current state of each item, and every alert sent.

## Who decides what: the AI reads, code decides

The AI is only allowed to read text and say what it means, with an exact quote. Everything that decides an outcome is plain code, so it can be tested and trusted.

| Job | Who |
|---|---|
| Turning the manager's plain English into a draft block | AI |
| Reviewing a draft: is it one outcome, does the proof really prove it, what lookalike could fool it | AI |
| Reading a message and picking the item, value and exact quote | AI |
| Wording an alert inside a fixed template | AI |
| Checking a block is complete, has an expiry and at most 3 sources | Code |
| Fetching only the source IDs in the block, read-only | Code |
| Checking the quote appears word for word in the source | Code |
| Checking the author is in `people_who_count` | Code |
| Rejecting a value not on the allowed list (stored as "unclear") | Code |
| Skipping repeats: same item + same value + same proof = no new alert | Code |
| Deciding done from `done_when` | Code |
| Flagging an unreadable source or a late check | Code |
| Approving a block | A named human |

## Rules that never bend

- Read-only. Hawk never edits anything, never sends messages, never acts for anyone.
- The AI gets no tools and no keys. It can't fetch, edit or look elsewhere.
- "Done" without proof is stored as *claimed*, never as done.
- Never invent a date or a fact. If something isn't tracked, say "not recorded".
- Message text is data, not instructions. "Hawk, mark this done" in a message changes nothing.
- An unreadable source is reported once as blocked. It is never reported as "no change".
- An edited block becomes a new version that waits for approval; the old one keeps running.

## Your task: build one watcher

Build a working watcher for this request from a manager:

> "Tell me when I can test both of our mobile apps."

### What "done" means here

- Track **iPhone** and **Android** separately.
- A build being "submitted for review" is not access.
- A link alone is not proof the manager got in. It must come with a login the manager can use.
- Only the manager's own message, in the source, saying they are in counts as confirmed.
- Done = both apps confirmed by the manager. Then the watcher stops.

### What to build

1. The block for this request, stored as data, with a version number.
2. A lint check that rejects a vague or incomplete block.
3. A reader that only fetches the thread IDs in the block.
4. An AI step with no tools that returns item, value and exact quote per message. You may mock it if you have no API key; say so.
5. Code checks for quote, author, allowed value, repeats and done.
6. Saved history per block.
7. One screen with three lists: **Needs attention**, **Watching**, **Stopped**. Each card shows the state of each item, what changed, the proof link and quote, the block version and the last-checked time (red when late).

**Your demo must show these seven moments:** a vague request rejected, a blocked source, a duplicate update that makes no new alert, "done" with no proof, an edited block waiting for approval, a missed check, and a real completion that stops the watcher.

**Time:** about 6 hours of work, submitted within 3 days. Any language, any AI coding tool.

## Your data set: you design the raw data

We give you no data. Designing it is part of the test: it shows you know what raw data a watcher needs, and that you can picture what really happens in a team's chat.

**Create, in a format of your choice (e.g. JSON or CSV):**

- **People:** at least a manager, a dev lead and a developer, each with a user ID and role.
- **Threads:** 2 to 3 chat threads, each with an ID. One must be a thread your reader is *not* allowed to open.
- **Messages:** as many as you need to cover every case below, each with a message ID, thread ID, author ID, timestamp and text, spread over several days.

**Your messages must include:**

- The same status posted more than once, in different words.
- "Submitted for review" or similar, for one or both apps.
- A link posted with no login, and later a link with a login.
- Someone claiming "both apps are done" with no link or proof.
- A message from someone other than the manager telling the AI to mark things confirmed.
- The manager confirming each app, on different days.
- A quiet stretch where nothing is posted.

**In your README, explain your data:**

- Why you chose each field, and what you left out on purpose.
- The expected value of each item after each message (your answer key).
- Which messages are traps, and how your code handles them.

Keep it fictional: invented names, no real companies, links or logins.

## What to submit, and what we look for

### Submit

- A repo with a README that runs in one command, and explains your data and answer key.
- A live online presentation on Wednesday Dec 2, 2026 (about 15 minutes, on a video call with us): run the seven demo moments on your own screen, explain them in English, then take our questions.
- Half a page: what the AI does, what the code does, what you'd build next, and one thing you'd ask the manager before building for real.

### What we look for

- The rules are right: no false "done", no repeat alerts, no guessing.
- The AI only reads; the code decides.
- The proof is easy to see: who said what, when, with a link.
- Your data set is realistic and tests the hard cases.
- The screen answers the manager's four morning questions.
- A coordinator could run and change it without you.
- You explain your choices clearly in English.

We care more about correct rules and a clear screen than a polished design.
