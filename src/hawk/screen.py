"""render_screen: generates output/screen.html from blocks_with_history."""

from datetime import datetime, timezone
from pathlib import Path

from src.hawk.block import current_item_states

_OUTPUT_DIR = Path(__file__).parent.parent.parent / "output"


def _is_overdue(last_checked: str | None, check_interval_minutes: int) -> bool:
    if not last_checked:
        return False
    try:
        checked_at = datetime.fromisoformat(last_checked.replace("Z", "+00:00"))
        now = datetime.now(timezone.utc)
        elapsed = (now - checked_at).total_seconds() / 60
        return elapsed > check_interval_minutes
    except ValueError:
        return False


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

    item_states = current_item_states(history, version)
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
        proof_html = f'<blockquote>"{quote}" &mdash; {author}</blockquote>\n'
        if link:
            proof_html += f'<a href="{link}">proof link</a>\n'

    blocked_sources = [
        obs["source"] for obs in history
        if obs.get("event") == "blocked" and obs.get("block_version") == version and obs.get("source")
    ]
    blocked_html = ""
    if blocked_sources:
        blocked_html = f'<div class="blocked">BLOCKED: {", ".join(set(blocked_sources))}</div>\n'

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
        item_states = current_item_states(history, version)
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
<title>Hawk &mdash; Status Screen</title>
<style>
:root {{
  --text-primary:   #111827;
  --text-secondary: #6b7280;
  --text-muted:     #9ca3af;
  --surface:        #ffffff;
  --surface-bg:     #f3f4f6;
  --border:         rgba(0, 0, 0, 0.07);
  --shadow-card:    0 0 0 1px rgba(0,0,0,.05), 0 1px 3px rgba(0,0,0,.08), 0 4px 12px rgba(0,0,0,.05);
}}

*, *::before, *::after {{ box-sizing: border-box; }}

body {{
  font-family: system-ui, -apple-system, sans-serif;
  font-size: 15px;
  line-height: 1.5;
  color: var(--text-primary);
  background: var(--surface-bg);
  margin: 0;
  padding: 2rem 1rem;
}}

.container {{ max-width: 640px; margin: 0 auto; }}

h1 {{
  font-size: 1.25rem;
  font-weight: 600;
  letter-spacing: -0.01em;
  margin: 0 0 1.75rem;
}}

section {{ margin-bottom: 1.75rem; }}

h2 {{
  font-size: 0.75rem;
  font-weight: 600;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--text-muted);
  margin: 0 0 0.5rem;
  padding-bottom: 0.5rem;
  border-bottom: 1px solid var(--border);
}}

.card {{
  background: var(--surface);
  border-radius: 10px;
  padding: 1rem 1.125rem;
  margin: 0.5rem 0;
  box-shadow: var(--shadow-card);
}}

.card-stopped {{ opacity: 0.6; }}
.card-live    {{ border-left: 3px solid #22c55e; }}
.card-in_review {{ border-left: 3px solid #f59e0b; }}

.card-header {{
  font-weight: 600;
  font-size: 0.9375rem;
  letter-spacing: -0.01em;
  margin-bottom: 0.25rem;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}}

.goal {{
  color: var(--text-secondary);
  font-size: 0.875rem;
  margin-bottom: 0.625rem;
}}

.item {{
  font-size: 0.875rem;
  color: var(--text-secondary);
  margin: 0.15rem 0;
}}

.item-label {{ font-weight: 500; color: var(--text-primary); }}

.badge {{
  display: inline-flex;
  align-items: center;
  padding: 0.125rem 0.5rem;
  border-radius: 999px;
  font-size: 0.7rem;
  font-weight: 500;
  letter-spacing: 0.02em;
}}

.badge-live     {{ background: #dcfce7; color: #15803d; }}
.badge-stopped  {{ background: #e0f2fe; color: #0369a1; }}
.badge-in_review {{ background: #fef3c7; color: #b45309; }}

.blocked {{
  color: #dc2626;
  font-weight: 600;
  font-size: 0.875rem;
  margin: 0.375rem 0;
}}

blockquote {{
  border-left: 2px solid var(--border);
  margin: 0.625rem 0 0;
  padding-left: 0.75rem;
  color: var(--text-secondary);
  font-size: 0.875rem;
  font-style: italic;
}}

.last-checked {{
  font-size: 0.8rem;
  color: var(--text-muted);
  margin-top: 0.625rem;
}}

section > p {{
  font-size: 0.875rem;
  color: var(--text-muted);
  margin: 0.5rem 0;
}}

</style>
</head>
<body>
<div class="container">
<h1>Hawk &mdash; Mobile App Test Access</h1>
{body}
</div>
</body>
</html>
"""

    _OUTPUT_DIR.mkdir(exist_ok=True)
    (_OUTPUT_DIR / "screen.html").write_text(html, encoding="utf-8")
    return html
