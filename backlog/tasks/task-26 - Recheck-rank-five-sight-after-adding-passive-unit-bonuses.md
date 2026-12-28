---
id: TASK-26
title: Recheck rank five sight after adding passive unit bonuses
status: Ready
assignee: []
created_date: '2026-12-28T17:38:32Z'
labels:
  - veterancy
dependencies: []
priority: high
type: bug
ordinal: 53000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
In T130225Z and T130435Z the Sherman and US machine gun measured 82.5 m and the sniper 127 m. In T121606Z and T121833Z the Panzer IV measured 82.5 m, the MG42 72.5 m and the sniper 127 m. Existing assertions use earlier base values. Check the interaction of stationary bonuses and rank effects before changing gameplay.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Document the intended base and rank effects for each unit and prove their actual combined sight in both army cases.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [ ] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [ ] #3 The matching page under _Modding/docs and the line in docs/changes.md are part of the same commit
- [ ] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->
