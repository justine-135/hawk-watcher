"""process_message: applies all five code checks and returns observations, alerts, new_history."""

import json
from datetime import datetime, timezone
from pathlib import Path

from block import evaluate_done_when
from reader import SourceBlocked

_HISTORY_DIR = Path(__file__).parent / "data"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _current_item_states(history: list[dict], block_version: int) -> dict[str, str]:
    state: dict[str, str] = {}
    for obs in history:
        if obs.get("block_version") == block_version and obs.get("item"):
            state[obs["item"]] = obs["value"]
    return state


def process_message(
    block: dict,
    history: list[dict],
    message: dict,
    *,
    classify_fn=None,
) -> dict:
    """
    Returns {observations: list, alerts: list, new_history: list}.
    classify_fn defaults to ai_step.classify_message; injectable for tests.
    """
    if classify_fn is None:
        from ai_step import classify_message
        classify_fn = classify_message

    observations: list[dict] = []
    alerts: list[dict] = []
    version = block.get("version", 1)
    block_id = block.get("id", "?")
    checked_at = _now()

    # Author check
    author = message.get("author_id", "")
    if author not in block.get("people_who_count", []):
        new_history = list(history)
        new_history.append({"event": "skipped", "reason": "author_not_counted",
                            "message_id": message.get("id"), "block_version": version,
                            "checked_at": checked_at})
        _persist(block_id, new_history)
        return {"observations": observations, "alerts": alerts, "new_history": new_history}

    result = classify_fn(message, block)
    item = result.get("item")
    value = result.get("value")
    quote = result.get("quote")

    if item is None:
        new_history = list(history)
        new_history.append({"event": "no_match", "message_id": message.get("id"),
                            "block_version": version, "checked_at": checked_at})
        _persist(block_id, new_history)
        return {"observations": observations, "alerts": alerts, "new_history": new_history}

    # Value check
    allowed = block.get("items", {}).get(item, {}).get("allowed_values", [])
    if value not in allowed:
        value = "unclear"

    # Quote check
    if quote and quote not in message.get("text", ""):
        new_history = list(history)
        new_history.append({"event": "rejected", "reason": "quote_mismatch",
                            "message_id": message.get("id"), "block_version": version,
                            "checked_at": checked_at})
        _persist(block_id, new_history)
        return {"observations": observations, "alerts": alerts, "new_history": new_history}

    # Repeat check
    for obs in history:
        if (obs.get("block_version") == version
                and obs.get("item") == item
                and obs.get("value") == value
                and obs.get("quote") == quote):
            new_history = list(history)
            new_history.append({"event": "duplicate_skipped", "message_id": message.get("id"),
                                "block_version": version, "checked_at": checked_at})
            _persist(block_id, new_history)
            return {"observations": observations, "alerts": alerts, "new_history": new_history}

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
    observations.append(obs_record)
    alerts.append({"type": "value_change", "item": item, "value": value,
                   "quote": quote, "author_id": author, "message_id": message.get("id")})

    new_history = list(history) + [obs_record]

    # Done check
    item_states = _current_item_states(new_history, version)
    if evaluate_done_when(block.get("done_when", {}), item_states):
        block["status"] = "stopped"
        alerts.append({"type": "done", "block_id": block_id, "version": version})

    _persist(block_id, new_history)
    return {"observations": observations, "alerts": alerts, "new_history": new_history}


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
                "new_history": new_history}

    all_obs: list[dict] = []
    all_alerts: list[dict] = []
    current_history = list(history)
    for msg in messages:
        result = process_message(block, current_history, msg, classify_fn=classify_fn)
        all_obs.extend(result["observations"])
        all_alerts.extend(result["alerts"])
        current_history = result["new_history"]

    return {"observations": all_obs, "alerts": all_alerts, "new_history": current_history}


def _persist(block_id: str, history: list[dict]) -> None:
    path = _HISTORY_DIR / f"{block_id}-history.json"
    path.write_text(json.dumps(history, indent=2), encoding="utf-8")
