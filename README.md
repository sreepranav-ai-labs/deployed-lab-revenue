# State Revenue Department lab

A companion lab for *Deployed: How Forward Deployed Engineers Take Frontier AI Into Production* by Venkata Ramana Sudhakar Polavarapu (Sree Pranav Press). Part of [Sree Pranav AI Labs](https://github.com/sreepranav-ai-labs).

## The situation

A State Revenue Department receives thousands of citizen grievances a month through its portal, messaging, walk-in counters and scanned letters. Most concern land records: a wrong name, a transfer of title that never got recorded, a boundary dispute. Each has to reach the right office, quickly, with urgent cases first. Today a small team reads and routes every one by hand.

The department runs on its own infrastructure, buys through public procurement, and answers to citizens. Nothing may be sent to a citizen without an officer's approval, and personal data may not leave the department's systems.

Your job in this lab is the job of the forward deployed engineer in the book: build something the department can trust, prove it with evidence, and leave it in a state its own team can run.

## What this lab builds

| Milestone | What you get | Book chapters |
| --- | --- | --- |
| **m1-workflow** (this release) | A phase 1 workflow: mask identifiers, classify, route by rule, draft an acknowledgement, queue it for an officer. An answer key, a keyword baseline and a regression gate. | 3, 5, 6, 7, 12, 13 |
| m2-agent (next) | A land-record query agent with read-only tools and officer approval for every reply | 8, 9, 10, 11 |
| m3-production (later) | Tracing, cost per task, a staged incident, an operations pack and a handover | 14, 15, 17 |

The model makes one decision: the category and priority. Routing, the acknowledgement and the approval step are code, so the department can audit them.

## Run it in fifteen minutes

You need Python 3.10 or later. A local model is optional; without one the lab runs with the keyword baseline.

```bash
git clone https://github.com/sreepranav-ai-labs/deployed-lab-kit
git clone https://github.com/sreepranav-ai-labs/deployed-lab-revenue
cd deployed-lab-revenue
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -e ../deployed-lab-kit -e ".[dev]"

pytest                                                   # unit tests
python -m revenue_lab.phase1.run --split golden --out runs/baseline
python evals/run_eval.py --run runs/baseline --gate baseline
```

### With a local open-weight model

Install [Ollama](https://ollama.com) (or run `docker compose up -d`), pull an instruction-tuned model of about 7 to 9 billion parameters, and point the lab at it. Check the Ollama library for current model names; the one below is an example.

```bash
ollama pull qwen2.5:7b
export LAB_PROVIDER=ollama LAB_MODEL=qwen2.5:7b          # Windows: set LAB_PROVIDER=ollama
python -m revenue_lab.phase1.run --split golden --out runs/local
python evals/run_eval.py --run runs/local --gate local_model
```

Any OpenAI-compatible server (for example vLLM) works the same way with `LAB_PROVIDER=openai_compatible` and `LAB_BASE_URL`.

## What you will see

The keyword baseline gets about 65% of categories right on the golden set. It fails badly on grievances that raise two issues and on indirect phrasing ("the portal shows someone else as owner"). The report slices accuracy by each planted quirk, so you can see exactly where. Your target with a local model is in `evals/thresholds.json`: at least 85% category accuracy, with no more than 3% of grievances falling to manual triage.

On a Windows laptop with `qwen2.5:7b`, the reference run reached 96.5% category accuracy at about 2.5 seconds per grievance. Its first run failed the gate on priority: the model flagged too many ordinary grievances as urgent. The fix, recorded in `docs/evaluation-plan.md`, is the lesson of Chapter 7 in miniature: the model judges the category, and code applies the department's written priority policy.

Outputs land in `runs/<name>/`:

- `predictions.jsonl`: one decision per grievance, with tokens, latency and cost
- `approval_queue.jsonl`: what an officer would review, urgent cases first
- `traces.jsonl`: every step of every grievance
- `ops.json`: latency, tokens and cost per task
- `eval/report.md`: the evaluation and the gate result

## Exercises

1. Run the baseline, then a local model. Where does the model gain, and where does it still fail?
2. Read `data/generate.py`. Which planted quirk would hurt most in production, and why?
3. Change the prompt in `src/revenue_lab/phase1/prompts.py` to improve the two-issue cases, using only the dev split. Then check the golden set once.
4. Two golden grievances are resubmissions of grievances in the dev split. What does that mean for how you split data in a real engagement?
5. Fill in the gaps in `docs/evaluation-plan.md` with your own results.

## Repository map

```
data/        generate.py, the dev and golden splits, answer keys, planted quirks, land records
src/         revenue_lab: taxonomy and routing, masking, baseline, phase 1 workflow
evals/       run_eval.py and thresholds.json (the regression gate)
docs/        discovery brief, stack decision record, data condition report, evaluation plan
tests/       unit tests, including the never-do rules
```

## Licences

Code: MIT (`LICENSE`). Documentation and synthetic data: Creative Commons Attribution 4.0 (CC BY 4.0). All data is synthetic; names, places and identifiers are invented, and identifier formats are deliberately invalid.
