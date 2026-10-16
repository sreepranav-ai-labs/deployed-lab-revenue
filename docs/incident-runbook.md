# Incident Runbook: Land-Record Feed

*From Chapter 14. Practise it with the staged incidents before you need it.*

## Practise
```bash
python -m revenue_lab.ops.incident --scenario schema-drift --out runs/incident-schema
python -m revenue_lab.ops.incident --scenario truncated-feed --out runs/incident-feed
```
Each scenario damages a copy of the feed inside the run folder; the trusted feed in `data/` is never touched.

## The five steps

### 1. Detect
- **Schema drift** is caught when the agent loads: it refuses to start and names the missing column. No citizen is answered from a broken feed.
- **A truncated feed** is not caught at load, because the columns are fine. It shows up as a data warning on row count and a breach of the NOT_FOUND service level.

### 2. Contain
Stop the agent answering from the damaged feed. Route new land-record queries to officers by hand until the feed is fixed. Drafts already in the approval queue from the affected run should be held, not approved.

### 3. Scope
Find who was affected. The incident script prints how many citizens were told NOT_FOUND although their parcel exists in the trusted feed. In a real system, compare against the last good feed. Because every reply waits for an officer, the question is which drafts must be withdrawn, not which citizens were misinformed, unless drafts were approved during the incident.

### 4. Fix
Reload the last good feed, or wait for land records IT to re-export. Rerun the affected queries. Confirm service levels are met and the data warning is gone.

### 5. Review
Write a short incident review within a week: what happened, how it was detected, how long it lasted, who was affected, and one change that would catch it sooner. For the truncated feed, a good change is a row-count check in the export job itself, upstream of the agent.

## Exercise
Run the truncated-feed scenario with your local model. Write a five-line incident review using the numbers the script prints, and propose the service level you would add to catch it earlier.
