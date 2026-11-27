"""Tests for render_screen in screen.py."""

from hawk.screen import render_screen


BLOCK_LIVE = {
    "id": "H-001",
    "version": 1,
    "status": "live",
    "goal": "Tell me when I can test both mobile apps",
    "sources": ["t-builds", "t-general"],
    "items": {
        "iphone_access": {"label": "iPhone access", "allowed_values": ["unknown", "confirmed"]},
        "android_access": {"label": "Android access", "allowed_values": ["unknown", "confirmed"]},
    },
    "check_interval_minutes": 60,
}

BLOCK_STOPPED = {**BLOCK_LIVE, "version": 1, "status": "stopped"}

BLOCK_IN_REVIEW = {**BLOCK_LIVE, "version": 2, "status": "in_review"}

HISTORY_EMPTY: list = []

HISTORY_WITH_OBS = [
    {
        "event": "observation",
        "block_version": 1,
        "item": "iphone_access",
        "value": "confirmed",
        "quote": "I am in on iPhone",
        "author_id": "u-mgr",
        "message_id": "m-009",
        "checked_at": "2026-11-14T10:00:00Z",
    }
]

HISTORY_OVERDUE = [
    {
        "event": "observation",
        "block_version": 1,
        "item": "iphone_access",
        "value": "confirmed",
        "quote": "I am in on iPhone",
        "author_id": "u-mgr",
        "message_id": "m-009",
        "checked_at": "2020-01-01T00:00:00Z",  # very old → overdue
    }
]

HISTORY_BLOCKED = [
    {
        "event": "blocked",
        "source": "t-private",
        "block_version": 1,
        "checked_at": "2026-11-14T10:00:00Z",
    }
]


def test_section_headings_present():
    html = render_screen([(BLOCK_LIVE, HISTORY_EMPTY)])
    assert "Needs Attention" in html
    assert "Watching" in html
    assert "Stopped" in html


def test_stopped_block_in_stopped_section():
    html = render_screen([(BLOCK_STOPPED, HISTORY_EMPTY)])
    stopped_pos = html.index("Stopped")
    watching_pos = html.index("Watching")
    assert stopped_pos > watching_pos  # Stopped section comes after Watching


def test_in_review_block_in_needs_attention():
    html = render_screen([(BLOCK_IN_REVIEW, HISTORY_EMPTY)])
    needs_pos = html.index("Needs Attention")
    watching_pos = html.index("Watching")
    card_pos = html.index("awaiting approval")
    assert card_pos > needs_pos
    assert card_pos < watching_pos


def test_blocked_source_in_needs_attention():
    html = render_screen([(BLOCK_LIVE, HISTORY_BLOCKED)])
    assert "BLOCKED" in html


def test_card_shows_goal():
    html = render_screen([(BLOCK_LIVE, HISTORY_WITH_OBS)])
    assert "Tell me when I can test both mobile apps" in html


def test_card_shows_item_values():
    html = render_screen([(BLOCK_LIVE, HISTORY_WITH_OBS)])
    assert "confirmed" in html


def test_card_shows_quote():
    html = render_screen([(BLOCK_LIVE, HISTORY_WITH_OBS)])
    assert "I am in on iPhone" in html


def test_overdue_timestamp_is_red():
    html = render_screen([(BLOCK_LIVE, HISTORY_OVERDUE)])
    assert 'color:red' in html


def test_auto_refresh_meta_tag():
    html = render_screen([(BLOCK_LIVE, HISTORY_EMPTY)])
    assert 'http-equiv="refresh"' in html
    assert 'content="3"' in html


def test_two_versions_shown():
    html = render_screen([
        (BLOCK_LIVE, HISTORY_EMPTY),
        (BLOCK_IN_REVIEW, HISTORY_EMPTY),
    ])
    assert "v1" in html
    assert "v2" in html
    assert "awaiting approval" in html
