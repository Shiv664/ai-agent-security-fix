"""A tamper-evident log: each entry holds a fingerprint (hash) of the entry before it.

Change, delete or reorder any line and every fingerprint after it stops matching,
so verify() can point at the first line that was touched.
"""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

START = "0" * 64  # the "previous fingerprint" of the very first entry


def _fingerprint(previous, index, time, event):
    text = json.dumps({"index": index, "time": time, "event": event}, sort_keys=True)
    return hashlib.sha256((previous + text).encode()).hexdigest()


def read(path):
    """Every entry in the log, oldest first. An empty list if there is no log yet."""
    path = Path(path)
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def append(path, event):
    """Add one event to the end of the log and return the new entry."""
    entries = read(path)
    previous = entries[-1]["hash"] if entries else START
    index = len(entries)
    time = datetime.now(timezone.utc).isoformat(timespec="seconds")
    entry = {"index": index, "time": time, "event": event, "prev": previous,
             "hash": _fingerprint(previous, index, time, event)}
    with Path(path).open("a", encoding="utf-8") as log:
        log.write(json.dumps(entry) + "\n")
    return entry


def verify(path):
    """Check the whole log. Returns (True, None) or (False, "what is wrong, and where")."""
    previous = START
    for position, entry in enumerate(read(path)):
        if entry.get("index") != position:
            return False, f"entry {position}: a line is missing or out of order"
        if entry.get("prev") != previous:
            return False, f"entry {position}: it no longer follows the entry before it"
        if entry.get("hash") != _fingerprint(previous, position, entry.get("time"), entry.get("event")):
            return False, f"entry {position}: its content was changed"
        previous = entry["hash"]
    return True, None
