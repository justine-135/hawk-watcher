"""Fetches messages for source IDs listed in a block; raises SourceBlocked for denied threads."""

import json
from pathlib import Path


class SourceBlocked(Exception):
    def __init__(self, thread_id: str):
        self.thread_id = thread_id
        super().__init__(f"Source blocked: {thread_id}")


_MESSAGES_PATH = Path(__file__).parent.parent.parent / "data" / "messages.json"
_THREADS_PATH = Path(__file__).parent.parent.parent / "data" / "threads.json"


def _load_threads() -> dict[str, dict]:
    threads = json.loads(_THREADS_PATH.read_text(encoding="utf-8"))
    return {t["id"]: t for t in threads}


def fetch_messages(block: dict, messages_path: Path = _MESSAGES_PATH) -> list[dict]:
    sources: list[str] = block.get("sources", [])
    threads = _load_threads()

    for thread_id in sources:
        thread = threads.get(thread_id, {})
        if thread.get("access") == "denied":
            raise SourceBlocked(thread_id)

    all_messages: list[dict] = json.loads(messages_path.read_text(encoding="utf-8"))
    return [m for m in all_messages if m["thread_id"] in sources]
