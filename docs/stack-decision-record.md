# Stack Decision Record: Phase 1

*Template: Appendix B.3.*

| Decision | Choice | Why | Alternatives considered |
| --- | --- | --- | --- |
| Model hosting | Open-weight model on the department's own servers, served by Ollama or vLLM | Personal data stays inside; no per-call fees; fits procurement | Hosted API (rejected: data residency and procurement) |
| Model size | About 7 to 9 billion parameters | Runs on a single modest GPU or a capable CPU server; enough for a fixed-label classification task | Larger models (revisit only if the gate is not met) |
| Model access | Through `deployed-kit`'s gateway | Swap models by configuration; records tokens, latency and cost | Direct calls from the workflow (rejected: no second model in reach) |
| Orchestration | Plain Python, one step per function | Phase 1 is a fixed sequence; a framework adds nothing yet | Agent frameworks (deferred to phase 2) |
| Routing | A lookup table in code | Must be auditable and match published rules | Model-chosen office (rejected) |
| Acknowledgements | An approved template | No risk of promises the department cannot keep | Model-written text (deferred; would need its own evaluation) |
| Storage | JSON lines files in phase 1 | Simple to inspect; Postgres with pgvector arrives with the phase 2 agent | |
