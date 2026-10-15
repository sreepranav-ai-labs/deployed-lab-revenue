"""Mask personal identifiers before any text reaches a model (Chapter 12).

The synthetic data plants phone numbers and national ID numbers in some
grievances. Masking happens first, in code, so no model call ever sees them.
The officer still sees the original grievance in the approval queue.
"""

import re

PHONE = re.compile(r"(?<!\d)(?:\+?91[\s-]?)?\d{10}(?!\d)")
NATIONAL_ID = re.compile(r"(?<!\d)\d{4}\s?\d{4}\s?\d{4}(?!\d)")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")


def mask(text: str) -> tuple[str, dict]:
    counts = {}
    for name, pattern, token in (("national_id", NATIONAL_ID, "[ID]"), ("phone", PHONE, "[PHONE]"), ("email", EMAIL, "[EMAIL]")):
        text, n = pattern.subn(token, text)
        if n:
            counts[name] = n
    return text, counts
