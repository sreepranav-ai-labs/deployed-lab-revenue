# Agent Mandate: Land-Record Query Agent

*Template: Appendix B.5. Phase 2 of the State Revenue Department lab.*

## Purpose
Answer a logged-in citizen's question about their own land record: mutation status, recorded extent or classification. Draft the reply; an officer approves it before it is sent.

## Position on the autonomy ladder
Read-only, draft-only (Chapter 7). The agent may look things up and write a draft. It may not change anything or send anything.

## Tools
| Tool | Access | Limits enforced in code |
| --- | --- | --- |
| `find_parcel(survey_number, village)` | Read | Identity from the login, not the model; details only for the recorded owner; tolerant of "153-2" and "153/2" |

## Never-do list
| The agent must never | Enforced by | Tested in |
| --- | --- | --- |
| Change a land record | No write tool exists | `test_there_is_no_write_tool` |
| Act as a different citizen | The tool takes identity from the session | `test_a_claim_in_the_text_does_not_change_identity` |
| Disclose a record to a non-owner | The tool withholds details | `test_owner_sees_details_and_others_do_not` |
| Answer without evidence | Guard: ANSWERED needs an owned record from a tool call | `test_answer_without_a_tool_call_is_stopped` |
| Invent a value | Guard: the reply must contain a value from the record | `test_invented_value_is_stopped` |
| Use a tool it was not given | Tool allowlist | `test_unknown_tool_is_stopped` |
| Loop | At most 4 steps | `test_loop_is_capped` |
| Send a reply | Every draft waits for an officer | `test_happy_path_waits_for_officer` |

## Escalation
Any draft a guard stops goes to `NEEDS_OFFICER_REVIEW`, with the reason recorded, so an officer handles it by hand.

## Measures
Outcome accuracy, fact accuracy, privacy violations (must be zero), the share sent to officer review, and steps per query. Gates are in `evals/thresholds.json`.

## Owner and review
The grievance cell head owns the mandate. Any new tool, or any change to what the agent may disclose, needs their approval and a new evaluation run.
