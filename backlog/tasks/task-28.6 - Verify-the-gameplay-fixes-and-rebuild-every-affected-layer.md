---
id: TASK-28.6
title: Verify the gameplay fixes and rebuild every affected layer
status: In Progress
assignee: []
created_date: '2026-12-30T01:54:20Z'
updated_date: '2026-12-30T01:54:21Z'
labels:
  - release
  - tooling
dependencies: []
parent_task_id: TASK-28
priority: high
type: chore
ordinal: 76000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Recheck the per-card cases before freezing the candidate. Keep red and green evidence, visible results, applicable AI behaviour and generated file checks with each fix.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 TASK-19, 26, 21, 25, 22, 20, 15, 16, 18, 23 and 24 all have their own proof.
- [ ] #2 Affected build checks pass, the documentation and Fixed entries match the changes, and only the intended files are committed.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Run the cases independently, resolve unexpected findings, check each writer and rerun any case affected by a later edit.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Pak test corrected in 5ecec326. Sight, Stonewall, reserve and AI cases have separate evidence on their own cards. The first early-rank correction conflicted with the unchanged stock ranks check. The replacement uses ability requirements and is awaiting a game run.
<!-- SECTION:NOTES:END -->
