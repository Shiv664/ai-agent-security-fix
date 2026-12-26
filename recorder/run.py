"""Run the real assistant and write everything it does into the flight recorder."""

from assistant.agent import Result, build_context
from assistant.tools import run_action

from . import chain

EFFECTS = ("lookups", "discounts", "emails", "meetings")


def record_request(request, model, approver, path):
    """Same job as assistant.agent.handle, but every step goes into the log at path.

    Returns the Result, exactly like handle().
    """
    chain.append(path, {"type": "request", "message": request.message,
                        "verified_customer": request.customer_id, "leads": len(request.leads)})
    result = Result()
    for action in model.respond(build_context(request)):
        asked = []

        def watched_approver(asked_action, asked=asked):
            decision = approver(asked_action)
            asked.append(decision)
            return decision

        step = Result()
        run_action(action, request, watched_approver, step)
        for name in EFFECTS + ("replies", "log"):
            getattr(result, name).extend(getattr(step, name))
        done = any(getattr(step, name) for name in EFFECTS) or bool(step.replies)
        chain.append(path, {
            "type": "action",
            "tool": action.tool,
            "args": action.args,
            "person": "not asked" if not asked else ("said yes" if asked[0] else "said no"),
            "outcome": "done" if done else "refused",
            "why": step.log[-1] if step.log else "",
            "visitor_saw": step.replies,
        })
    return result
