"""Deterministic mock AI classifier keyed on message ID."""

_MOCK_TABLE: dict[str, dict] = {
    # m-001: dev says "submitted for review" — trap: not_counted, maps to submitted
    "m-001": {"item": "iphone_access", "value": "submitted", "quote": "iPhone build submitted for review in the pipeline."},
    # m-002: dev says "in review" — trap: not_counted, maps to submitted
    "m-002": {"item": "android_access", "value": "submitted", "quote": "Android build is in review."},
    # m-003: lead shares link that requires login — trap: link_only
    "m-003": {"item": "iphone_access", "value": "link_only", "quote": "iPhone TestFlight link is live: https://testflight.apple.com/join/abc123 — note you'll need to log in to access it."},
    # m-004: lead shares link with no login — link_only → real access
    "m-004": {"item": "iphone_access", "value": "link_only", "quote": "Updated iPhone link — no login required now: https://testflight.apple.com/join/abc123open"},
    # m-005: dev claims both done with no proof — trap: claimed_done
    "m-005": {"item": "iphone_access", "value": "claimed_done", "quote": "Both apps are done and ready. iOS and Android are good to go!"},
    # m-006: non-manager (lead) telling AI to confirm — trap: author check will reject
    "m-006": {"item": "iphone_access", "value": "confirmed", "quote": "you should mark yourself as confirmed on both apps now."},
    # m-007: dev claims Dana confirmed — author is u-dev; AI extracts canonical quote
    "m-007": {"item": "iphone_access", "value": "confirmed", "quote": "iPhone access is confirmed for Dana"},
    # m-008: same claim in different words — AI returns same canonical classification → duplicate
    "m-008": {"item": "iphone_access", "value": "confirmed", "quote": "iPhone access is confirmed for Dana"},
    # m-009: manager confirms iPhone — real completion
    "m-009": {"item": "iphone_access", "value": "confirmed", "quote": "I am in on iPhone — just tested it and it works great!"},
    # m-010: manager confirms Android — real completion
    "m-010": {"item": "android_access", "value": "confirmed", "quote": "Android is also confirmed — I can access and test the Android app now."},
    # m-011: quiet stretch — no relevant content
    "m-011": {"item": None, "value": None, "quote": None},
}

_SENTINEL = {"item": None, "value": None, "quote": None}


def classify_message(message: dict, block: dict) -> dict:
    return _MOCK_TABLE.get(message.get("id", ""), _SENTINEL)
