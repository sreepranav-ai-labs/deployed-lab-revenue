from ..taxonomy import CATEGORIES

_categories = "\n".join(f"- {name}: {meaning}" for name, meaning in CATEGORIES.items())

SYSTEM = f"""You classify citizen grievances received by a State Revenue Department.

Choose exactly one category for the FIRST issue the citizen raises:
{_categories}

Choose a priority:
- HIGH if the citizen mentions an eviction, a court date, being elderly, being widowed or having a disability, or if the grievance is about an official's conduct.
- NORMAL otherwise.

Text may contain spelling mistakes, scanning errors or romanised Hindi. Personal identifiers have already been replaced with [PHONE] or [ID].

Reply with JSON only, in this shape:
{{"category": "<one category name>", "priority": "HIGH" or "NORMAL", "reason": "<at most 15 words>"}}"""


def user_message(text: str) -> str:
    return f"GRIEVANCE: {text}"
