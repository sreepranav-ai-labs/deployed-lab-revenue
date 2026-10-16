"""Build a one-page dashboard for a phase 2 run.

    python -m revenue_lab.ops.dashboard --run runs/agent-local

Writes runs/<name>/dashboard.html: a single file with no external
dependencies, which opens in any browser.
"""

from __future__ import annotations

import argparse
import html
import json
from collections import Counter
from pathlib import Path

from .slo import ROOT, check

STYLE = """
:root{--bg:#fbfaf7;--ink:#1d2421;--quiet:#5d6661;--line:#d9d6cf;--good:#2f6b4f;--bad:#a33b2a;--bar:#3c6e8f}
@media (prefers-color-scheme:dark){:root{--bg:#161a18;--ink:#e9ece9;--quiet:#a3aba6;--line:#333a36;--good:#6fbf93;--bad:#e3826f;--bar:#7fb0d0}}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,sans-serif}
main{max-width:960px;margin:0 auto;padding:24px 16px 48px}
h1{font-size:22px;margin:0 0 4px}h2{font-size:16px;margin:28px 0 8px}
.sub{color:var(--quiet);margin:0 0 20px}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}
.tile{border:1px solid var(--line);border-radius:8px;padding:12px}
.tile b{display:block;font-size:22px}.tile span{color:var(--quiet);font-size:13px}
table{border-collapse:collapse;width:100%}td,th{text-align:left;padding:6px 8px;border-bottom:1px solid var(--line);font-size:14px}
.ok{color:var(--good);font-weight:600}.no{color:var(--bad);font-weight:600}
.bar{height:10px;background:var(--bar);border-radius:5px;min-width:2px}
.note{color:var(--quiet);font-size:13px}
"""


def build(run: Path) -> Path:
    run = Path(run)
    passed, breaches, ops, slos = check(run)
    preds = [json.loads(l) for l in (run / "predictions.jsonl").open(encoding="utf-8")]
    n = len(preds)
    outcomes = Counter(p["outcome"] or "(none)" for p in preds)
    guards = Counter(p["guard"] for p in preds if p["guard"])
    tok_in = sum(p["tokens_in"] for p in preds) / n
    tok_out = sum(p["tokens_out"] for p in preds) / n
    cost_cfg = json.loads((ROOT / "ops" / "cost_scenarios.json").read_text(encoding="utf-8"))
    e = html.escape

    def tile(value, label):
        return f'<div class="tile"><b>{e(str(value))}</b><span>{e(label)}</span></div>'

    def bars(counter):
        top = max(counter.values()) if counter else 1
        rows = "".join(f'<tr><td>{e(k)}</td><td style="width:55%"><div class="bar" style="width:{100 * v / top:.0f}%"></div></td>'
                       f'<td>{v}</td></tr>' for k, v in counter.most_common())
        return f"<table>{rows}</table>" if rows else '<p class="note">None.</p>'

    slo_rows = ""
    for key, limit in slos.items():
        metric = key.split(".", 1)[1].removesuffix("_max")
        value = ops.get(metric)
        ok = value is not None and value <= limit
        slo_rows += f'<tr><td>{e(metric)}</td><td>{e(str(value))}</td><td>at most {e(str(limit))}</td>' \
                    f'<td class="{"ok" if ok else "no"}">{"met" if ok else "breached"}</td></tr>'

    cost_rows = ""
    for sc in cost_cfg["scenarios"]:
        per_task = tok_in / 1000 * sc["price_in_per_1k"] + tok_out / 1000 * sc["price_out_per_1k"]
        cost_rows += f'<tr><td>{e(sc["name"])}</td><td>{per_task:.5f}</td><td>{per_task * cost_cfg["monthly_queries"]:,.2f}</td>' \
                     f'<td class="note">{e(sc["note"])}</td></tr>'

    warnings = "".join(f"<li>{e(w)}</li>" for w in ops.get("data_warnings", [])) or "<li>None.</li>"
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Land-record agent: {e(run.name)}</title>
<style>{STYLE}</style></head><body><main>
<h1>Land-record agent: {e(run.name)}</h1>
<p class="sub">{e(ops.get('provider', ''))} · {e(ops.get('model', ''))} · feed {e(ops.get('feed', ''))} · {n} queries</p>
<h2>Service levels: <span class="{'ok' if passed else 'no'}">{'all met' if passed else 'BREACHED'}</span></h2>
<table><tr><th>Measure</th><th>This run</th><th>Service level</th><th></th></tr>{slo_rows}</table>
<h2>At a glance</h2>
<div class="tiles">{tile(n, 'queries')}{tile(f"{ops['officer_review_rate']:.1%}", 'sent to officer review')}
{tile(f"{ops['latency_ms_p50'] / 1000:.1f} s", 'typical time per query')}{tile(f"{ops['latency_ms_p95'] / 1000:.1f} s", '95th percentile time')}
{tile(ops['avg_steps'], 'model calls per query')}{tile(f"{ops['tokens_per_task']:.0f}", 'tokens per query')}</div>
<h2>Outcomes</h2>{bars(outcomes)}
<h2>Why drafts were stopped</h2>{bars(guards)}
<h2>Data warnings</h2><ul>{warnings}</ul>
<h2>Cost projection at {cost_cfg['monthly_queries']:,} queries a month</h2>
<table><tr><th>Scenario</th><th>Per query</th><th>Per month</th><th>Note</th></tr>{cost_rows}</table>
<p class="note">Token counts come from this run. Prices come from ops/cost_scenarios.json, in the currency they are entered in.</p>
</main></body></html>"""
    out = run / "dashboard.html"
    out.write_text(page, encoding="utf-8")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    args = ap.parse_args(argv)
    out = build(Path(args.run))
    print(f"Dashboard: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
