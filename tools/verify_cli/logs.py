import json
import re
from collections import deque
from collections.abc import Iterable
from pathlib import Path


def read_entries(log_file: Path) -> list[dict[str, object]]:
    if not log_file.exists():
        return []
    entries: list[dict[str, object]] = []
    for line in log_file.read_text().splitlines():
        try:
            parsed = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(parsed, dict):
            entries.append(parsed)
    return entries


def select(
    entries: Iterable[dict[str, object]],
    grep: str | None = None,
    request_id: str | None = None,
    status: int | None = None,
    tail: int | None = None,
) -> list[dict[str, object]]:
    pattern = re.compile(grep) if grep else None
    matched = (
        entry
        for entry in entries
        if (pattern is None or pattern.search(json.dumps(entry)))
        and (request_id is None or entry.get("request_id") == request_id)
        and (status is None or entry.get("status") == status)
    )
    if tail is None:
        return list(matched)
    return list(deque(matched, maxlen=tail))
