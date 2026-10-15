"""Score a phase 1 run against the answer key and apply the regression gate.

    python evals/run_eval.py --run runs/baseline --split golden --gate baseline
    python evals/run_eval.py --run runs/local --split golden --gate local_model

Exit code 0 when the gate passes, 1 when it fails, so CI can block a change.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from deployed_kit import evaluate, gate, write_report

ROOT = Path(__file__).resolve().parents[1]


def load(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.open(encoding="utf-8")]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--split", default="golden")
    ap.add_argument("--gate", default="baseline", help="which threshold set in evals/thresholds.json")
    args = ap.parse_args(argv)

    run = Path(args.run)
    gold = load(ROOT / "data" / f"{args.split}_labels.jsonl")
    predicted = load(run / "predictions.jsonl")
    metrics = evaluate(gold, predicted, key="grievance_id", fields=["category", "priority"])
    metrics["ops"] = json.loads((run / "ops.json").read_text())

    # Slice the results by planted quirk, so a reviewer sees where it fails (Chapter 13).
    quirks = {q["grievance_id"]: q["quirks"] for q in load(ROOT / "data" / f"{args.split}_quirks.jsonl")}
    by_id = {p["grievance_id"]: p for p in predicted}
    slices: dict[str, list[int]] = {}
    for g in gold:
        hit = int(by_id.get(g["grievance_id"], {}).get("category") == g["category"])
        for q in quirks.get(g["grievance_id"], []) or ["clean"]:
            slices.setdefault(q, []).append(hit)
    metrics["category_accuracy_by_quirk"] = {k: round(sum(v) / len(v), 3) for k, v in sorted(slices.items())}

    thresholds = json.loads((ROOT / "evals" / "thresholds.json").read_text())[args.gate]
    passed, failures = gate(metrics, thresholds)
    report = write_report(metrics, run / "eval", f"Phase 1 evaluation: {run.name} on {args.split}", passed, failures)
    print(report.read_text(encoding="utf-8").split("## category")[0])
    print(f"Full report: {report}")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
