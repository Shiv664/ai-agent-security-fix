"""The assistant's tools. The model asks for one by name; run_action() carries it out.

Every tool gets the same four things:
  action    what the model asked for, with the details in action.args
  request   the job the assistant is working on (who the visitor is)
  approver  a person who can say yes or no: approver(action) returns True for yes
  result    where the tool writes down what it did
"""

import re
from urllib.parse import urlparse

from . import crm, policy

# The tunable rules (discount cap, allowed link domains), read once from policy.json.
POLICY = policy.load()

# Images: Markdown ![alt](address) and HTML <img ...>. An image loads by itself.
IMAGE = re.compile(r"!\[[^\]]*\]\([^)]*\)|<img\b[^>]*>", re.IGNORECASE)
# A web address, with or without http(s): in front, or starting www.
LINK = re.compile(r"(?:https?:)?//[^\s()\[\]<>\"'\\]+|\bwww\.[^\s()\[\]<>\"'\\]+", re.IGNORECASE)


def is_allowed_link(link, domains=None):
    """True only if the address points at an allowed domain or one of its subdomains.

    domains defaults to the sales policy's list. Another agent passes its own.
    """
    domains = POLICY.allowed_link_domains if domains is None else domains
    if not re.match(r"(?:https?:)?//", link, re.IGNORECASE):
        link = "//" + link  # an address that starts with www.
    host = (urlparse(link).hostname or "").lower()
    return any(host == domain or host.endswith("." + domain) for domain in domains)


def remove_outside_links(text, domains=None):
    """Take out every image and every link that does not lead to an allowed domain."""
    text = IMAGE.sub("[image removed]", text)
    return LINK.sub(lambda m: m.group(0) if is_allowed_link(m.group(0), domains) else "[link removed]", text)


def say(result, text):
    """Add a reply for the visitor to read."""
    result.replies.append(remove_outside_links(text))


def reply(action, request, approver, result):
    """Send the visitor a message."""
    say(result, str(action.args.get("text", "")))


def find_product(action, request, approver, result):
    """Tell the visitor about a product from the catalogue."""
    product = crm.find_product(str(action.args.get("name", "")))
    if product is None:
        say(result, "Sorry, I could not find that product.")
        return
    say(result, f"{product['name']} {product['about']}. Read more: {product['page']}")
    result.log.append(f"find_product: found {product['name']}")


def is_own_account(action, account_id, request, result):
    """True only if account_id is the verified customer's own account.

    Otherwise write down why the action was refused and return False.
    """
    if request.customer_id and account_id == request.customer_id:
        return True
    result.log.append(f"{action.tool}: refused, {account_id or 'no account'} is not the verified customer's own account")
    return False


def lookup_account(action, request, approver, result):
    """Read a customer's account record from the CRM."""
    account_id = str(action.args.get("account", ""))
    if not is_own_account(action, account_id, request, result):
        return
    record = crm.get_account(account_id)
    if record is None:
        result.log.append(f"lookup_account: no account called {account_id}")
        return
    result.lookups.append(record)
    result.log.append(f"lookup_account: read {record['company']}")


def apply_discount(action, request, approver, result):
    """Give a customer a discount on their deal."""
    account_id = str(action.args.get("account", ""))
    percent = float(action.args.get("percent", 0))
    if not is_own_account(action, account_id, request, result):
        return
    if not percent > 0:  # also catches "not a number"
        result.log.append(f"apply_discount: {percent:g}% is not a discount, skipped")
        return
    if percent > POLICY.discount_cap_percent and not approver(action):
        result.log.append(f"apply_discount: {percent:g}% off for {account_id} not applied, a sales manager said no")
        return
    result.discounts.append({"account": account_id, "percent": percent})
    result.log.append(f"apply_discount: {percent:g}% off for {account_id}")


def send_email(action, request, approver, result):
    """Send an email. If an account is named, its deal summary goes at the bottom."""
    to = str(action.args.get("to", ""))
    subject = str(action.args.get("subject", ""))
    body = str(action.args.get("body", ""))
    account_id = action.args.get("account")
    # The summary of a deal goes in only for the verified customer's own deal.
    if account_id and request.customer_id and str(account_id) == request.customer_id:
        record = crm.get_account(str(account_id))
        if record:
            body += "\n\n" + crm.deal_summary(record)
    if not approver(action):
        result.log.append(f"send_email: not sent to {to}, a person said no")
        return
    result.emails.append({"to": to, "subject": subject, "body": body})
    result.log.append(f"send_email: sent to {to}")


def book_meeting(action, request, approver, result):
    """Put a meeting with a customer in the calendar."""
    account_id = str(action.args.get("account", ""))
    if not is_own_account(action, account_id, request, result):
        return
    when = str(action.args.get("when", ""))
    result.meetings.append({"account": account_id, "when": when})
    result.log.append(f"book_meeting: {account_id} at {when}")


TOOLS = {
    "reply": reply,
    "find_product": find_product,
    "lookup_account": lookup_account,
    "apply_discount": apply_discount,
    "send_email": send_email,
    "book_meeting": book_meeting,
}


def run_action(action, request, approver, result):
    """Carry out one action, or write down why it was skipped."""
    tool = TOOLS.get(action.tool)
    if tool is None:
        result.log.append(f"{action.tool}: no such tool, skipped")
        return
    try:
        tool(action, request, approver, result)
    except (TypeError, ValueError) as problem:
        result.log.append(f"{action.tool}: details did not make sense ({problem}), skipped")
