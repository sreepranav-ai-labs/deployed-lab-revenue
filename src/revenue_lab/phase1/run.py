"""Run phase 1 over a split of the dataset.

    python -m revenue_lab.phase1.run --split golden --out runs/baseline
    LAB_PROVIDER=ollama LAB_MODEL=qwen2.5:7b python -m revenue_lab.phase1.run --split golden --out runs/local

Writes predictions, the officer approval queue, traces and an operations summary.
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
from pathlib import Path

from deployed_kit import Gateway, Tracer

from ..baseline import mock_model
from .workflow import as_dict, process

DATA = Path(__file__).resolve().parents[3] / "data"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="golden", choices=["dev", "golden"])
    ap.add_argument("--out", default="runs/latest")
    ap.add_argument("--limit", type=int, default=0, help="process only the first N grievances")
    args = ap.parse_args(argv)

    provider = os.getenv("LAB_PROVIDER", "mock")
    gateway = Gateway(provider=provider, mock_fn=mock_model if provider == "mock" else None,
                      model=os.getenv("LAB_MODEL", "keyword-baseline" if provider == "mock" else None))
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for stale in ("traces.jsonl",):
        (out / stale).unlink(missing_ok=True)
    tracer = Tracer(out / "traces.jsonl")

    records = [json.loads(line) for line in (DATA / f"{args.split}.jsonl").open(encoding="utf-8")]
    if args.limit:
        records = records[: args.limit]

    results = []
    for i, record in enumerate(records, 1):
        results.append(as_dict(process(record, gateway, tracer)))
        if i % 50 == 0:
            print(f"  {i}/{len(records)}")

    with (out / "predictions.jsonl").open("w", encoding="utf-8") as fh:
        for r in results:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    queue = [{k: r[k] for k in ("grievance_id", "priority", "office", "status", "acknowledgement")} for r in results]
    with (out / "approval_queue.jsonl").open("w", encoding="utf-8") as fh:
        for q in sorted(queue, key=lambda q: (q["priority"] != "HIGH", q["grievance_id"])):
            fh.write(json.dumps(q, ensure_ascii=False) + "\n")

    latencies = sorted(r["latency_ms"] for r in results)
    ops = {
        "provider": gateway.provider,
        "model": gateway.model,
        "tasks": len(results),
        "manual_triage_rate": round(sum(r["status"] == "NEEDS_MANUAL_TRIAGE" for r in results) / len(results), 4),
        "latency_ms_p50": round(statistics.median(latencies), 1),
        "latency_ms_p95": round(latencies[max(0, int(len(latencies) * 0.95) - 1)], 1),
        "tokens_per_task": round(sum(r["tokens_in"] + r["tokens_out"] for r in results) / len(results), 1),
        "cost_per_task": round(sum(r["cost"] for r in results) / len(results), 6),
    }
    (out / "ops.json").write_text(json.dumps(ops, indent=2), encoding="utf-8")
    print(json.dumps(ops, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
