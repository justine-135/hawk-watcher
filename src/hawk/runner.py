"""process_message: applies all five code checks and returns observations, alerts, new_history."""

import json
from datetime import datetime, timezone
from pathlib import Path

from src.hawk.block import evaluate_done_when, current_item_states
from src.hawk.reader import SourceBlocked

_HISTORY_DIR = Path(__file__).parent.parent.parent / "data"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _reject(history: list[dict], block_id: str, event_record: dict) -> dict:
    """Append event_record to history, persist, and return the standard empty result."""
    new_history = list(history) + [event_record]
    _persist(block_id, new_history)
    return {"observations": [], "alerts": [], "new_history": new_history}


def _contains_not_counted(text: str, not_counted: list[str]) -> bool:
    text_lower = text.lower()
    return any(phrase.lower() in text_lower for phrase in not_counted)


def process_message(
    block: dict,
    history: list[dict],
    message: dict,
    *,
    classify_fn=None,
) -> dict:
    """
    Returns {observations, alerts, new_history, block_stopped}.
    Never mutates block or history.
    classify_fn defaults to ai_step.classify_message; injectable for tests.
    """
    if classify_fn is None:
        from src.hawk.ai_step import classify_message
        classify_fn = classify_message

    version = block.get("version", 1)
    block_id = block.get("id", "?")
    checked_at = _now()

    # Author check
    author = message.get("author_id", "")
    if author not in block.get("people_who_count", []):
        return _reject(history, block_id, {"event": "skipped", "reason": "author_not_counted",
                                           "message_id": message.get("id"), "block_version": version,
                                           "checked_at": checked_at})

    result = classify_fn(message, block)
    item = result.get("item")
    value = result.get("value")
    quote = result.get("quote")

    if item is None:
        return _reject(history, block_id, {"event": "no_match", "message_id": message.get("id"),
                                           "block_version": version, "checked_at": checked_at})

    # not_counted check: block advancement to confirmed if message contains a not_counted phrase
    not_counted: list[str] = block.get("not_counted", [])
    if value == "confirmed" and _contains_not_counted(message.get("text", ""), not_counted):
        value = "submitted"

    # Value check
    allowed = block.get("items", {}).get(item, {}).get("allowed_values", [])
    if value not in allowed:
        value = "unclear"

    # Quote check
    if quote and quote not in message.get("text", ""):
        return _reject(history, block_id, {"event": "rejected", "reason": "quote_mismatch",
                                           "message_id": message.get("id"), "block_version": version,
                                           "checked_at": checked_at})

    # Repeat check
    for obs in history:
        if (obs.get("block_version") == version
                and obs.get("item") == item
                and obs.get("value") == value
                and obs.get("quote") == quote):
            return _reject(history, block_id, {"event": "duplicate_skipped",
                                               "message_id": message.get("id"),
                                               "block_version": version, "checked_at": checked_at})

    obs_record = {
        "event": "observation",
        "block_version": version,
        "message_id": message.get("id"),
        "item": item,
        "value": value,
        "quote": quote,
        "author_id": author,
        "checked_at": checked_at,
    }
    observations = [obs_record]
    alerts = [{"type": "value_change", "item": item, "value": value,
               "quote": quote, "author_id": author, "message_id": message.get("id")}]

    new_history = list(history) + [obs_record]

    # Done check — surfaces through alert, does not mutate block
    block_stopped = False
    item_states = current_item_states(new_history, version)
    if evaluate_done_when(block.get("done_when", {}), item_states):
        block_stopped = True
        alerts.append({"type": "done", "block_id": block_id, "version": version})

    _persist(block_id, new_history)
    return {"observations": observations, "alerts": alerts, "new_history": new_history,
            "block_stopped": block_stopped}


def process_message_safe(
    block: dict,
    history: list[dict],
    source_fn,
    *,
    classify_fn=None,
) -> dict:
    """Wraps process_message; handles SourceBlocked by writing a blocked observation."""
    try:
        messages = source_fn(block)
    except SourceBlocked as exc:
        version = block.get("version", 1)
        block_id = block.get("id", "?")
        obs = {"event": "blocked", "source": exc.thread_id,
               "block_version": version, "checked_at": _now()}
        new_history = list(history) + [obs]
        _persist(block_id, new_history)
        return {"observations": [obs], "alerts": [{"type": "source_blocked", "source": exc.thread_id}],
                "new_history": new_history, "block_stopped": False}

    all_obs: list[dict] = []
    all_alerts: list[dict] = []
    current_history = list(history)
    block_stopped = False
    for msg in messages:
        result = process_message(block, current_history, msg, classify_fn=classify_fn)
        all_obs.extend(result["observations"])
        all_alerts.extend(result["alerts"])
        current_history = result["new_history"]
        if result.get("block_stopped"):
            block_stopped = True

    return {"observations": all_obs, "alerts": all_alerts, "new_history": current_history,
            "block_stopped": block_stopped}


def _persist(block_id: str, history: list[dict]) -> None:
    path = _HISTORY_DIR / f"{block_id}-history.json"
    path.write_text(json.dumps(history, indent=2), encoding="utf-8")
