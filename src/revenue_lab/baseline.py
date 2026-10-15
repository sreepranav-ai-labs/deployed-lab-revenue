"""A keyword baseline, used two ways.

1. As the "before" in the evaluation (Chapter 13): any model must beat what a
   few lines of rules already achieve, or it is not worth its cost.
2. As the mock model in tests and CI, so the pipeline runs anywhere without a
   GPU or an API key. It answers in the same JSON shape a real model must.
"""

import json
import re

RULES = [
    ("OFFICER_CONDUCT", r"asked me for money|pay extra|rudely|never present|bribe"),
    ("NOT_REVENUE", r"water supply|drinking water|road|pension|street light|electricity"),
    ("REGISTRATION_ENCUMBRANCE", r"encumbrance|registration fee|registered document|mortgage"),
    ("CERTIFICATE_ISSUANCE", r"income certificate|residence certificate"),
    ("SURVEY_BOUNDARY", r"boundary|demarcation|surveyor|survey team|measure"),
    ("MUTATION_PENDING", r"mutation|title transfer|legal heir|transferred to my name"),
    ("RECORD_CORRECTION", r"wrong|correct|classified|spelt"),
]
HIGH = r"eviction|court|years old|widow|disability"


def classify(text: str) -> dict:
    lowered = text.lower()
    category = next((c for c, pattern in RULES if re.search(pattern, lowered)), "RECORD_CORRECTION")
    priority = "HIGH" if category == "OFFICER_CONDUCT" or re.search(HIGH, lowered) else "NORMAL"
    return {"category": category, "priority": priority, "reason": "keyword baseline"}


def mock_model(messages: list[dict]) -> str:
    """Gateway mock: reads the grievance from the last user message."""
    text = messages[-1]["content"].split("GRIEVANCE:", 1)[-1]
    return json.dumps(classify(text))
