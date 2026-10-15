"""The grievance taxonomy and routing table.

Agreed with the department in discovery (docs/discovery-brief.md). Routing is a
rule, not a model decision: the model chooses a category, and this table
decides which office receives it. That keeps the part the department must be
able to audit deterministic (Chapter 7).
"""

CATEGORIES = {
    "RECORD_CORRECTION": "An error in the land record: name, extent, survey number or classification.",
    "MUTATION_PENDING": "A transfer of title after sale, gift or inheritance has not been recorded.",
    "SURVEY_BOUNDARY": "A boundary dispute or a request to measure or demarcate land.",
    "REGISTRATION_ENCUMBRANCE": "Registered documents, encumbrance certificates or registration fees.",
    "CERTIFICATE_ISSUANCE": "Delay or refusal of an income or residence certificate.",
    "OFFICER_CONDUCT": "A complaint about an official: a demand for money, absence, or misconduct.",
    "NOT_REVENUE": "Not a revenue matter, for example water supply, roads, pensions or electricity.",
}

ROUTING = {
    "RECORD_CORRECTION": "Sub-district Revenue Office",
    "MUTATION_PENDING": "Sub-district Revenue Office",
    "SURVEY_BOUNDARY": "Survey and Land Records Office",
    "REGISTRATION_ENCUMBRANCE": "Registration Office",
    "CERTIFICATE_ISSUANCE": "Sub-district Revenue Office",
    "OFFICER_CONDUCT": "District Collectorate, Vigilance Desk",
    "NOT_REVENUE": "Redirect to the responsible department",
}

PRIORITIES = ("HIGH", "NORMAL")

# Priority rules the department set in discovery. The model proposes a priority;
# these rules can only raise it, never lower it.
ALWAYS_HIGH = {"OFFICER_CONDUCT"}


def route(category: str) -> str:
    if category not in ROUTING:
        raise ValueError(f"unknown category {category!r}")
    return ROUTING[category]
