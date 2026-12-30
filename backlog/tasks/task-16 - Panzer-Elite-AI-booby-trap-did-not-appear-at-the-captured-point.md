---
id: TASK-16
title: Panzer Elite AI booby trap did not appear at the captured point
status: Done
assignee: []
created_date: '2026-12-28T07:19:13Z'
updated_date: '2026-12-30T02:53:24Z'
labels:
  - ai
dependencies: []
priority: high
type: bug
ordinal: 43000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
On raw 1.1.0 run ai_orders --enemy-race axis_panzer_elite --win-condition zannihilate. In 20261228T070304Z and 20261228T071038Z no booby trap entity was detected within ten metres of the point in 150 simulation seconds. Both matches completed with exit 0 and no fatal script or art error. Verify node requirements, the order and actual placement.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A raw test confirms the trap is placed with the intended doctrine and verifies its effect.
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
Check ownership, upgrades, target, activation, completed charge and detonation in the original Panzer Elite game.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
The earlier phase granted Tank Destroyer, an explicit exclusion of the Scorched Earth point trap. Removed the conflicting doctrine in the test, checked both required upgrades and commanded a capture. In 20261229T171512Z the charge appeared after 18.25 s and the captors took damage after 3.5 s. Full case pending.

Full 20261230T014956Z placed the charge after 18.25 s and hit the capturing infantry 3.25 s into the attempt. Focused 20261230T021659Z placed it after 17.75 s and hit infantry 5.25 s into the attempt. Both ran with the Scorched Earth prerequisites and without the conflicting tree.

20261230T024206Z-ai_orders passed 190/190. With both Scorched Earth requirements satisfied the charge was laid after 17.5 s, and the capturing infantry took damage after 4 s. The captured point and incoming squad were checked in game.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Isolated the trap test from the conflicting Tank Destroyer doctrine. Require both the charge and its effect on real captors.
<!-- SECTION:FINAL_SUMMARY:END -->
