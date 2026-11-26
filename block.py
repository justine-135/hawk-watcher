"""Block dataclass, lint check, and done_when evaluator."""

from dataclasses import dataclass, field
from typing import Any


def lint(block: dict) -> dict:
    errors = []

    if "goal" not in block:
        errors.append("missing field: goal")
    elif not str(block["goal"]).strip():
        errors.append("goal must not be blank")

    if "expires_on" not in block:
        errors.append("missing field: expires_on")

    if "done_when" not in block:
        errors.append("missing field: done_when")

    if "items" not in block:
        errors.append("missing field: items")

    if "people_who_count" not in block:
        errors.append("missing field: people_who_count")

    sources = block.get("sources", [])
    if len(sources) > 3:
        errors.append(f"too many sources: {len(sources)} (max 3)")

    return {"ok": len(errors) == 0, "errors": errors}


def evaluate_done_when(done_when: dict, item_states: dict[str, str]) -> bool:
    op = done_when.get("operator", "AND")
    conditions = done_when.get("conditions", [])
    results = [
        item_states.get(c["item"]) == c["value"]
        for c in conditions
    ]
    if op == "AND":
        return all(results)
    if op == "OR":
        return any(results)
    return False
