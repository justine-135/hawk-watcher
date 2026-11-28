"""Tests for lint(block) in block.py."""

import pytest
from hawk.block import lint


VALID_BLOCK = {
    "id": "H-001",
    "version": 1,
    "request": "Tell me when I can test both of our mobile apps",
    "goal": "Tell me when I can test both of our mobile apps",
    "sources": ["t-builds", "t-general"],
    "items": {
        "iphone_access": {"allowed_values": ["unknown", "confirmed"]},
        "android_access": {"allowed_values": ["unknown", "confirmed"]},
    },
    "people_who_count": ["u-mgr"],
    "done_when": {"operator": "AND", "conditions": []},
    "expires_on": "2027-01-01",
}


def test_valid_block_passes():
    result = lint(VALID_BLOCK)
    assert result["ok"] is True
    assert result["errors"] == []


def test_missing_expires_on():
    block = {**VALID_BLOCK}
    del block["expires_on"]
    result = lint(block)
    assert result["ok"] is False
    assert any("expires_on" in e for e in result["errors"])


def test_too_many_sources():
    block = {**VALID_BLOCK, "sources": ["a", "b", "c", "d"]}
    result = lint(block)
    assert result["ok"] is False
    assert any("sources" in e for e in result["errors"])


def test_missing_goal():
    block = {k: v for k, v in VALID_BLOCK.items() if k != "goal"}
    result = lint(block)
    assert result["ok"] is False
    assert any("goal" in e for e in result["errors"])


def test_blank_goal():
    block = {**VALID_BLOCK, "goal": "   "}
    result = lint(block)
    assert result["ok"] is False
    assert any("goal" in e for e in result["errors"])


def test_missing_done_when():
    block = {k: v for k, v in VALID_BLOCK.items() if k != "done_when"}
    result = lint(block)
    assert result["ok"] is False
    assert any("done_when" in e for e in result["errors"])


def test_missing_items():
    block = {k: v for k, v in VALID_BLOCK.items() if k != "items"}
    result = lint(block)
    assert result["ok"] is False
    assert any("items" in e for e in result["errors"])


def test_missing_people_who_count():
    block = {k: v for k, v in VALID_BLOCK.items() if k != "people_who_count"}
    result = lint(block)
    assert result["ok"] is False
    assert any("people_who_count" in e for e in result["errors"])


def test_missing_request():
    block = {k: v for k, v in VALID_BLOCK.items() if k != "request"}
    result = lint(block)
    assert result["ok"] is False
    assert any("request" in e for e in result["errors"])


def test_blank_request():
    block = {**VALID_BLOCK, "request": "   "}
    result = lint(block)
    assert result["ok"] is False
    assert any("request" in e for e in result["errors"])


def test_returns_all_errors():
    block = {"sources": ["a", "b", "c", "d"]}  # missing goal, expires_on, done_when, items, people_who_count
    result = lint(block)
    assert result["ok"] is False
    assert len(result["errors"]) >= 2
