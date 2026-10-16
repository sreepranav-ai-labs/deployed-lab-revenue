"""Production operations, tested (Chapter 14)."""

import csv
import json

import pytest

from revenue_lab.ops import dashboard, incident, slo
from revenue_lab.phase2 import run as agent_run
from revenue_lab.phase2.tools import DATA, FeedError, LandRegistry


def write_feed(path, rows, fields):
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def test_trusted_feed_loads_cleanly():
    assert LandRegistry().warnings == []


def test_schema_drift_stops_the_agent_at_load(tmp_path):
    path = incident.damaged_feed("schema-drift", tmp_path)
    with pytest.raises(FeedError, match="mutation_status"):
        LandRegistry(path)


def test_shrunken_feed_raises_a_warning(tmp_path):
    path = incident.damaged_feed("truncated-feed", tmp_path)
    assert "150 rows" in LandRegistry(path).warnings[0]


def test_truncated_feed_breaches_service_levels_and_is_scoped(tmp_path, monkeypatch):
    monkeypatch.delenv("LAB_PROVIDER", raising=False)
    monkeypatch.setenv("LAB_LAND_RECORDS", str(incident.damaged_feed("truncated-feed", tmp_path)))
    agent_run.main(["--split", "golden", "--out", str(tmp_path)])
    passed, breaches, ops, _ = slo.check(tmp_path)
    assert not passed and any("not_found_rate" in b for b in breaches)
    assert incident.scope(tmp_path) > 0


def test_healthy_run_meets_service_levels_and_builds_a_dashboard(tmp_path, monkeypatch):
    monkeypatch.delenv("LAB_PROVIDER", raising=False)
    monkeypatch.delenv("LAB_LAND_RECORDS", raising=False)
    agent_run.main(["--split", "golden", "--out", str(tmp_path)])
    assert slo.check(tmp_path)[0]
    page = dashboard.build(tmp_path).read_text(encoding="utf-8")
    assert "Service levels" in page and "all met" in page
