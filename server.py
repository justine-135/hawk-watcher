"""FastAPI web demo server for Hawk — owns the demo state machine."""

import asyncio
import json
import sys
from collections.abc import AsyncGenerator
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent / "src"))

from fastapi import FastAPI
from fastapi.responses import FileResponse, HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from src.hawk.ai_step import classify_message
from src.hawk.block import current_item_states, lint
from src.hawk.reader import fetch_messages
from src.hawk.runner import process_message, process_message_safe

DATA = Path(__file__).parent / "data"


# ── static data loaded once ────────────────────────────────────────────────────

def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


_MESSAGES: dict[str, dict] = {
    m["id"]: m for m in _load_json(DATA / "messages.json")}
_PEOPLE: dict[str, dict] = {
    p["id"]: p for p in _load_json(DATA / "people.json")}
_BLOCK_V1_TEMPLATE: dict = _load_json(DATA / "H-001-v1.json")
_BLOCK_V2_TEMPLATE: dict = _load_json(DATA / "H-001-v2.json")

_ALL_MESSAGES: list[dict] = sorted(
    (
        {
            "id": m["id"],
            "thread_id": m.get("thread_id", ""),
            "author_id": m.get("author_id", ""),
            "author_name": _PEOPLE.get(m.get("author_id", ""), {}).get("name", m.get("author_id", "")),
            "timestamp": m.get("timestamp", ""),
            "text": m.get("text", ""),
        }
        for m in _MESSAGES.values()
    ),
    key=lambda m: m["timestamp"],
)


# ── SSE subscriber registry ────────────────────────────────────────────────────

_subscribers: list[asyncio.Queue] = []


def _broadcast(state: dict) -> None:
    for q in _subscribers:
        try:
            q.put_nowait(state)
        except asyncio.QueueFull:
            pass


# ── state helpers ──────────────────────────────────────────────────────────────

def _item_states_detail(block: dict, history: list[dict]) -> dict:
    version = block.get("version", 1)
    folded = current_item_states(history, version)
    result = {}
    for item_name in block.get("items", {}):
        value = folded.get(item_name, "unknown")
        proof_quote = ""
        proof_author = ""
        for obs in reversed(history):
            if (obs.get("block_version") == version
                    and obs.get("item") == item_name
                    and obs.get("event") == "observation"):
                proof_quote = obs.get("quote") or ""
                aid = obs.get("author_id", "")
                proof_author = _PEOPLE.get(aid, {}).get("name", aid)
                break
        result[item_name] = {
            "value": value,
            "proof_quote": proof_quote,
            "proof_author": proof_author,
            "proof_link": "",
        }
    return result


def _last_checked_info(block: dict, history: list[dict]) -> tuple:
    """Return (last_checked_iso | None, overdue: bool)."""
    last_checked = None
    for obs in reversed(history):
        if "checked_at" in obs:
            last_checked = obs["checked_at"]
            break
    if last_checked is None:
        return None, False
    interval = block.get("check_interval_minutes", 60)
    try:
        dt = datetime.fromisoformat(last_checked)
        diff_minutes = (datetime.now(UTC) - dt).total_seconds() / 60
        return last_checked, diff_minutes > interval
    except ValueError:
        return last_checked, False


def _column(status: str, blocked_sources: list[str]) -> str:
    if status == "stopped":
        return "stopped"
    if status in ("draft", "in_review") or blocked_sources:
        return "needs_attention"
    return "watching"


def _shape_block(block: dict, history: list[dict], status_override: str | None = None) -> dict:
    last_checked, overdue = _last_checked_info(block, history)
    blocked_sources = [obs["source"]
                       for obs in history if obs.get("event") == "blocked"]
    status = status_override or block.get("status", "")
    return {
        "id": block.get("id"),
        "version": block.get("version"),
        "status": status,
        "column": _column(status, blocked_sources),
        "goal": block.get("goal", ""),
        "items": _item_states_detail(block, history),
        "last_checked": last_checked,
        "last_checked_overdue": overdue,
        "blocked_sources": blocked_sources,
    }


def _shape_evidence(msg_ids: list[str]) -> list[dict]:
    result = []
    for mid in msg_ids:
        msg = _MESSAGES.get(mid)
        if not msg:
            continue
        person = _PEOPLE.get(msg.get("author_id", ""), {})
        result.append({
            "id": msg["id"],
            "author_id": msg.get("author_id"),
            "author_name": person.get("name", msg.get("author_id")),
            "timestamp": msg.get("timestamp"),
            "text": msg.get("text"),
            "thread_id": msg.get("thread_id"),
        })
    return result


# ── demo state machine ─────────────────────────────────────────────────────────

