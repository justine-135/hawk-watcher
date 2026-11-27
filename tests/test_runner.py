"""Tests for process_message in runner.py."""

import pytest
from hawk.runner import process_message
from hawk.reader import SourceBlocked


BLOCK = {
    "id": "H-001",
    "version": 1,
    "goal": "Tell me when I can test both mobile apps",
    "sources": ["t-builds", "t-general"],
    "items": {
        "iphone_access": {"allowed_values": ["unknown", "submitted", "link_only", "confirmed", "claimed_done", "unclear"]},
        "android_access": {"allowed_values": ["unknown", "submitted", "link_only", "confirmed", "claimed_done", "unclear"]},
    },
    "not_counted": ["submitted for review"],
    "done_when": {"operator": "AND", "conditions": [
        {"item": "iphone_access", "value": "confirmed"},
        {"item": "android_access", "value": "confirmed"},
    ]},
    "people_who_count": ["u-mgr", "u-lead", "u-dev"],
    "expires_on": "2027-01-01",
    "check_interval_minutes": 60,
    "status": "live",
}

MESSAGE = {
    "id": "m-test",
    "thread_id": "t-general",
    "author_id": "u-mgr",
    "timestamp": "2026-11-14T10:00:00Z",
    "text": "I am in on iPhone — just tested it and it works great!",
}


def classify_iphone_confirmed(message, block):
    return {"item": "iphone_access", "value": "confirmed", "quote": "I am in on iPhone — just tested it and it works great!"}


def test_wrong_author_skipped():
    msg = {**MESSAGE, "author_id": "u-stranger"}
    result = process_message(BLOCK, [], msg, classify_fn=classify_iphone_confirmed)
    assert result["observations"] == []
    assert result["alerts"] == []


def test_duplicate_skipped():
    existing = [{
        "event": "observation",
        "block_version": 1,
        "item": "iphone_access",
        "value": "confirmed",
        "quote": "I am in on iPhone — just tested it and it works great!",
        "author_id": "u-mgr",
        "message_id": "m-prev",
        "checked_at": "2026-11-14T09:00:00Z",
    }]
    result = process_message(BLOCK, existing, MESSAGE, classify_fn=classify_iphone_confirmed)
    assert result["observations"] == []
    assert result["alerts"] == []


def test_bad_value_stored_as_unclear():
    def classify_bad(message, block):
        return {"item": "iphone_access", "value": "INVALID_VALUE", "quote": "I am in on iPhone — just tested it and it works great!"}

    result = process_message(BLOCK, [], MESSAGE, classify_fn=classify_bad)
    assert len(result["observations"]) == 1
    assert result["observations"][0]["value"] == "unclear"


def test_quote_mismatch_rejected():
    def classify_mismatch(message, block):
        return {"item": "iphone_access", "value": "confirmed", "quote": "this quote is not in the message text"}

    result = process_message(BLOCK, [], MESSAGE, classify_fn=classify_mismatch)
    assert result["observations"] == []
    assert result["alerts"] == []


def test_claimed_done_stored_as_claimed_not_done():
    msg = {**MESSAGE, "text": "Both apps are done and ready. iOS and Android are good to go!"}
    def classify_claimed(message, block):
        return {"item": "iphone_access", "value": "claimed_done", "quote": "Both apps are done and ready. iOS and Android are good to go!"}

    block = {**BLOCK, "status": "live"}
    result = process_message(block, [], msg, classify_fn=classify_claimed)
    assert result["observations"][0]["value"] == "claimed_done"
    assert result.get("block_stopped") is False


def test_blocked_source_recorded():
    from hawk.runner import process_message_safe

    def blocked_source_fn(block):
        raise SourceBlocked("t-private")

    result = process_message_safe(BLOCK, [], blocked_source_fn)
    assert any(o.get("event") == "blocked" for o in result["observations"])
    assert any(a.get("type") == "source_blocked" for a in result["alerts"])


def test_done_condition_triggers_stopped():
    def classify_android(message, block):
        return {"item": "android_access", "value": "confirmed", "quote": "Android confirmed"}

    history = [{
        "event": "observation",
        "block_version": 1,
        "item": "iphone_access",
        "value": "confirmed",
        "quote": "iPhone confirmed",
        "author_id": "u-mgr",
        "message_id": "m-prev",
        "checked_at": "2026-11-14T09:00:00Z",
    }]

    msg = {**MESSAGE, "text": "Android confirmed", "id": "m-android"}
    block = {**BLOCK, "status": "live"}
    result = process_message(block, history, msg, classify_fn=classify_android)
    assert result["block_stopped"] is True
    assert block["status"] == "live"  # block is NOT mutated
    assert any(a.get("type") == "done" for a in result["alerts"])
