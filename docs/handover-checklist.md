# Handover Checklist: State Revenue Department Lab

*Template: Appendix B.9. The receiving team ticks each item themselves; the builder does not.*

## The system
- [ ] The run team can start the grievance workflow and the agent from the README alone
- [ ] They can switch models by configuration (`LAB_PROVIDER`, `LAB_MODEL`) without changing code
- [ ] They know where the trusted land-record feed comes from and who owns it

## Evidence
- [ ] They have run the golden evaluation for both phases and recorded the results in `docs/evaluation-plan.md`
- [ ] They understand why priority is a code rule and why privacy is enforced in the tool, not the prompt
- [ ] CI is green on the main branch, and they know what each gate checks

## Operations
- [ ] They can build the dashboard for a run and explain each service level
- [ ] They have run both staged incidents and written an incident review for one
- [ ] They know the change-control rules in `docs/operations-pack.md`

## Ownership
- [ ] A named owner for the agent mandate (the grievance cell head)
- [ ] A named run-team lead, and a deputy
- [ ] Access to the repository, the model server and the feed is held by the department, not the builder

## Proof
- [ ] The receiving team has shipped one change on their own (for example a prompt or service-level change) through dev, golden and CI
- [ ] The builder has stepped back for at least two weeks with no escalations they had to resolve

Handover is complete when every box is ticked by the receiving team.
