# Discovery Brief: Grievance Triage

*Template: Appendix B.1. Composite case; the department and all details are fictional.*

## The problem as stated
"We want AI to handle citizen grievances."

## The problem as found
Grievances arrive through four channels and are read and routed by hand. Urgent cases (evictions, court dates, elderly or disabled citizens, complaints about officials) wait in the same pile as everything else. Some grievances are not revenue matters at all and wait weeks before being forwarded.

## The outcome
Every grievance reaches the right office with the right priority, and urgent cases are seen first. Measured by: routing accuracy on an answer key the department agrees, the share of urgent cases correctly flagged, and the share that still needs manual triage.

## Constraints
- Runs on the department's own infrastructure; personal data stays inside.
- Nothing is sent to a citizen without an officer's approval.
- Routing must follow the department's published rules and be auditable.
- Procurement rules favour open-source software and existing hardware.

## Decisions agreed
- Seven categories and a fixed routing table (`src/revenue_lab/taxonomy.py`).
- The model classifies; code routes, drafts and queues.
- Priority rules may raise a model's priority, never lower it.

## Open questions for phase 2
- Which land-record fields may an agent read, and from which system?
- Who approves replies to land-record queries, and within what time?
