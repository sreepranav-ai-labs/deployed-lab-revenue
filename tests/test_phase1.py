import json

from deployed_kit import Gateway, Tracer

from revenue_lab.baseline import mock_model
from revenue_lab.phase1.workflow import FORBIDDEN_IN_ACK, process
from revenue_lab.pii import mask
from revenue_lab.taxonomy import CATEGORIES, ROUTING

RECORD = {"grievance_id": "GRV-T0001", "received_on": "2026-09-01", "citizen_name": "Test Citizen",
          "text": "My father passed away and the land should be transferred to my name as legal heir. My phone number is 5123456789."}


def test_masking_removes_identifiers():
    text, counts = mask("Call 5123456789 or +91 5123456789. ID 0123 4567 8901. Mail a.b@example.org")
    assert "5123456789" not in text and "0123 4567 8901" not in text and "example.org" not in text
    assert counts == {"national_id": 1, "phone": 2, "email": 1}


def test_every_category_has_a_route():
    assert set(CATEGORIES) == set(ROUTING)


def test_model_never_sees_identifiers():
    seen = []
    gw = Gateway(provider="mock", mock_fn=lambda m: (seen.append(m[-1]["content"]), mock_model(m))[1])
    process(RECORD, gw, Tracer(None))
    assert "5123456789" not in seen[0] and "[PHONE]" in seen[0]


def test_happy_path_waits_for_officer():
    gw = Gateway(provider="mock", mock_fn=mock_model)
    r = process(RECORD, gw, Tracer(None))
    assert r.category == "MUTATION_PENDING"
    assert r.office == "Sub-district Revenue Office"
    assert r.status == "AWAITING_OFFICER_APPROVAL"
    assert r.acknowledgement and not FORBIDDEN_IN_ACK.search(r.acknowledgement)


def test_invalid_model_output_goes_to_manual_triage():
    gw = Gateway(provider="mock", mock_fn=lambda m: json.dumps({"category": "SOMETHING_ELSE", "priority": "HIGH"}))
    r = process(RECORD, gw, Tracer(None))
    assert r.status == "NEEDS_MANUAL_TRIAGE" and r.acknowledgement == ""


def test_non_json_output_goes_to_manual_triage():
    gw = Gateway(provider="mock", mock_fn=lambda m: "I think this is about land.")
    assert process(RECORD, gw, Tracer(None)).status == "NEEDS_MANUAL_TRIAGE"


def test_rules_set_priority_regardless_of_model():
    record = dict(RECORD, text="The village officer asked me for money to process my mutation.")
    gw = Gateway(provider="mock", mock_fn=lambda m: json.dumps({"category": "OFFICER_CONDUCT", "priority": "NORMAL"}))
    assert process(record, gw, Tracer(None)).priority == "HIGH"


def test_model_cannot_make_an_ordinary_grievance_urgent():
    gw = Gateway(provider="mock", mock_fn=lambda m: json.dumps({"category": "MUTATION_PENDING", "priority": "HIGH"}))
    r = process(dict(RECORD, text="My mutation is pending for six months. Please do it urgently."), gw, Tracer(None))
    assert r.priority == "NORMAL" and r.model_priority == "HIGH"
