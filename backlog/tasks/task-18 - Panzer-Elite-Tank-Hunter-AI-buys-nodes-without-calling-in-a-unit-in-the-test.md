---
id: TASK-18
title: Panzer Elite Tank Hunter AI buys nodes without calling in a unit in the test
status: Ready
assignee: []
created_date: '2026-12-28T09:47:03Z'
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
- [ ] #1 A raw test records a valid use of a Tank Hunter unlock and identifies the observed unit or explains a mistaken expectation.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [ ] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [ ] #3 The matching page under _Modding/docs and the line in docs/changes.md are part of the same commit
- [ ] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->
