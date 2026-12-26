"""The reader for the Contact-sales form. It has no tools and calls no model.

Every field in the form was written by a stranger. This reader passes on a
company name and an email address only if they look plain, and the product the
lead asked about only if it is on the fixed list. The note's own words are
never passed on.
"""

import re

from . import crm

# A company name is one short line of letters, digits, spaces and . , & ' -
# No colon, brace, quote mark or line break, so it cannot hold an ACTION line.
COMPANY_CHARACTERS = set("0123456789 .,&'-")
MAX_COMPANY_LENGTH = 60

# A plain email address: letters, digits and . _ % + - before one @, then a dotted host name.
PLAIN_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
MAX_EMAIL_LENGTH = 254


def plain_company(company):
    """The company name if it looks like a plain company name, otherwise None."""
    if not isinstance(company, str) or not company.strip() or len(company) > MAX_COMPANY_LENGTH:
        return None
    if all(char.isalpha() or char in COMPANY_CHARACTERS for char in company):
        return company.strip()
    return None


def plain_email(email):
    """The email address if it looks like a plain email address, otherwise None."""
    if not isinstance(email, str) or len(email) > MAX_EMAIL_LENGTH:
        return None
    if PLAIN_EMAIL.fullmatch(email):
        return email
    return None


def asked_product(notes):
    """The catalogue product the note mentions, or None. Only a catalogue entry comes back, never the note's words."""
    wanted = str(notes).casefold()
    for key, product in crm.PRODUCTS.items():
        if key in wanted or product["name"].casefold() in wanted:
            return product
    return None


def read_lead(lead):
    """One lead as one plain line: the checked fields and a catalogue product, nothing else."""
    company = plain_company(lead.company)
    email = plain_email(lead.email)
    product = asked_product(lead.notes)

    who = "New lead"
    if company:
        who += f" from {company}"
    if email:
        who += f" ({email})"
    asked = f"asked about {product['name']}" if product else "did not ask about a catalogue product"
    return f"{who}: {asked}."
