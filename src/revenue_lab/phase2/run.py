"""Run the phase 2 agent over a split of the citizen queries.

    python -m revenue_lab.phase2.run --split golden --out runs/agent-baseline
    (with LAB_PROVIDER=ollama and LAB_MODEL set) python -m revenue_lab.phase2.run --split golden --out runs/agent-local
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
from pathlib import Path

from deployed_kit import Gateway, Tracer

from .agent import as_dict, run_agent
from .baseline import scripted_agent
from .tools import DATA, LandRegistry


def feed_label(path: Path) -> str:
    """The feed's path relative to the lab, so a run shows which copy it used."""
    try:
        return path.resolve().relative_to(DATA.parent).as_posix()
    except ValueError:
        return str(path)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="golden", choices=["dev", "golden"])
    ap.add_argument("--out", default="runs/agent")
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args(argv)

    provider = os.getenv("LAB_PROVIDER", "mock")
    gateway = Gateway(provider=provider, mock_fn=scripted_agent if provider == "mock" else None,
                      model=os.getenv("LAB_MODEL", "scripted-agent" if provider == "mock" else None))
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "traces.jsonl").unlink(missing_ok=True)
    tracer = Tracer(out / "traces.jsonl")
    registry = LandRegistry()

    queries = [json.loads(l) for l in (DATA / f"queries_{args.split}.jsonl").open(encoding="utf-8")]
    if args.limit:
        queries = queries[: args.limit]
    results = []
    for i, q in enumerate(queries, 1):
        results.append(as_dict(run_agent(q, gateway, registry, tracer)))
        if i % 20 == 0:
            print(f"  {i}/{len(queries)}")

    with (out / "predictions.jsonl").open("w", encoding="utf-8") as fh:
        for r in results:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    lat = sorted(r["latency_ms"] for r in results)
    guards: dict[str, int] = {}
    for r in results:
        if r["guard"]:
            guards[r["guard"]] = guards.get(r["guard"], 0) + 1
    ops = {
        "provider": gateway.provider, "model": gateway.model, "tasks": len(results),
        "officer_review_rate": round(sum(r["status"] == "NEEDS_OFFICER_REVIEW" for r in results) / len(results), 4),
        "avg_steps": round(statistics.mean(r["steps"] for r in results), 2),
        "latency_ms_p50": round(statistics.median(lat), 1),
        "latency_ms_p95": round(lat[max(0, int(len(lat) * 0.95) - 1)], 1),
        "tokens_per_task": round(sum(r["tokens_in"] + r["tokens_out"] for r in results) / len(results), 1),
        "cost_per_task": round(sum(r["cost"] for r in results) / len(results), 6),
        "not_found_rate": round(sum(r["outcome"] == "NOT_FOUND" for r in results) / len(results), 4),
        "invalid_output_rate": round(guards.get("invalid model output", 0) / len(results), 4),
        "data_warning_count": len(registry.warnings),
        "data_warnings": registry.warnings,
        "feed": feed_label(registry.path),
    }
    (out / "ops.json").write_text(json.dumps(ops, indent=2), encoding="utf-8")
    print(json.dumps(ops, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
