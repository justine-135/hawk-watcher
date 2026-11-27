"""Keystroke-driven walkthrough of all 7 Hawk demo moments."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "src"))

import json

from hawk.block import lint
from hawk.reader import SourceBlocked, fetch_messages
from hawk.ai_step import classify_message
from hawk.runner import process_message, process_message_safe
from hawk.screen import render_screen

DATA = Path(__file__).parent / "data"


def _load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _pause(label: str) -> None:
    input(f"\n[Press Enter to continue -> {label}]")


def _print_header(n: int, title: str) -> None:
    print(f"\n{'='*60}")
    print(f"  Moment {n}: {title}")
    print(f"{'='*60}")


def _refresh(blocks_with_history):
    render_screen(blocks_with_history)
    print("  -> screen.html refreshed")


def main():
    print("\nHawk Demo — 7 Moments")
    print("Open output/screen.html in your browser. It auto-refreshes every 3s.")

    # Reset screen to blank state before demo starts
    _refresh([])

    # ── Moment 1: vague request rejected ──────────────────────────────────────
    _pause("Moment 1 — vague request rejected")
    _print_header(1, "Vague request rejected")

    vague_block = {
        "id": "H-001",
        "version": 1,
        "sources": ["t-builds"],
        "items": {"iphone_access": {"allowed_values": ["confirmed"]}},
        "people_who_count": ["u-mgr"],
        # missing: goal, expires_on, done_when
    }
    result = lint(vague_block)
    if result["ok"]:
        print("  UNEXPECTED: lint passed")
    else:
        print("  Lint rejected the block. Errors found:")
        for err in result["errors"]:
            print(f"    • {err}")
    print("  Moment 1: vague request rejected — lint caught the errors")

    # Load real block and start with blank history
    block_v1 = _load(DATA / "H-001-v1.json")
    history: list[dict] = []

    # ── Moment 2: blocked source ───────────────────────────────────────────────
    _pause("Moment 2 — blocked source")
    _print_header(2, "Blocked source")

    block_with_private = {**block_v1, "sources": ["t-private"]}
    result2 = process_message_safe(block_with_private, history, fetch_messages)
    history = result2["new_history"]

    blocked_obs = [o for o in result2["observations"] if o.get("event") == "blocked"]
    for obs in blocked_obs:
        print(f"  Source BLOCKED: {obs['source']}")

    _refresh([(block_v1, history)])
    print("  Moment 2: blocked source detected — card shows BLOCKED on screen")

    # ── Moment 3: duplicate skipped ────────────────────────────────────────────
    _pause("Moment 3 — duplicate skipped")
    _print_header(3, "Duplicate skipped")

    # m-009: manager confirms iPhone — fires alert
    # m-009b: same confirmation in different words — duplicate, no new alert
    messages = _load(DATA / "messages.json")
    msg_map = {m["id"]: m for m in messages}

    r_first = process_message(block_v1, history, msg_map["m-009"], classify_fn=classify_message)
    history = r_first["new_history"]
    print(f"  First message (m-009): {len(r_first['alerts'])} alert(s) fired")

    r_dup = process_message(block_v1, history, msg_map["m-009b"], classify_fn=classify_message)
    history = r_dup["new_history"]
    print(f"  Second message (m-009b, different words): {len(r_dup['alerts'])} alert(s) fired")

    _refresh([(block_v1, history)])
    print("  Moment 3: duplicate skipped — no alert fired for second message")

    # ── Moment 4: claimed-not-done ─────────────────────────────────────────────
    _pause("Moment 4 — claimed done with no proof")
    _print_header(4, "Claimed done — no proof")

    r_claim = process_message(block_v1, history, msg_map["m-005"], classify_fn=classify_message)
    history = r_claim["new_history"]
    for obs in r_claim["observations"]:
        print(f"  Observation: item={obs['item']}, value={obs['value']}")
    print(f"  Block status: {block_v1['status']} (should still be live)")

    _refresh([(block_v1, history)])
    print("  Moment 4: claimed_done stored, watcher still running")

    # ── Moment 5: edited block waiting for approval ───────────────────────────
    _pause("Moment 5 — edited block awaiting approval")
    _print_header(5, "Edited block waiting for approval")

    block_v2 = _load(DATA / "H-001-v2.json")
    history_v2: list[dict] = []

    _refresh([(block_v1, history), (block_v2, history_v2)])
    print("  Moment 5: two version cards on screen — v1 live, v2 awaiting approval")

    # ── Moment 6: missed check (red timestamp) ────────────────────────────────
    _pause("Moment 6 — missed check / overdue timestamp")
    _print_header(6, "Missed check — red timestamp")

    # Backdate last_checked in the history to trigger the red state
    backdated_history = list(history)
    backdated_history.append({
        "event": "observation",
        "block_version": 1,
        "item": "android_access",
        "value": "unknown",
        "quote": "No update yet",
        "author_id": "u-dev",
        "message_id": "m-backdated",
        "checked_at": "2020-01-01T00:00:00Z",  # very old
    })

    _refresh([(block_v1, backdated_history), (block_v2, history_v2)])
    print("  Moment 6: last-checked time is red — Hawk has gone silent")

    # ── Moment 7: real completion ─────────────────────────────────────────────
    _pause("Moment 7 — real completion")
    _print_header(7, "Real completion")

    # Reset history to clean state for the final act
    history_final: list[dict] = []

    r_iphone = process_message(block_v1, history_final, msg_map["m-009"], classify_fn=classify_message)
    history_final = r_iphone["new_history"]
    print(f"  m-009 (manager confirms iPhone): value={r_iphone['observations'][0]['value'] if r_iphone['observations'] else 'none'}")

    r_android = process_message(block_v1, history_final, msg_map["m-010"], classify_fn=classify_message)
    history_final = r_android["new_history"]
    print(f"  m-010 (manager confirms Android): value={r_android['observations'][0]['value'] if r_android['observations'] else 'none'}")

    # block_stopped is returned in the result — no mutation of block_v1 needed
    if r_android.get("block_stopped"):
        block_v1 = {**block_v1, "status": "stopped"}
    print(f"  Block status: {block_v1['status']}")

    _refresh([(block_v1, history_final), (block_v2, history_v2)])
    print("  Moment 7: both apps confirmed — watcher stopped, card moved to Stopped")

    print("\n" + "="*60)
    print("  Demo complete. All 7 moments walked through.")
    print("="*60)


if __name__ == "__main__":
    main()
