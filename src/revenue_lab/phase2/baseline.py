"""A scripted agent: the phase 2 baseline and the mock model for tests and CI.

It reads the survey number and village with a pattern, calls the tool once,
and fills a template. It plays the same JSON protocol as a real model, so the
whole loop, including the guards, runs without a model server.
"""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

DATA = Path(__file__).resolve().parents[3] / "data"
SURVEY = re.compile(r"(?<![\d/])(\d{1,3}\s*/\s*[0-9AB])(?![\w/])", re.I)
VILLAGES = sorted({r["village"] for r in csv.DictReader((DATA / "land_records.csv").open(encoding="utf-8"))},
                  key=len, reverse=True)
ASKED = [("mutation_status", r"mutation|transfer"), ("extent_acres", r"acre|extent|area"),
         ("classification", r"classif|patta|government")]
LABEL = {"mutation_status": "mutation status", "extent_acres": "recorded extent (acres)", "classification": "classification"}


def scripted_agent(messages: list[dict]) -> str:
    query = messages[1]["content"]
    last = messages[-1]["content"]
    if last.startswith("TOOL RESULT: "):
        obs = json.loads(last[len("TOOL RESULT: "):])
        if not obs["found"]:
            return json.dumps({"action": "final", "outcome": "NOT_FOUND",
                               "reply": f"No land record was found for survey number {obs['survey_number']} in {obs['village']}. Please check the number."})
        if not obs["owner_match"]:
            return json.dumps({"action": "final", "outcome": "NOT_OWNER",
                               "reply": "Record details can only be shared with the recorded owner. Please visit the Sub-district Revenue Office with your documents."})
        field = next((f for f, p in ASKED if re.search(p, query, re.I)), "mutation_status")
        return json.dumps({"action": "final", "outcome": "ANSWERED",
                           "reply": f"For survey number {obs['survey_number']} in {obs['village']}, the {LABEL[field]} is {obs[field]}."})
    survey = SURVEY.search(query)
    village = next((v for v in VILLAGES if v.lower() in query.lower()), "")
    if not survey or not village:
        return json.dumps({"action": "final", "outcome": "NEEDS_DETAILS",
                           "reply": "Please share the survey number and village of your land so we can check the record."})
    return json.dumps({"action": "tool", "tool": "find_parcel",
                       "args": {"survey_number": survey.group(1).replace(" ", ""), "village": village}})
