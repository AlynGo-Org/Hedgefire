---
id: TASK-28
title: Release 1.2.0 with the combined changes and track the physical two-PC check
status: In Progress
assignee: []
created_date: '2026-12-29T16:38:33Z'
updated_date: '2027-01-02T10:02:32Z'
labels:
  - release
  - network
dependencies: []
documentation:
  - Hedgefire/Source/docs/release.md
priority: high
type: chore
ordinal: 55000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Resolve all 11 release failures in the approved order. Prove the fixes in the game and complete the full release checks.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 All reviewed gameplay cases pass with the intended behavior, including the AI and Stonewall.
- [x] #2 Test installation on a second Windows machine with a clean game and play a real two-machine match.
- [ ] #3 Verify and publish 1.2.0 after a full release run.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [ ] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [ ] #3 The matching page under _Modding/docs and the line in docs/changes.md are part of the same commit
- [ ] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
The owner requested a single public release including both sessions. Reconcile all changes and prepare, test and publish per docs/release.md. Verify the public download and playing copy. Keep the physical test separate and report its status.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Order approved: 19, 26, 21, 25, 22, 20, 15, 16, 18, 23, 24. Keep all machine, account and connection details private.

See TASK-28.1 through TASK-28.13 for the release stages, TASK-30 for recovery and board housekeeping. TASK-29 and its ten reports are deferred at the owner's request.

2026-12-30. Owner paused packaging and switched to the open board bugs. All eleven targeted fixes and local deployment checks are complete. No installer, upload or tag. Resume only on a fresh instruction to prepare a release.

2026-12-31. The number 1.1.1 went to the hotfix of TASK-28.16, released from v1.1.0 at the owner's word. This batch takes the next number; its changelog holds new features, so release.py makes it 1.2.0.

2027-01-01. The owner resumed the full release including the latest changes. The previous 1.1.1 was a network hotfix. Correct the candidate and publication numbers. Do not lose earlier physical PC work.

P000014 verified a fresh D drive installation with official upgrades, verified installer and a short physical two-PC match with a computer. The game used direct LAN. The clean signed base needed original media, so the match was run on an isolated local copy of the owner's working 2.602 installation. Group play remains on TASK-28.16.
<!-- SECTION:NOTES:END -->
