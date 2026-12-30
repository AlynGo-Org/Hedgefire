---
id: TASK-28.6
title: Verify the gameplay fixes and rebuild every affected layer
status: Done
assignee: []
created_date: '2026-12-30T01:54:20Z'
updated_date: '2026-12-30T03:30:40Z'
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
- [x] #1 TASK-19, 26, 21, 25, 22, 20, 15, 16, 18, 23 and 24 all have their own proof.
- [x] #2 Affected build checks pass, the documentation and Fixed entries match the changes, and only the intended files are committed.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Run the cases independently, resolve unexpected findings, check each writer and rerun any case affected by a later edit.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Pak test corrected in 5ecec326. Sight, Stonewall, reserve and AI cases have separate evidence on their own cards. The first early-rank correction conflicted with the unchanged stock ranks check. The replacement uses ability requirements and is awaiting a game run.

2026-12-30. All 14 targeted build, reference, inventory and icon checks passed after the stock-rank, reserve and officer-order edits. Game checks continue. TASK-19 and TASK-22 have before and after results.

2026-12-30. All 14 affected builder and asset checks passed in local/111-allfix-checks.txt. New in-game repeats are running on the isolated installation, one game at a time. Follow the individual cards for results.

All eleven targeted cases passed on the isolated installation. Commits 5ecec326, 782af83c, ae332fbc, 2c4f3012, 6ea63fe4, 839b9d2d and e260c279 include documentation and Fixed entries. The full headless run passed 50 checks. manage.py deployed 9,151 mod files, retired none, preserved the original executable and returned zero problems on verification.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Each of the eleven gameplay cards has in-game evidence, including the split between actual gameplay corrections and test setup defects. Deployment verified. The full clean release suite is a separate step.
<!-- SECTION:FINAL_SUMMARY:END -->
