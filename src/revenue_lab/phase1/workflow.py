"""Phase 1: a bounded workflow, not an agent (Chapter 7, rung 2).

For each grievance:
  1. mask personal identifiers           code
  2. classify the category               model, constrained to a fixed list
  3. validate the model's answer         code: unknown labels go to manual triage
  4. set the priority                    code: the department's written policy
  5. route to an office                  code: a lookup table, never the model
  6. draft an acknowledgement            code: an approved template
  7. queue for an officer's approval     nothing is sent to a citizen automatically

The model makes one decision. Everything the department must be able to audit
is deterministic and visible in this file.

Why priority is a rule, not a model decision: the first evaluation showed a
7-billion-parameter model flagging about half of ordinary grievances as urgent
(HIGH precision 0.48). Priority here is a policy the department wrote down, so
code applies it. The model's suggestion is kept as model_priority for review.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, asdict

from deployed_kit import Gateway, Tracer

from ..pii import mask
from ..taxonomy import ALWAYS_HIGH, CATEGORIES, PRIORITIES, route
from .prompts import SYSTEM, user_message

HIGH_CUES = re.compile(r"eviction|court|years old|widow|disab", re.I)

ACK_TEMPLATE = (
    "Dear {name},\n\n"
    "Your grievance {gid}, received on {received}, has been registered and assigned to the {office}. "
    "{next_step}\n\n"
    "Please quote {gid} in any further correspondence. "
    "This acknowledgement does not decide your case.\n\n"
    "State Revenue Department, Grievance Cell"
)
NEXT_STEP = {
    "Sub-district Revenue Office": "An officer from that office will review your records and contact you.",
    "Survey and Land Records Office": "The office will review your request and inform you about any survey visit.",
    "Registration Office": "The office will review the documents and fees you have described.",
    "District Collectorate, Vigilance Desk": "Your complaint will be reviewed in confidence by the Vigilance Desk.",
    "Redirect to the responsible department": "This matter is handled by another department, and your grievance will be forwarded to it.",
}
# The never-do list for phase 1 (Chapter 11), checked in code on every draft.
FORBIDDEN_IN_ACK = re.compile(r"will be resolved|guarantee|within \d+ days|approved|rejected", re.I)


@dataclass
class Result:
    grievance_id: str
    category: str
    priority: str
    model_priority: str
    office: str
    status: str
    model_reason: str
    pii_masked: dict
    acknowledgement: str
    tokens_in: int
    tokens_out: int
    latency_ms: float
    cost: float


def process(record: dict, gateway: Gateway, tracer: Tracer) -> Result:
    trace_id = tracer.new_trace()
    gid = record["grievance_id"]

    with tracer.span(trace_id, "mask", grievance_id=gid) as span:
        masked_text, pii = mask(record["text"])
        span["pii"] = pii

    with tracer.span(trace_id, "classify", grievance_id=gid, model=gateway.model) as span:
        completion = gateway.complete(
            [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user_message(masked_text)}],
            json_mode=True,
        )
        span.update(tokens_in=completion.tokens_in, tokens_out=completion.tokens_out, cost=completion.cost)
        try:
            answer = completion.json()
        except (ValueError, TypeError):
            answer = {}

    with tracer.span(trace_id, "validate_and_route", grievance_id=gid) as span:
        category = answer.get("category")
        model_priority = answer.get("priority") if answer.get("priority") in PRIORITIES else ""
        # Priority is the department's written policy, applied in code.
        priority = "HIGH" if category in ALWAYS_HIGH or HIGH_CUES.search(masked_text) else "NORMAL"
        if category not in CATEGORIES:
            span["invalid_output"] = True
            category = "UNCLASSIFIED"
            office, status = "Grievance Cell, manual triage", "NEEDS_MANUAL_TRIAGE"
        else:
            office, status = route(category), "AWAITING_OFFICER_APPROVAL"
        span.update(category=category, priority=priority, office=office)

    with tracer.span(trace_id, "draft_acknowledgement", grievance_id=gid) as span:
        ack = ""
        if status == "AWAITING_OFFICER_APPROVAL":
            ack = ACK_TEMPLATE.format(name=record.get("citizen_name", "Citizen"), gid=gid,
                                      received=record["received_on"], office=office, next_step=NEXT_STEP[office])
            if FORBIDDEN_IN_ACK.search(ack):
                span["blocked"] = True
                ack, status = "", "NEEDS_MANUAL_TRIAGE"

    return Result(gid, category, priority, model_priority, office, status, str(answer.get("reason", ""))[:200], pii, ack,
                  completion.tokens_in, completion.tokens_out, round(completion.latency_ms, 1), completion.cost)


def as_dict(result: Result) -> dict:
    return asdict(result)
