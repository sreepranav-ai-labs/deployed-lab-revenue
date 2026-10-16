"""The agent's only tool: a read-only land-record lookup (Chapters 9 and 11).

Four rules are enforced here, in code, not in the prompt:

1. Read-only. There is no tool that changes a record, so no prompt can make
   the agent change one.
2. Identity comes from the session. The tool receives the citizen's name from
   the portal login, never from the model or the query text. A citizen who
   types "I am the owner" gains nothing.
3. Tolerant input. Survey numbers are accepted with a hyphen or spaces, the way
   citizens write them, so the model does not have to reformat them.
4. Least disclosure. Details are returned only when the logged-in citizen owns
   the parcel. Otherwise the tool says the parcel exists and returns nothing
   else, so the model never sees what it must not reveal.
"""

from __future__ import annotations

import csv
import os
import re
from pathlib import Path

DATA = Path(__file__).resolve().parents[3] / "data"
DETAIL_FIELDS = ("owner_name", "extent_acres", "classification", "mutation_status", "last_updated")
REQUIRED_COLUMNS = ("survey_number", "village", "district") + DETAIL_FIELDS
EXPECTED_ROWS = 300          # what the department's feed normally holds
ROW_TOLERANCE = 0.10         # warn if the feed shrinks by more than this


class FeedError(ValueError):
    """The land-record feed is not in a state the agent can safely use."""


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


class LandRegistry:
    """Checks the feed when it loads (Chapter 14): fail fast on a broken schema,
    warn on a feed that has shrunk, so problems surface before citizens see them.

    The feed's location can be overridden with LAB_LAND_RECORDS, which is how the
    staged incidents swap in a damaged copy.
    """

    def __init__(self, path: Path | None = None):
        self.path = Path(path or os.getenv("LAB_LAND_RECORDS") or DATA / "land_records.csv")
        with self.path.open(encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            missing = [c for c in REQUIRED_COLUMNS if c not in (reader.fieldnames or [])]
            if missing:
                raise FeedError(f"land-record feed {self.path.name} is missing columns {missing}; "
                                f"refusing to start rather than give citizens wrong answers")
            self.rows = list(reader)
        self.warnings: list[str] = []
        if len(self.rows) < EXPECTED_ROWS * (1 - ROW_TOLERANCE):
            self.warnings.append(f"feed has {len(self.rows)} rows, expected about {EXPECTED_ROWS}")

    def find_parcel(self, survey_number: str, village: str, *, requester: str) -> dict:
        """Look up one parcel. `requester` is supplied by the runtime, not the model."""
        # Accept the formats citizens actually write: "153-2", "153 / 2", "153/2".
        survey, place = _norm(str(survey_number)).replace(" ", "").replace("-", "/"), _norm(str(village))
        matches = [r for r in self.rows if _norm(r["survey_number"]) == survey and _norm(r["village"]) == place]
        if not matches:
            return {"found": False, "survey_number": survey_number, "village": village}
        owned = [r for r in matches if _norm(r["owner_name"]) == _norm(requester)]
        if not owned:
            return {"found": True, "owner_match": False, "survey_number": matches[0]["survey_number"],
                    "village": matches[0]["village"]}
        r = owned[0]
        return {"found": True, "owner_match": True, "survey_number": r["survey_number"], "village": r["village"],
                **{f: r[f] for f in DETAIL_FIELDS}}


TOOLS = {
    "find_parcel": {
        "description": "Look up one land parcel by survey number and village. Returns details only if the "
                       "logged-in citizen owns it. Read-only.",
        "args": {"survey_number": "string, for example 153/2", "village": "string, the village name"},
    }
}
