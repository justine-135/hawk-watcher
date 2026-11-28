# GLOSSARY

## Block
The complete saved rules for one watched promise. Contains the goal, sources, items, done condition, alert rules, and schedule. The block and its history together *are* the watcher. Each run is disposable; the block persists.

## Promise
A commitment made by a manager that Hawk is asked to watch (e.g. "the app will be ready Thursday"). One promise = one block.

## Request
The manager's exact words, as entered by the coordinator when creating a block. Never edited. Stored in the block as `request`. The AI uses it to draft the block's goal, sources, items, and done condition.

## Item
One trackable thing within a block. Has a name, a fixed list of allowed values, and a proof rule per value. Example: `iphone_access` with values `unknown | submitted | link_only | confirmed`.

## Observation
A single record written to history by code: item, value, exact quote, link, author ID, timestamp, block version. Never written by the AI.

## Proof
Evidence that an item has reached a value. Requires: (1) exact quote present word-for-word in the source, (2) author is in `people_who_count`, (3) value is on the allowed list.

## Claimed
The state stored when someone asserts done but no proof exists. Never treated as done. Distinct from `confirmed`.

## Source
An exact thread or task ID listed in the block. The reader fetches only these IDs, read-only. At most 3 per block.

## History
The append-only log for one block, written by code only. Contains every observation and every alert sent.

## AI Step
The step where the AI reads a message's text and returns `{item, value, quote}`. The AI has no tools, no keys, and cannot fetch or write anything. All decisions from its output are made by code.

## Lint Check
Code validation that a block is complete before it can be approved. Rejects blocks missing required fields (e.g. no `expires_on`, no `goal`, more than 3 sources).

## Worker
The scheduled process that wakes on a schedule, picks up one block at a time, reads its sources, runs the AI step per message, then runs code checks.

## Alert
A notification to the manager triggered by a named change in `alert_on`. Never fired for a repeat (same item + value + proof already seen).

## Done
The block state reached when `done_when` evaluates to true in code. Requires proof for every required item. Never decided by the AI.

## Moment
One of the seven scripted steps in the live demo, each illustrating a distinct Hawk behaviour. Moments are presenter-controlled and fire in sequence; they are not part of the production system.
