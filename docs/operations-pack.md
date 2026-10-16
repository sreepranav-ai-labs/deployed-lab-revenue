# Operations Pack: Land-Record Agent

*Template: Appendix B.7. What the run team needs to operate the agent day to day.*

## What runs
| Component | Where | Owner |
| --- | --- | --- |
| Land-record agent (`revenue_lab.phase2`) | Department application server | Run team |
| Local model (`qwen2.5:7b` via Ollama, or the department's chosen open-weight model) | Department model server | Run team |
| Land-record feed (`land_records.csv`, nightly export) | Land records system | Land records IT |
| Grievance workflow (`revenue_lab.phase1`) | Department application server | Run team |

## Service levels
Defined in `ops/slos.json` and checked with `python -m revenue_lab.ops.slo --run <run>`.

| Measure | Service level | Why it matters |
| --- | --- | --- |
| 95th percentile time per query | at most 8 seconds | Citizens and officers wait for drafts |
| Officer review rate | at most 10% | Above this, the agent creates work instead of saving it |
| Malformed model output rate | at most 5% | Rising rates usually mean a model or prompt change |
| NOT_FOUND rate | at most 20% | A sudden rise usually means the feed, not the citizens, changed |
| Data warnings | none | The feed is smaller than expected |

Privacy is not a service level with a tolerance. It is enforced in code (`docs/agent-mandate.md`) and tested on every change.

## Daily checks
1. Open the dashboard for the previous day's run: `python -m revenue_lab.ops.dashboard --run <run>`.
2. Confirm service levels are met and there are no data warnings.
3. Read the "Why drafts were stopped" section. A new guard reason is worth a look even when the rate is low.

## Monitoring signals and what they usually mean
| Signal | Likely cause | First action |
| --- | --- | --- |
| Agent refuses to start: "missing columns" | Upstream schema change | Contain: route queries to officers; contact land records IT |
| NOT_FOUND rate up, data warning on row count | Partial or failed feed export | Contain; reload yesterday's feed; scope affected citizens |
| Malformed output rate up | Model version or prompt change | Roll back to the last version that passed the gate |
| Latency up, everything else normal | Model server under load | Check the server; consider a smaller model |

## Cost
The dashboard projects monthly cost from measured tokens per query (`ops/cost_scenarios.json`). The local model has no per-call fee; hardware, power and support are the real costs. Replace the illustrative hosted price with a current list price before using it in any decision.

## Change control
| Change | Needs |
| --- | --- |
| New model or model version | Dev run, then one golden run passing `agent_local_model`; record in the evaluation plan |
| Prompt change | The same |
| New tool, or any change to what is disclosed | The grievance cell head's approval, then the above |
| Service level change | The grievance cell head's approval |
