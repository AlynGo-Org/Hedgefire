---
id: TASK-28.9
title: Prove campaign play on the release candidate
status: Done
assignee: []
created_date: '2026-12-30T01:54:22Z'
updated_date: '2027-01-01T14:03:31Z'
labels:
  - release
dependencies:
  - TASK-28.7
parent_task_id: TASK-28
priority: high
type: chore
ordinal: 79000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Start Tiger Ace through the real menu in an isolated profile, reach Villers-Bocage and verify a movement order and convoy progression.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Record screenshots and logs showing play and no fatal errors on this candidate.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Adapt the existing isolated campaign harness to 1.2.0. Use only its own child game with a separate profile and window messages. Inspect the active objective, movement, logs and convoy count before writing evidence. Keep captures private.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Campaign harness prepared for 1.1.1 with the same process-specific input and isolated profile as the previous run. Run only on a verified candidate. This is preparation, no campaign result yet.

Paused at the owner's request on 2026-12-30. The preparation driver stopped during identity checking, before packaging. Only highlights.md was written in the 1.1.1 release folder. No candidate exists. Keep prior test evidence separate from any future build.

20270101T135636Z-campaign on the 1.2.0 raw candidate. Reviewed captures 06, 15, 21, 29 and 36. Tiger Ace, Villers-Bocage opened, Stop Vehicle Convoy active, Tiger moved twice on command and engaged the enemy. Convoy count fell from 13 to 12. Still running before the controlled close. The adapter reports one result row for its fatal scan. That row is pass, no fatal SCAR or AI error. All nine campaign checks passed. Evidence and logs retained separately from the scratch game.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Verified the opening engagement and movement in the campaign on the current digest. No mission-completion or sound claim.
<!-- SECTION:FINAL_SUMMARY:END -->
