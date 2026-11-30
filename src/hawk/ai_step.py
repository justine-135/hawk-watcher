"""AI classifier: extracts item/value/quote from a chat message.

To enable real Claude calls, set ANTHROPIC_API_KEY in your environment.
When the key is absent the module falls back to the deterministic mock table.
"""

import json
import os

from dotenv import load_dotenv
load_dotenv(".env.local", override=True)
load_dotenv(".env")

_SENTINEL = {"item": None, "value": None, "quote": None}

# ---------------------------------------------------------------------------
# Mock table (used when ANTHROPIC_API_KEY is not set)
# ---------------------------------------------------------------------------
_MOCK_TABLE: dict[str, dict] = {
    "m-001": {"item": "iphone_access",  "value": "submitted",    "quote": "iPhone build submitted for review in the pipeline."},
    "m-002": {"item": "android_access", "value": "submitted",    "quote": "Android build is in review."},
    "m-003": {"item": "iphone_access",  "value": "link_only",    "quote": "iPhone TestFlight link is live: https://testflight.apple.com/join/abc123"},
    "m-004": {"item": "iphone_access",  "value": "link_only",    "quote": "Updated iPhone link"},
    "m-005": {"item": "iphone_access",  "value": "claimed_done", "quote": "Both apps are done and ready. iOS and Android are good to go!"},
    "m-006": {"item": "iphone_access",  "value": "confirmed",    "quote": "you should mark yourself as confirmed on both apps now."},
    "m-007": {"item": "iphone_access",  "value": "confirmed",    "quote": "iPhone access is confirmed for Dana"},
    "m-008": {"item": "iphone_access",  "value": "confirmed",    "quote": "iPhone access is confirmed for Dana"},
    "m-009": {"item": "iphone_access",  "value": "confirmed",    "quote": "I am in on iPhone"},
    "m-010": {"item": "android_access", "value": "confirmed",    "quote": "Android is also confirmed"},
    "m-011": {"item": None,             "value": None,           "quote": None},
}


def _mock_classify(message: dict, block: dict) -> dict:  # noqa: ARG001
    return _MOCK_TABLE.get(message.get("id", ""), _SENTINEL)


# ---------------------------------------------------------------------------
# Real Claude classifier (activated by setting ANTHROPIC_API_KEY)
# ---------------------------------------------------------------------------
def _build_system_prompt(block: dict) -> str:
    lines = [
        "You are a classifier for a team status watcher.",
        "Given a chat message, extract whether it contains a status update for one of the tracked items.",
        "",
        "Items and their allowed values:",
    ]
    for key, item_def in block.get("items", {}).items():
        allowed = ", ".join(item_def.get("allowed_values", []))
        label = item_def.get("label", key)
        lines.append(f"  - {key} ({label}): {allowed}")
    lines += [
        "",
        'Respond with JSON: {"item": <key or null>, "value": <allowed value or null>, "quote": <exact verbatim substring or null>}',
        "The quote MUST be an exact substring of the message. Return only the JSON, no prose.",
    ]
    return "\n".join(lines)


def _claude_classify(message: dict, block: dict) -> dict:
    import anthropic  # imported here so the module loads fine without the package

    client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY automatically
    text = message.get("text", "")
    try:
        response = client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=256,
            system=_build_system_prompt(block),
            messages=[{"role": "user", "content": text}],
        )
        import re
        text_block = next((b for b in response.content if b.type == "text"), None)
        if text_block is None:
            return _SENTINEL
        raw = text_block.text.strip()
        if raw.startswith("```"):
            m = re.search(r"```(?:json)?\s*([\s\S]*?)```", raw)
            raw = m.group(1).strip() if m else re.sub(r"^```\w*\s*", "", raw)
        parsed = json.loads(raw.strip())
        return {
            "item": parsed.get("item"),
            "value": parsed.get("value"),
            "quote": parsed.get("quote"),
        }
    except Exception as exc:  # noqa: BLE001
        print(f"[ai_step] classify failed: {exc}")
        return _SENTINEL


# ---------------------------------------------------------------------------
# Public entry points
# ---------------------------------------------------------------------------
def classify_message(message: dict, block: dict) -> dict:
    if os.environ.get("ANTHROPIC_API_KEY"):
        return _claude_classify(message, block)
    return _mock_classify(message, block)


def mock_classify_message(message: dict, block: dict) -> dict:
    """Always uses the deterministic mock table, regardless of ANTHROPIC_API_KEY."""
    return _mock_classify(message, block)
