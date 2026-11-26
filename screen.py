"""render_screen: generates output/screen.html from blocks_with_history."""

from datetime import datetime, timezone
from pathlib import Path

_OUTPUT_DIR = Path(__file__).parent / "output"


def _is_overdue(last_checked: str | None, check_interval_minutes: int) -> bool:
    if not last_checked:
        return False
    try:
        checked_at = datetime.fromisoformat(last_checked.replace("Z", "+00:00"))
        now = datetime.now(timezone.utc)
        elapsed = (now - checked_at).total_seconds() / 60
        return elapsed > check_interval_minutes
    except Exception:
        return False


def _item_state(history: list[dict], block_version: int) -> dict[str, str]:
    state: dict[str, str] = {}
    for obs in history:
        if obs.get("block_version") != block_version:
            continue
        item = obs.get("item")
        value = obs.get("value")
        if item and value:
            state[item] = value
    return state


def _last_obs(history: list[dict], block_version: int) -> dict | None:
    for obs in reversed(history):
        if obs.get("block_version") == block_version and obs.get("item"):
            return obs
    return None


def _card(block: dict, history: list[dict]) -> str:
    bid = block.get("id", "?")
    version = block.get("version", "?")
    status = block.get("status", "unknown")
    goal = block.get("goal", "")
    interval = block.get("check_interval_minutes", 60)
    last_checked = None
    for obs in reversed(history):
        if obs.get("block_version") == version:
            last_checked = obs.get("checked_at")
            break

    overdue = _is_overdue(last_checked, interval)
    ts_style = ' style="color:red;font-weight:bold"' if overdue else ""
    ts_label = last_checked or "never"

    item_states = _item_state(history, version)
    items_html = ""
    for item_key, item_def in block.get("items", {}).items():
        label = item_def.get("label", item_key)
        val = item_states.get(item_key, "unknown")
        items_html += f'<div class="item"><span class="item-label">{label}:</span> <span class="item-val">{val}</span></div>\n'

    last = _last_obs(history, version)
    proof_html = ""
    if last:
        quote = last.get("quote", "")
        author = last.get("author_id", "")
        link = last.get("link", "")
        proof_html = f'<blockquote>"{quote}" — {author}</blockquote>\n'
        if link:
            proof_html += f'<a href="{link}">proof link</a>\n'

    blocked_sources = [obs.get("source") for obs in history if obs.get("event") == "blocked" and obs.get("block_version") == version]
    blocked_html = ""
    if blocked_sources:
        blocked_html = f'<div class="blocked">BLOCKED: {", ".join(set(s for s in blocked_sources if s))}</div>\n'

    status_badge = f'<span class="badge badge-{status}">{status}</span>'
    if status == "in_review":
        status_badge = '<span class="badge badge-in_review">awaiting approval</span>'

    return f"""<div class="card card-{status}">
  <div class="card-header">{bid} v{version} {status_badge}</div>
  <div class="goal">{goal}</div>
  {items_html}
  {blocked_html}
  {proof_html}
  <div class="last-checked"{ts_style}>Last checked: {ts_label}</div>
</div>
"""


def render_screen(blocks_with_history: list[tuple[dict, list[dict]]]) -> str:
    needs_attention = []
    watching = []
    stopped = []

    for block, history in blocks_with_history:
        status = block.get("status", "unknown")
        version = block.get("version", 1)
        item_states = _item_state(history, version)
        blocked = any(o.get("event") == "blocked" and o.get("block_version") == version for o in history)
        claimed = any(v == "claimed_done" for v in item_states.values())

        if status == "stopped":
            stopped.append(_card(block, history))
        elif status == "in_review":
            needs_attention.append(_card(block, history))
        elif blocked or claimed:
            needs_attention.append(_card(block, history))
        else:
            watching.append(_card(block, history))

    def section(title: str, cards: list[str]) -> str:
        inner = "\n".join(cards) if cards else "<p>None</p>"
        return f'<section>\n<h2>{title}</h2>\n{inner}\n</section>\n'

    body = (
        section("Needs Attention", needs_attention)
        + section("Watching", watching)
        + section("Stopped", stopped)
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta http-equiv="refresh" content="3">
<title>Hawk — Status Screen</title>
<style>
body {{ font-family: sans-serif; margin: 2rem; background: #f5f5f5; }}
h2 {{ border-bottom: 2px solid #333; padding-bottom: .25rem; }}
.card {{ background: white; border-radius: 6px; padding: 1rem; margin: .75rem 0; box-shadow: 0 1px 3px rgba(0,0,0,.15); }}
.card-stopped {{ opacity: .7; }}
.card-in_review {{ border-left: 4px solid #f0a500; }}
.card-header {{ font-weight: bold; font-size: 1.1rem; margin-bottom: .5rem; }}
.goal {{ color: #555; margin-bottom: .5rem; }}
.item {{ margin: .2rem 0; }}
.item-label {{ font-weight: bold; }}
.badge {{ padding: .15rem .4rem; border-radius: 3px; font-size: .8rem; margin-left: .5rem; }}
.badge-live {{ background: #d4edda; color: #155724; }}
.badge-stopped {{ background: #d1ecf1; color: #0c5460; }}
.badge-in_review {{ background: #fff3cd; color: #856404; }}
.blocked {{ color: #c00; font-weight: bold; margin: .3rem 0; }}
blockquote {{ border-left: 3px solid #ccc; margin: .5rem 0; padding-left: .75rem; color: #444; font-style: italic; }}
.last-checked {{ font-size: .85rem; color: #888; margin-top: .5rem; }}
</style>
</head>
<body>
<h1>Hawk — Mobile App Test Access</h1>
{body}
</body>
</html>
"""

    _OUTPUT_DIR.mkdir(exist_ok=True)
    (_OUTPUT_DIR / "screen.html").write_text(html, encoding="utf-8")
    return html
