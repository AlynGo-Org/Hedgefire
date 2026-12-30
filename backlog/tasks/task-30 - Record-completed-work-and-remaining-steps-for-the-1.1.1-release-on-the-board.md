---
id: TASK-30
title: Record completed work and remaining steps for the 1.1.1 release on the board
status: Done
assignee: []
created_date: '2026-12-30T01:52:52Z'
updated_date: '2026-12-30T01:57:02Z'
labels:
  - documents
  - release
dependencies: []
priority: high
type: chore
ordinal: 67000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The owner requires a card before each task begins. Reconcile the existing release cards with completed work, active investigations, pending tests, the outage and the remaining release steps. Make test evidence and blockers visible without publishing any private data.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Each active and planned work item has a card and a verifiable outcome. Record what already happened with its evidence and separate unverified changes from completed work.
- [x] #2 Verify the board is accessible after restart and the ten deferred reports with three images remain separate from this release.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [x] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [x] #3 The matching page under _Modding/docs and the line in docs/changes.md are part of the same commit
- [x] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Review existing cards, add missing release and recovery steps, record previous run IDs and identify outstanding proofs. Use the board before each new task.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Mapped earlier work to TASK-28.1 through TASK-28.13 and TASK-30.1 through TASK-30.3. Reconciled the existing 1.1.0 history on TASK-4 and TASK-12. Preserve previous evidence on the original issue cards. TASK-29 and its ten children stay outside the release.

2026-12-30. Verified the service and parent links via the board API. The prior release stays on TASK-4, TASK-12 and TASK-27. The release work has 14 child cards including the command page investigation discovered while replaying the tests. TASK-30.1 to TASK-30.4 record board recovery, deferred requests, project instructions and local privacy. Gameplay proof belongs to each issue, not this administrative card.
<!-- SECTION:NOTES:END -->
