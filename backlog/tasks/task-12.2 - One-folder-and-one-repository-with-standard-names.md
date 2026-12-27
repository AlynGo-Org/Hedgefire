---
id: TASK-12.2
title: One folder and one repository with standard names
status: Done
assignee: []
created_date: '2026-12-27T10:27:32Z'
updated_date: '2026-12-27T16:02:06Z'
labels:
  - tooling
  - documents
dependencies: []
documentation:
  - Hedgefire/Source/docs/plans/2026-12-27-one-repository-and-setup.md
parent_task_id: TASK-12
priority: critical
type: chore
ordinal: 35000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Tasks 3 to 5: the kit in Hedgefire/Source, one module for places, mod, local, tests, one changelog, an index of the documents, the rules in the repository.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 In the game folder only Hedgefire and what has to be in the root is ours
- [x] #2 Every check, every unit test and three runtime cases pass after the move
- [x] #3 CHANGELOG.md is the one list of changes and AGENTS.md holds the release rule
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [ ] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [ ] #3 The matching page under Hedgefire/Source/docs and the line in CHANGELOG.md are part of the same commit
- [ ] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Verify the moved paths, kept archives, checks and repeatable cleanup rules.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Three passes after the move: 20261227T111629Z-smoke, 20261227T111803Z-garrison_repair, 20261227T111936Z-stonewall_units. Corrected the two tool shortcuts and an error message that assumed a test patch was inside the kit. Rechecking the full script suite.

All 48 builder checks and the deployment check passed. All 35 original script suites passed across the reruns. One archived comparison was skipped. The damaged optional LAN library case timed out in two runs on the input desktop and passed on a separate desktop. All 251 Core and 49 UI checks passed. The public page includes fresh screenshots.

Final sweep in the isolated desktop passed all 36 script test files. Of 559 cases, 558 passed and one comparison to an archived tool was skipped. All 300 .NET tests passed. A second checkout rebuilt the identical payload. Combined with the deployment check, 48 builder checks and three named game runs, this verifies the move.
<!-- SECTION:NOTES:END -->
