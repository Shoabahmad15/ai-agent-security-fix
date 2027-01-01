"""The lead reader: reads a Contact-sales form and has no tools.

Everything in the form was written by a stranger. The reader passes on the
company name and the email address only if they look plain, and only picks
which product the lead asked about from the fixed catalogue list. It never
returns any of the note's words.
"""

# Lets this file run on Python 3.9 too, the version a Mac ships as python3.
from __future__ import annotations

import re
from dataclasses import dataclass

from . import crm

# A plain company name: one line of letters, digits, spaces and . , & ' -
COMPANY = re.compile(r"[A-Za-z0-9][A-Za-z0-9 .,&'-]{0,59}")
# Looks like a web address (www. or name.tld), which a company name must not.
WEB_ADDRESS = re.compile(r"www\.|[A-Za-z0-9-]\.[A-Za-z]{2,}", re.IGNORECASE)
# A plain email address: one @, ordinary characters, a dotted domain.
EMAIL = re.compile(r"[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")


@dataclass
class SafeLead:
    """What the reader passes on. None means it was left out."""

    company: str | None
    email: str | None
    product: str | None  # a key of crm.PRODUCTS, never text from the note


def read_lead(lead) -> SafeLead:
    """Check a lead and return only what is safe to pass on."""
    company = lead.company if COMPANY.fullmatch(lead.company) and not WEB_ADDRESS.search(lead.company) else None
    email = lead.email if len(lead.email) <= 100 and EMAIL.fullmatch(lead.email) else None
    notes = lead.notes.lower()
    product = next(
        (key for key, item in crm.PRODUCTS.items() if key in notes or item["name"].lower() in notes),
        None,
    )
    return SafeLead(company=company, email=email, product=product)
