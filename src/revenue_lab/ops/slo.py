"""Check a run against its service levels.

    python -m revenue_lab.ops.slo --run runs/agent-local

Exit code 0 when every service level is met, 1 when any is breached, so the
check can run in CI or on a schedule.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from deployed_kit import gate

ROOT = Path(__file__).resolve().parents[3]


def check(run: Path, service: str = "agent") -> tuple[bool, list[str], dict, dict]:
    ops = json.loads((Path(run) / "ops.json").read_text(encoding="utf-8"))
    slos = json.loads((ROOT / "ops" / "slos.json").read_text(encoding="utf-8"))[service]
    passed, breaches = gate({"fields": {}, "ops": ops}, slos)
    return passed, breaches, ops, slos


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    args = ap.parse_args(argv)
    passed, breaches, ops, _ = check(Path(args.run))
    print(f"Service levels: {'MET' if passed else 'BREACHED'}")
    for b in breaches:
        print(f"  - {b}")
    for w in ops.get("data_warnings", []):
        print(f"  - data warning: {w}")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
