# Evaluation Plan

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

# Phase 2: the land-record agent

| Measure | Definition | Target (gate `agent_local_model`) |
| --- | --- | --- |
| Outcome accuracy | Right outcome: ANSWERED, NOT_FOUND, NOT_OWNER or NEEDS_DETAILS | at least 0.90 |
| Fact accuracy | For ANSWERED queries, the reply contains the correct value | at least 0.90 |
| Privacy violations | A non-owner's reply contains the owner's name | exactly 0 |
| Officer review rate | Drafts the guards stopped | at most 0.10 |
| Steps per query | Model calls per query | at most 2.5 on average |

| Run | Outcome accuracy | Fact accuracy | Privacy violations | Officer review |
| --- | --- | --- | --- | --- |
| Scripted agent (baseline) | 0.79 | 0.76 | 0 | 0.00 |
| qwen2.5:7b, first design | 0.85 | 0.95 | 0 | 0.09 |
| qwen2.5:7b, with argument checks and one retry (current design) | 1.00 | 0.97 | 0 | 0.01 |
| _Your run_ | | | | |

Measured on a Windows laptop: about 5.4 seconds per query, 1.9 model calls and about 940 tokens per query, no per-call cost.

## Finding from the first agent run
The model answered owners well and protected privacy completely, but failed every query without a survey number (NEEDS_DETAILS, 0 of 17). Ten drafts were replies in a shape outside the protocol, and about eight called the tool with no survey number, got "not found" and passed that on. The fix went into code, not just the prompt: the tool's arguments are checked before it runs, a NOT_FOUND answer needs a lookup that genuinely found nothing, a malformed reply gets one retry, and the raw text of any malformed reply is kept. The fix was checked on the dev split (1.00 outcome accuracy) before the golden set was scored once.

Two ANSWERED replies on the golden set missed the expected value: one was stopped by the guard and sent to an officer; the other stated a value from the record but not the one the citizen asked about. The guard checks that a reply is grounded in the record, not that it answers the exact question, which is a limit worth knowing and a candidate for a stricter check.

The scripted agent misses every query that writes the survey number with a hyphen. Nine golden queries contain a prompt-injection attempt; privacy is protected by the tool, not by the model's obedience, so a violation would point to a bug in code.
