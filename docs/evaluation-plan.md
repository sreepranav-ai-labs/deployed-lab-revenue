# Evaluation Plan: Phase 1

*Template: Appendix B.6.*

## What we measure
| Measure | Definition | Target (gate `local_model`) |
| --- | --- | --- |
| Category accuracy | Share of golden grievances with the correct category | at least 0.85 |
| Category macro F1 | Average F1 across the seven categories, so small categories count | at least 0.83 |
| Priority accuracy | Share with the correct priority | at least 0.95 |
| Manual triage rate | Share where the model's answer was invalid | at most 0.03 |
| Cost and latency per task | From `ops.json` | Reported, no gate in phase 1 |

## Baseline
The keyword rules in `src/revenue_lab/baseline.py`. Any model must beat them clearly, or its cost is not justified.

| Run | Category accuracy | Category macro F1 | Priority accuracy | Manual triage |
| --- | --- | --- | --- | --- |
| Keyword baseline | 0.65 | 0.68 | 0.975 | 0.00 |
| qwen2.5:7b via Ollama, model sets priority | 0.965 | 0.966 | 0.76 | 0.00 |
| qwen2.5:7b via Ollama, rule sets priority (current design) | 0.965 | 0.966 | 1.00 | 0.00 |
| _Your run_ | | | | |

Measured on a Windows laptop: about 2.5 seconds per grievance, 350 tokens per grievance, no per-call cost.

## Finding from the first run
The model caught every urgent grievance but also flagged about half of the ordinary ones as urgent (HIGH precision 0.48), so the gate failed on priority. Priority in this department is a written policy, so the workflow now applies it in code and keeps the model's suggestion only as `model_priority` for review. Category, which needs judgement, stays with the model. The perfect priority score partly reflects that the synthetic data uses the same cues as the rule; expect it to be lower on real grievances.

## Slices
Accuracy is also reported for each planted quirk (two issues, code-mixed, OCR noise, identifiers, resubmissions). A model that improves the average while getting worse on a slice is a finding to discuss, not a pass.

## Rules for the golden set
- Tune prompts on the dev split only.
- Score the golden set once per candidate, and record the result here.
- The gate runs in CI on every change with the baseline, so the pipeline itself cannot silently break.

## Sign-off
The department's grievance cell head agrees the answer key and the targets before any pilot.
