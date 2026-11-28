"""Tests for draft_block() in draft.py."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from draft import draft_block
from hawk.block import lint

THREADS = [
    {"id": "t-builds", "name": "builds", "access": "readable"},
    {"id": "t-general", "name": "general", "access": "readable"},
    {"id": "t-private", "name": "private", "access": "denied"},
]

PEOPLE = [
    {"id": "u-mgr", "name": "Dana Reyes", "role": "manager"},
    {"id": "u-lead", "name": "Sam Okoye", "role": "dev lead"},
    {"id": "u-dev", "name": "Priya Nair", "role": "developer"},
]

MOCK_BLOCK = {
    "request": "Tell me when I can test both mobile apps",
    "goal": "Confirm access to both iPhone and Android apps for testing.",
    "sources": ["t-builds", "t-general"],
    "items": {
        "iphone_access": {"allowed_values": ["unknown", "confirmed"]},
        "android_access": {"allowed_values": ["unknown", "confirmed"]},
    },
    "done_when": {
        "operator": "AND",
        "conditions": [
            {"item": "iphone_access", "value": "confirmed"},
            {"item": "android_access", "value": "confirmed"},
        ],
    },
    "people_who_count": ["u-mgr"],
    "expires_on": "2027-01-27",
}


def _mock_claude(context: str, request: str) -> dict:
    return {**MOCK_BLOCK, "request": request}


def test_request_stored_verbatim():
    input_text = "Tell me when I can test both mobile apps"
    result = draft_block(input_text, THREADS, PEOPLE, claude_fn=_mock_claude)
    assert result["request"] == input_text


def test_goal_is_non_empty():
    result = draft_block("Tell me when I can test both mobile apps", THREADS, PEOPLE, claude_fn=_mock_claude)
    assert isinstance(result.get("goal"), str) and result["goal"].strip()


def test_all_source_ids_from_provided_threads():
    result = draft_block("Tell me when I can test both mobile apps", THREADS, PEOPLE, claude_fn=_mock_claude)
    valid_ids = {t["id"] for t in THREADS}
    for src in result.get("sources", []):
        assert src in valid_ids, f"invented source ID: {src}"


def test_all_people_ids_from_provided_people():
    result = draft_block("Tell me when I can test both mobile apps", THREADS, PEOPLE, claude_fn=_mock_claude)
    valid_ids = {p["id"] for p in PEOPLE}
    for pid in result.get("people_who_count", []):
        assert pid in valid_ids, f"invented person ID: {pid}"


def test_returned_dict_passes_lint():
    result = draft_block("Tell me when I can test both mobile apps", THREADS, PEOPLE, claude_fn=_mock_claude)
    lint_result = lint(result)
    assert lint_result["ok"] is True, f"lint errors: {lint_result['errors']}"


def test_no_admin_fields_in_output():
    result = draft_block("Tell me when I can test both mobile apps", THREADS, PEOPLE, claude_fn=_mock_claude)
    for field in ("id", "version", "status", "approved_by", "approved_at"):
        assert field not in result, f"unexpected field: {field}"
