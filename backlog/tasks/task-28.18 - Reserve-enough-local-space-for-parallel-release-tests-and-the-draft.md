---
id: TASK-28.18
title: Reserve enough local space for parallel release tests and the draft
status: In Progress
assignee: []
created_date: '2027-01-01T13:46:38Z'
updated_date: '2027-01-01T14:05:08Z'
labels:
  - release
  - tooling
dependencies: []
parent_task_id: TASK-28
priority: high
type: chore
ordinal: 115000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The project volume starts with about 19 GiB free. Inventory test copies and budget the peak disk use. Preserve previous evidence, personal files, active gameplay and rollback data.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Plan and verify space for the suite and for publication, reclaiming only confirmed reproducible scratch copies after checks.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Measure unshared data and previous test footprints. Prefer moving generated package copies to verified temporary storage if needed. Recheck free space before the suite and publication. Keep the launcher-installed current game and user data intact.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Measurement before prepare showed 19.2 GiB free on E and 37.1 GiB on the Windows volume. One launcher sync is about 1.64 GiB plus hard-linked stock. Keep previous versions intact. Stage the verified previous public package in a private temporary directory and use temporary storage for this run's generated local candidate after verification. Retire only this run's isolated scratch games after preserving results. Recheck before draft download.

Copied and independently hashed all five generated local candidate artifacts to temporary storage on the Windows volume before reclaiming 3.13 GiB on the project volume. The verified manifest is local/releases/1.2.0/local-candidate-hashes.json. Candidate staging paths are recorded only in local/120-temp.txt. Old releases and the play copy are intact.

The campaign evidence remains intact. A proposed recursive cleanup of its disposable test folder was blocked by the local execution policy before running. Keep the folder and use the extra space already reserved instead. Monitor the free space as new slots start. Do not remove any historical work.
<!-- SECTION:NOTES:END -->
