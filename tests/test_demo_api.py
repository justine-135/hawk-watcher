"""Integration tests for the Hawk demo API — advances all 7 Moments via POST /next."""

import pytest
from fastapi.testclient import TestClient

from server import app

client = TestClient(app)


def _reset() -> dict:
    r = client.post("/restart")
    assert r.status_code == 200
    return r.json()


def _next() -> dict:
    r = client.post("/next")
    assert r.status_code == 200
    return r.json()


def _state() -> dict:
    r = client.get("/state")
    assert r.status_code == 200
    return r.json()


# ── Moment 0: initial state ────────────────────────────────────────────────────

def test_initial_state():
    _reset()
    state = _state()
    assert state["moment"] == 0
    assert state["lint_errors"] == []
    assert state["done"] is False


# ── Moment 1: vague request rejected ──────────────────────────────────────────

def test_moment_1_lint_errors_and_draft_status():
    _reset()
    state = _next()
    assert state["moment"] == 1
    assert len(state["lint_errors"]) > 0
    assert len(state["blocks"]) > 0
    assert state["blocks"][0]["status"] == "draft"


# ── Moment 2: blocked source ───────────────────────────────────────────────────

def test_moment_2_blocked_observation_and_summary():
    _reset()
    _next()  # M1
    state = _next()  # M2
    assert state["moment"] == 2
    assert "BLOCKED" in state["moment_summary"]
    assert len(state["blocks"]) > 0
    assert len(state["blocks"][0]["blocked_sources"]) > 0


# ── Moment 3: duplicate skipped ───────────────────────────────────────────────

def test_moment_3_item_states_unchanged_from_moment_2():
    _reset()
    _next()  # M1
    _next()  # M2
    state_m2 = _state()
    state_m3 = _next()  # M3
    assert state_m3["moment"] == 3
    # iphone_access was updated in M3 (m-009 confirmed) but android_access stays from M2
    # The key assertion: no new blocked_sources added in M3
    assert state_m3["blocks"][0]["blocked_sources"] == state_m2["blocks"][0]["blocked_sources"]


# ── Moment 4: claimed done with no proof ──────────────────────────────────────

def test_moment_4_claimed_done_block_not_stopped():
    _reset()
    _next()  # M1
    _next()  # M2
    _next()  # M3
    state = _next()  # M4
    assert state["moment"] == 4
    item_values = [v["value"] for v in state["blocks"][0]["items"].values()]
    assert "claimed_done" in item_values
    assert state["blocks"][0]["status"] != "stopped"


# ── Moment 5: two versions on screen ──────────────────────────────────────────

def test_moment_5_two_blocks_live_and_in_review():
    _reset()
    _next()  # M1
    _next()  # M2
    _next()  # M3
    _next()  # M4
    state = _next()  # M5
    assert state["moment"] == 5
    assert len(state["blocks"]) == 2
    statuses = {b["status"] for b in state["blocks"]}
    assert "live" in statuses
    assert "in_review" in statuses


# ── Moment 6: overdue timestamp ───────────────────────────────────────────────

def test_moment_6_last_checked_overdue():
    _reset()
    for _ in range(5):
        _next()  # M1-M5
    state = _next()  # M6
    assert state["moment"] == 6
    assert state["blocks"][0]["last_checked_overdue"] is True


# ── Moment 7: real completion ──────────────────────────────────────────────────

def test_moment_7_both_confirmed_stopped_done():
    _reset()
    for _ in range(6):
        _next()  # M1-M6
    state = _next()  # M7
    assert state["moment"] == 7
    item_values = {k: v["value"] for k, v in state["blocks"][0]["items"].items()}
    assert item_values.get("iphone_access") == "confirmed"
    assert item_values.get("android_access") == "confirmed"
    assert state["blocks"][0]["status"] == "stopped"
    assert state["done"] is True


# ── restart resets to moment 0 ────────────────────────────────────────────────

def test_restart_resets_state():
    _reset()
    _next()
    _next()
    state = _reset()
    assert state["moment"] == 0
    assert state["blocks"] == []
    assert state["done"] is False


# ── all_messages field ────────────────────────────────────────────────────────

def test_all_messages_present_on_initial_state():
    _reset()
    state = _state()
    assert "all_messages" in state
    assert len(state["all_messages"]) == 12


def test_all_messages_sorted_chronologically():
    _reset()
    state = _state()
    timestamps = [m["timestamp"] for m in state["all_messages"]]
    assert timestamps == sorted(timestamps)


def test_all_messages_present_after_next_and_restart():
    _reset()
    _next()
    state = _next()
    assert len(state["all_messages"]) == 12
    state = _reset()
    assert len(state["all_messages"]) == 12


def test_evidence_message_ids_subset_of_all_messages():
    _reset()
    for _ in range(3):  # advance to M3 which sets evidence_message_ids
        _next()
    state = _state()
    all_ids = {m["id"] for m in state["all_messages"]}
    for eid in state["evidence_message_ids"]:
        assert eid in all_ids
