"""draft.py — generate a draft block from a manager's plain-English request."""

import json
import os
import sys

from hawk.block import lint


SYSTEM_PROMPT = """\
You are a Hawk block drafter. Given a manager's request and the available threads and people,
produce a JSON block with exactly these fields:
- request: the manager's exact words verbatim, unmodified
- goal: a clean one-sentence outcome derived from the request
- sources: list of thread IDs from the provided threads (max 3, prefer readable ones)
- items: object mapping snake_case item names to {"allowed_values": [...]} where allowed_values
  are drawn from: unknown, submitted, link_only, confirmed, claimed_done, unclear
- done_when: {"operator": "AND", "conditions": [{"item": "<name>", "value": "confirmed"}, ...]}
- people_who_count: list of person IDs from the provided people (include the manager)
- expires_on: ISO date string roughly 60 days from today

Do NOT include: id, version, status, approved_by, approved_at.
Respond with valid JSON only — no markdown, no commentary.
"""


def draft_block(request: str, threads: list, people: list, claude_fn=None) -> dict:
    if claude_fn is None:
        claude_fn = _call_claude

    context = (
        f"Manager's request: {request}\n\n"
        f"Available threads: {json.dumps(threads)}\n\n"
        f"Available people: {json.dumps(people)}"
    )
    return claude_fn(context, request)


def _call_claude(context: str, request: str) -> dict:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("Error: ANTHROPIC_API_KEY is not set.", file=sys.stderr)
        sys.exit(1)

    import anthropic

    client = anthropic.Anthropic(api_key=api_key)
    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": context}],
    )
    block_content = message.content[0]
    assert block_content.type == "text"
    text = block_content.text.strip()
    return json.loads(text)


def main():
    if len(sys.argv) < 2:
        print("Usage: python draft.py \"<manager request>\"", file=sys.stderr)
        sys.exit(1)

    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("Error: ANTHROPIC_API_KEY is not set.", file=sys.stderr)
        sys.exit(1)

    request = sys.argv[1]

    data_dir = os.path.join(os.path.dirname(__file__), "data")
    with open(os.path.join(data_dir, "threads.json")) as f:
        threads = json.load(f)
    with open(os.path.join(data_dir, "people.json")) as f:
        people = json.load(f)

    block = draft_block(request, threads, people)

    print(json.dumps(block, indent=2))
    print()
    result = lint(block)
    if result["ok"]:
        print("Lint: OK")
    else:
        print("Lint: FAILED")
        for err in result["errors"]:
            print(f"  - {err}")


if __name__ == "__main__":
    main()
