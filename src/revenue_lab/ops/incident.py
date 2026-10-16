"""Stage an incident, then detect and scope it (Chapter 14).

    python -m revenue_lab.ops.incident --scenario schema-drift --out runs/incident-schema
    python -m revenue_lab.ops.incident --scenario truncated-feed --out runs/incident-feed

Scenarios:
  schema-drift     an upstream system renames mutation_status to mut_status.
                   Expected: the agent refuses to start, with a clear reason.
  truncated-feed   the nightly land-record export arrives with only half its rows.
                   Expected: the run completes, but a data warning appears and the
                   NOT_FOUND rate breaches its service level.

Uses whatever model LAB_PROVIDER and LAB_MODEL select (the scripted agent if unset).
The trusted feed in data/ is never changed; the damaged copy lives in the run folder.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
from pathlib import Path

from ..phase2 import run as agent_run
from ..phase2.tools import DATA, FeedError, LandRegistry
from . import dashboard, slo


def damaged_feed(scenario: str, out: Path) -> Path:
    rows = list(csv.DictReader((DATA / "land_records.csv").open(encoding="utf-8")))
    fields = list(rows[0])
    if scenario == "schema-drift":
        fields = [("mut_status" if f == "mutation_status" else f) for f in fields]
        rows = [{("mut_status" if k == "mutation_status" else k): v for k, v in r.items()} for r in rows]
    elif scenario == "truncated-feed":
        rows = rows[: len(rows) // 2]
    else:
        raise SystemExit(f"unknown scenario {scenario!r}")
    path = out / "land_records.csv"
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return path


def scope(run: Path) -> int:
    """Count citizens told NOT_FOUND although the trusted feed has their parcel."""
    trusted = LandRegistry(DATA / "land_records.csv")
    preds = [json.loads(l) for l in (run / "predictions.jsonl").open(encoding="utf-8")]
    affected = 0
    for p in preds:
        if p["outcome"] == "NOT_FOUND" and p["tool_calls"]:
            args = p["tool_calls"][-1]["args"]
            if trusted.find_parcel(args.get("survey_number", ""), args.get("village", ""), requester="")["found"]:
                affected += 1
    return affected


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenario", required=True, choices=["schema-drift", "truncated-feed"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args(argv)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    os.environ["LAB_LAND_RECORDS"] = str(damaged_feed(args.scenario, out))
    print(f"Staged incident: {args.scenario}")

    try:
        agent_run.main(["--split", "golden", "--out", str(out)] + (["--limit", str(args.limit)] if args.limit else []))
    except FeedError as exc:
        print(f"\nDETECTED at load time, before any citizen was answered:\n  {exc}")
        return 1

    passed, breaches, ops, _ = slo.check(out)
    print(f"\nService levels: {'MET' if passed else 'BREACHED'}")
    for b in breaches:
        print(f"  - {b}")
    for w in ops.get("data_warnings", []):
        print(f"  - data warning: {w}")
    print(f"\nScope: {scope(out)} citizens were told NOT_FOUND although their parcel exists in the trusted feed.")
    print(f"Dashboard: {dashboard.build(out)}")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