class DemoStateMachine:
    def __init__(self) -> None:
        self.moment: int = 0
        self.moment_title: str = ""
        self.moment_summary: str = ""
        self.lint_errors: list[str] = []
        self.done: bool = False
        self.evidence_message_ids: list[str] = []
        self._block_v1: dict = {}
        self._block_v2: dict = {}
        self._history_v1: list[dict] = []
        self._history_v2: list[dict] = []
        self._display_v1_history: list[dict] = []
        self._show_v2: bool = False
        self._draft_block: dict | None = None
        self._v1_status_override: str | None = None
        self.reset()

    def reset(self) -> None:
        self.moment = 0
        self.moment_title = "Before demo"
        self.moment_summary = "Press Next → to begin."
        self.lint_errors = []
        self.done = False
        self.evidence_message_ids = []

        self._block_v1 = dict(_BLOCK_V1_TEMPLATE)
        self._block_v2 = dict(_BLOCK_V2_TEMPLATE)
        self._history_v1 = []
        self._history_v2 = []
        self._display_v1_history = []
        self._show_v2 = False
        self._draft_block = None
        self._v1_status_override = None

        for f in DATA.glob("*-history.json"):
            f.write_text("[]", encoding="utf-8")

    def advance(self) -> None:
        if self.moment >= 7:
            return
        self.moment += 1
        self.lint_errors = []
        self.evidence_message_ids = []
        self._draft_block = None
        self._v1_status_override = None

        dispatch = {
            1: self._moment_1,
            2: self._moment_2,
            3: self._moment_3,
            4: self._moment_4,
            5: self._moment_5,
            6: self._moment_6,
            7: self._moment_7,
        }
        dispatch[self.moment]()

    # ── individual moments ─────────────────────────────────────────────────────

    def _moment_1(self) -> None:
        self.moment_title = "Vague request rejected"
        vague_block = {
            "id": "H-001",
            "version": 1,
            "sources": ["t-builds"],
            "items": {"iphone_access": {"allowed_values": ["confirmed"]}},
            "people_who_count": ["u-mgr"],
        }
        result = lint(vague_block)
        self.lint_errors = result["errors"]
        self._draft_block = {**vague_block, "status": "draft", "goal": ""}
        self.moment_summary = f"Lint rejected: {len(self.lint_errors)} error(s) found."

    def _moment_2(self) -> None:
        self.moment_title = "Blocked source"
        block_private = {**self._block_v1, "sources": ["t-private"]}
        result = process_message_safe(
            block_private, self._history_v1, fetch_messages)
        self._history_v1 = result["new_history"]
        self._display_v1_history = self._history_v1
        self.moment_summary = "BLOCKED: t-private cannot be read by this watcher."

    def _moment_3(self) -> None:
        self.moment_title = "Duplicate skipped"
        self._history_v1 = []
        r1 = process_message(self._block_v1, self._history_v1, _MESSAGES["m-009"],
                             classify_fn=classify_message)
        self._history_v1 = r1["new_history"]
        r2 = process_message(self._block_v1, self._history_v1, _MESSAGES["m-009b"],
                             classify_fn=classify_message)
        self._history_v1 = r2["new_history"]
        self._display_v1_history = self._history_v1
        self.evidence_message_ids = ["m-009", "m-009b"]
        self.moment_summary = (
            f"m-009 fired {len(r1['alerts'])} alert(s); "
            f"m-009b fired {len(r2['alerts'])} (duplicate skipped)."
        )

    def _moment_4(self) -> None:
        self.moment_title = "Claimed done — no proof"
        # Extend people_who_count so u-dev's claimed_done message is processed
        extended_block = {**self._block_v1,
                          "people_who_count": list(self._block_v1.get("people_who_count", [])) + ["u-dev", "u-lead"]}
        r = process_message(extended_block, self._history_v1, _MESSAGES["m-005"],
                            classify_fn=classify_message)
        self._history_v1 = r["new_history"]
        self._display_v1_history = self._history_v1
        self.evidence_message_ids = ["m-005"]
        self.moment_summary = "claimed_done stored — block is not done, watcher still running."

    def _moment_5(self) -> None:
        self.moment_title = "Edited block awaiting approval"
        self._show_v2 = True
        self._display_v1_history = self._history_v1
        self.moment_summary = "v1 is live; v2 is awaiting approval."

    def _moment_6(self) -> None:
        self.moment_title = "Missed check — red timestamp"
        backdated = list(self._history_v1) + [{
            "event": "observation",
            "block_version": 1,
            "item": "android_access",
            "value": "unknown",
            "quote": "No update yet",
            "author_id": "u-dev",
            "message_id": "m-backdated",
            "checked_at": "2020-01-01T00:00:00Z",
        }]
        self._display_v1_history = backdated
        self.moment_summary = "Last-checked timestamp is overdue — Hawk has gone silent."

    def _moment_7(self) -> None:
        self.moment_title = "Real completion"
        history_final: list[dict] = []
        r_iphone = process_message(self._block_v1, history_final, _MESSAGES["m-009"],
                                   classify_fn=classify_message)
        history_final = r_iphone["new_history"]
        r_android = process_message(self._block_v1, history_final, _MESSAGES["m-010"],
                                    classify_fn=classify_message)
        history_final = r_android["new_history"]
        if r_android.get("block_stopped"):
            self._v1_status_override = "stopped"
        self._history_v1 = history_final
        self._display_v1_history = history_final
        self.done = True
        self.evidence_message_ids = ["m-009", "m-010"]
        self.moment_summary = "Both apps confirmed — watcher stopped."

    # ── state serialisation ────────────────────────────────────────────────────

    def get_state(self) -> dict:
        blocks: list[dict] = []

        if self._draft_block is not None:
            blocks.append({
                "id": self._draft_block.get("id", "H-001"),
                "version": self._draft_block.get("version", 1),
                "status": "draft",
                "goal": self._draft_block.get("goal", ""),
                "items": {},
                "last_checked": None,
                "last_checked_overdue": False,
                "blocked_sources": [],
            })
        elif self.moment >= 2:
            blocks.append(_shape_block(
                self._block_v1,
                self._display_v1_history,
                status_override=self._v1_status_override,
            ))

        if self._show_v2 and self.moment >= 5:
            blocks.append(_shape_block(self._block_v2, self._history_v2))

        return {
            "moment": self.moment,
            "moment_title": self.moment_title,
            "moment_summary": self.moment_summary,
            "blocks": blocks,
            "evidence_messages": _shape_evidence(self.evidence_message_ids),
            "evidence_message_ids": list(self.evidence_message_ids),
            "all_messages": _ALL_MESSAGES,
            "lint_errors": self.lint_errors,
            "done": self.done,
        }


