# Data Condition Report: Grievances

*Template: Appendix B.4. Based on the synthetic dataset in `data/`.*

| Finding | Share of dev set (approx.) | Effect on the system | Action |
| --- | --- | --- | --- |
| Two issues in one grievance | 1 in 10 | The first issue sets the category; keyword rules often pick the second | Prompt states the first-issue rule; evaluate this slice separately |
| Code-mixed English and romanised Hindi | 1 in 8 | Keyword rules and small models may misread | Keep in the golden set; check the slice |
| Scanned letters with OCR errors | 1 in 7 | Words such as "boundary" may be misspelt | Keep; check the slice |
| Phone or ID numbers in the text | about 1 in 6 | Personal data must not reach the model | Masked in code before any model call; tested |
| Resubmissions of the same grievance | 1 in 20 | Duplicate work; two golden records resubmit dev records | Flag duplicates in phase 2; discuss the split in exercise 4 |
| Not a revenue matter | 1 in 7 | Wastes an office's time if routed | A NOT_REVENUE category routes to a redirect |
| Very short or vague text | small | Low confidence | Invalid or empty answers go to manual triage |

Quirk counts per record are in `data/dev_quirks.jsonl` and `data/golden_quirks.jsonl`.
