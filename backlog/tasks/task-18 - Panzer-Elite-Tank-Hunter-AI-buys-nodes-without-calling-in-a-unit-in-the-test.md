---
id: TASK-18
title: Panzer Elite Tank Hunter AI buys nodes without calling in a unit in the test
status: Done
assignee: []
created_date: '2026-12-28T09:47:03Z'
updated_date: '2026-12-30T02:34:39Z'
labels:
  - ai
dependencies: []
priority: high
type: bug
ordinal: 45000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Raw 1.1.0, company_commanders_ai --enemy-race axis_panzer_elite --part pe_tank_destroyer. In 20261228T091539Z and T091842Z the opponent selected Tank Hunter and bought nodes. In the last run it had all 16 by minute nine. The ten-minute observation registered no call-in. Both games ended normally. Check the list of recognised squads and the AI choice before adjusting gameplay.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A raw test records a valid use of a Tank Hunter unlock and identifies the observed unit or explains a mistaken expectation.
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
Identify the Tank Hunter choices the AI buys, trace when a call-in is valid, and show the actual unit in a skirmish.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
The existing scenario grants resources and nodes but the old end inventory had only HQ, no Panzer-Jaeger Kommand. The target vehicles are built from a production menu. Verify the relevant node and factory, provide a vehicle population allowance and measure which vehicle the AI actually obtains.

20261230T015744Z passed all five checks. With Panzer-Jaeger Kommand and 25 vehicle cap, the AI researched all 16 nodes and produced two Hetzers at 93 and 336 seconds. Neither was granted by the test. The stock call-in expectation was incorrect.

20261230T022912Z repeated the full 600 s case. The AI bought all 16 nodes and produced three Hetzers at 195, 263 and 384 s. The factory exit is visible in the capture. Both runs passed 5/5, and the vehicle blueprint is recorded in the log.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Supplied the missing vehicle factory and population room to the Tank Hunter test. It now requires an actual vehicle built by the AI. No vehicle was granted by the test.
<!-- SECTION:FINAL_SUMMARY:END -->