_machine = DemoStateMachine()

# ── FastAPI app ────────────────────────────────────────────────────────────────

app = FastAPI(title="Hawk Demo Server")


@app.get("/state")
async def get_state() -> dict:
    return _machine.get_state()


@app.post("/next")
async def next_moment() -> dict:
    _machine.advance()
    state = _machine.get_state()
    _broadcast(state)
    return state


@app.post("/restart")
async def restart() -> dict:
    _machine.reset()
    state = _machine.get_state()
    _broadcast(state)
    return state


@app.get("/stream")
async def stream() -> StreamingResponse:
    q: asyncio.Queue = asyncio.Queue(maxsize=10)
    _subscribers.append(q)

    async def event_generator() -> AsyncGenerator[str, None]:
        try:
            yield f"data: {json.dumps(_machine.get_state())}\n\n"
            while True:
                try:
                    state = await asyncio.wait_for(q.get(), timeout=15.0)
                    yield f"data: {json.dumps(state)}\n\n"
                except TimeoutError:
                    yield ": keepalive\n\n"
        finally:
            if q in _subscribers:
                _subscribers.remove(q)

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


# ── /fixture — static multi-block showcase (no step-through) ──────────────────

_FIXTURE_BLOCKS_WITH_HISTORY: list[tuple[dict, list[dict]]] = [
    # 1. Needs Attention — blocked source
    (
        {
            "id": "H-002", "version": 1, "status": "live",
            "goal": "Alert me when the staging deploy pipeline is green",
            "items": {
                "build_status": {"label": "Build status", "allowed_values": ["unknown", "passing", "failing"]},
                "deploy_status": {"label": "Deploy status", "allowed_values": ["unknown", "pending", "done"]},
                "smoke_tests": {"label": "Smoke tests", "allowed_values": ["unknown", "passing", "failing"]},
                "rollback_ready": {"label": "Rollback ready", "allowed_values": ["unknown", "confirmed"]},
            },
            "check_interval_minutes": 30,
        },
        [{"event": "blocked", "source": "t-ci-private", "block_version": 1}],
    ),
    # 2. Needs Attention — awaiting approval (in_review)
    (
        {
            "id": "H-003", "version": 2, "status": "in_review",
            "goal": "Notify me when the design handoff doc is signed off",
            "items": {
                "figma_link": {"label": "Figma link shared", "allowed_values": ["unknown", "shared", "confirmed"]},
                "pm_sign_off": {"label": "PM sign-off", "allowed_values": ["unknown", "pending", "confirmed"]},
                "eng_review": {"label": "Eng review done", "allowed_values": ["unknown", "confirmed"]},
                "assets_exported": {"label": "Assets exported", "allowed_values": ["unknown", "confirmed"]},
            },
            "check_interval_minutes": 60,
        },
        [],
    ),
    # 3. Needs Attention — claimed done but no proof
    (
        {
            "id": "H-004", "version": 1, "status": "live",
            "goal": "Tell me when the security audit report is published",
            "items": {
                "report_link": {"label": "Report link", "allowed_values": ["unknown", "claimed_done", "confirmed"]},
                "findings_reviewed": {"label": "Findings reviewed", "allowed_values": ["unknown", "confirmed"]},
                "sign_off": {"label": "CISO sign-off", "allowed_values": ["unknown", "confirmed"]},
            },
            "check_interval_minutes": 120,
        },
        [
            {
                "event": "observation", "block_version": 1, "item": "report_link",
                "value": "claimed_done", "quote": "I already sent it last week",
                "author_id": "u-dev", "message_id": "m-fixture-1",
                "checked_at": "2026-11-29T14:00:00Z",
            }
        ],
    ),
    # 4. Watching — healthy, items partially known
    (
        {
            "id": "H-005", "version": 1, "status": "live",
            "goal": "Track when the new API keys are rotated in prod",
            "items": {
                "staging_rotated": {"label": "Staging rotated", "allowed_values": ["unknown", "done"]},
                "prod_rotated": {"label": "Prod rotated", "allowed_values": ["unknown", "done"]},
                "secrets_manager_updated": {"label": "Secrets manager updated", "allowed_values": ["unknown", "done"]},
                "old_keys_revoked": {"label": "Old keys revoked", "allowed_values": ["unknown", "done"]},
            },
            "check_interval_minutes": 60,
        },
        [
            {
                "event": "observation", "block_version": 1, "item": "staging_rotated",
                "value": "done", "quote": "Staging keys rotated ✓",
                "author_id": "u-lead", "message_id": "m-fixture-2",
                "checked_at": "2026-11-30T08:00:00Z",
            }
        ],
    ),
    # 5. Watching — no history yet, freshly created
    (
        {
            "id": "H-006", "version": 1, "status": "live",
            "goal": "Let me know when QA signs off on the checkout flow",
            "items": {
                "qa_sign_off": {"label": "QA sign-off", "allowed_values": ["unknown", "in_progress", "confirmed"]},
                "regression_pass": {"label": "Regression pass", "allowed_values": ["unknown", "confirmed"]},
                "perf_check": {"label": "Perf check", "allowed_values": ["unknown", "confirmed"]},
                "accessibility_check": {"label": "Accessibility check", "allowed_values": ["unknown", "confirmed"]},
            },
            "check_interval_minutes": 60,
        },
        [],
    ),
    # 6. Stopped — all conditions met
    (
        {
            "id": "H-001", "version": 1, "status": "stopped",
            "goal": "Tell me when I can test both of our mobile apps",
            "items": {
                "iphone_access": {"label": "iPhone access", "allowed_values": ["unknown", "confirmed"]},
                "android_access": {"label": "Android access", "allowed_values": ["unknown", "confirmed"]},
                "test_account_ready": {"label": "Test account ready", "allowed_values": ["unknown", "confirmed"]},
            },
            "check_interval_minutes": 60,
        },
        [
            {
                "event": "observation", "block_version": 1, "item": "iphone_access",
                "value": "confirmed", "quote": "TestFlight invite sent — you're in",
                "author_id": "u-mgr", "message_id": "m-009",
                "checked_at": "2026-11-28T10:00:00Z",
            },
            {
                "event": "observation", "block_version": 1, "item": "android_access",
                "value": "confirmed", "quote": "Firebase link is live, go ahead",
                "author_id": "u-mgr", "message_id": "m-010",
                "checked_at": "2026-11-28T10:05:00Z",
            },
            {
                "event": "observation", "block_version": 1, "item": "test_account_ready",
                "value": "confirmed", "quote": "Shared test creds in 1Password vault",
                "author_id": "u-lead", "message_id": "m-fixture-3",
                "checked_at": "2026-11-28T10:10:00Z",
            },
        ],
    ),
]


@app.get("/fixture", response_class=HTMLResponse)
async def fixture_showcase() -> HTMLResponse:
    from src.hawk.screen import render_screen
    html = render_screen(_FIXTURE_BLOCKS_WITH_HISTORY)
    # Remove the auto-refresh meta tag — this is a static showcase
    html = html.replace('<meta http-equiv="refresh" content="3">\n', "")
    return HTMLResponse(html)


# ── production static file serving ────────────────────────────────────────────
# Mount frontend/dist when present; skip gracefully in dev (Vite dev server proxies).

_DIST = Path(__file__).parent / "frontend" / "dist"
if _DIST.exists():
    app.mount("/assets", StaticFiles(directory=_DIST / "assets"), name="assets")

    _index = _DIST / "index.html"

    @app.get("/{full_path:path}")
    async def serve_spa(_full_path: str = "") -> FileResponse:
        return FileResponse(_index)
