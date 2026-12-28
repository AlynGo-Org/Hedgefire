---
id: TASK-16
title: Panzer Elite AI booby trap did not appear at the captured point
status: Ready
assignee: []
created_date: '2026-12-28T07:19:13Z'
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
- [ ] #1 A raw test confirms the trap is placed with the intended doctrine and verifies its effect.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [ ] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [ ] #3 The matching page under _Modding/docs and the line in docs/changes.md are part of the same commit
- [ ] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->
