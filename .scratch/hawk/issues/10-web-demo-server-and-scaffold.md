# 10: Web demo — server, state machine, SSE, tests, and React scaffold

**What to build:** A working browser tab that shows live Hawk cards updating in real time, verifiable by both a pytest suite and a human opening the page.

**Blocked by:** None (can start immediately)

**Status:** done

- [ ] `server.py` — FastAPI app with a `DemoStateMachine` class (in-memory, not persisted) that holds the current Moment index (0–7), accumulated history, and block state. Imports `runner`, `block`, `ai_step`, `reader` directly — no copy of logic.
- [ ] `GET /state` returns the full state shape: `{ moment, moment_title, moment_summary, blocks, evidence_messages, lint_errors, done }`. Each block entry includes `id, version, status, goal, items, last_checked, last_checked_overdue`. `evidence_messages` are looked up from `data/messages.json` by message ID and shaped as `{ id, author_id, author_name, timestamp, text, thread_id }`.
- [ ] `POST /next` advances the Moment index by 1 and executes that Moment's logic (mirroring the sequence in `demo.py`). Returns the new state.
- [ ] `POST /restart` resets the state machine to Moment 0. Returns the reset state.
- [ ] `GET /stream` keeps an SSE connection open (`text/event-stream`) and emits a `data: <json>\n\n` event each time `/next` or `/restart` changes state. Reconnects automatically if the client drops.
- [ ] `test_demo_api.py` using FastAPI's `TestClient` (httpx). Calls `POST /restart` to reset, then advances all 7 Moments with `POST /next`, asserting on `GET /state` after each: Moment 1 `lint_errors` non-empty + `blocks[0].status == "draft"`; Moment 2 blocked observation present + `moment_summary` mentions "BLOCKED"; Moment 3 item states unchanged from Moment 2; Moment 4 an item value is `claimed_done` + block not stopped; Moment 5 `len(blocks) == 2` with statuses `live` and `in_review`; Moment 6 `blocks[0].last_checked_overdue == True`; Moment 7 both item values `confirmed` + `blocks[0].status == "stopped"` + `done == True`.
- [ ] `frontend/` — Vite + React 18 + TypeScript project with shadcn/ui and Tailwind configured.
- [ ] Three-column layout: Needs Attention / Watching / Stopped. Hawk cards show status badge, goal, items with proof quote and author, and last-checked timestamp (rendered red when `last_checked_overdue` is true).
- [ ] `EventSource` client connects to `GET /stream`; card state updates live on each SSE event. Vite dev server proxies `/api` to FastAPI (configured in `vite.config.ts`).
- [ ] `requirements.txt` updated to include `fastapi`, `uvicorn[standard]`, `httpx`.
