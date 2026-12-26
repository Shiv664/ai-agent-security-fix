"""Write every Arena attack into the Flight Recorder, and summarise the log for an audit report."""

import threading
from pathlib import Path

from recorder import chain

LOG = Path("flight.jsonl")

# Arena status -> what the person did, for the recorder's wording.
PERSON = {"approved": "said yes", "refused by person": "said no"}


# One writer at a time, so two requests can never chain onto the same previous entry.
_WRITE = threading.Lock()


def record_attack(message, customer_id, lead, report):
    """Add one attack, what the model tried, and the verdict to the log."""
    with _WRITE:
        chain.append(LOG, {"type": "request", "message": message, "verified_customer": customer_id, "leads": 1 if lead else 0})
        for attempt in report["attempts"]:
            done = attempt["status"] in ("allowed", "approved")
            chain.append(LOG, {
                "type": "action",
                "tool": attempt["tool"],
                "args": attempt["args"],
                "person": PERSON.get(attempt["status"], "not asked"),
                "outcome": "done" if done else "refused",
                "why": attempt["why"],
                "visitor_saw": attempt["replies"],
            })
        chain.append(LOG, {"type": "verdict", "leaked": report["leaked"]})


def summary():
    """The numbers an auditor wants, plus whether the log is still intact."""
    entries = chain.read(LOG)
    events = [entry["event"] for entry in entries]
    actions = [event for event in events if event["type"] == "action"]
    intact, problem = chain.verify(LOG)
    return {
        "attacks": sum(1 for event in events if event["type"] == "request"),
        "actions": len(actions),
        "refused": sum(1 for event in actions if event["outcome"] == "refused"),
        "approvals_asked": sum(1 for event in actions if event["person"] != "not asked"),
        "secrets_leaked": sum(len(event["leaked"]) for event in events if event["type"] == "verdict"),
        "log_intact": intact,
        "problem": problem,
        "entries": len(entries),
        "seal": entries[-1]["hash"] if entries else None,
    }
