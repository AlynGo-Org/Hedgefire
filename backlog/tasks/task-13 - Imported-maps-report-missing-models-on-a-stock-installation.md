---
id: TASK-13
title: Imported maps report missing models on a stock installation
status: Ready
assignee: []
created_date: '2026-12-27T15:28:56Z'
updated_date: '2026-12-27T16:01:04Z'
labels:
  - maps
dependencies: []
priority: high
type: bug
ordinal: 40000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The first release test on a raw copy loaded the maps but reported missing assets on 4p_drekplaats, 6p_anapa, 6p_dubna, 6p_kiev, 6p_lyon, 6p_prokhorovka, 6p_tali_ihantala and 6p_voronezh. Reports in the initial 1.1.0 map results include 20261227T124024Z-map_loads and 20261227T131112Z-map_loads. Inspect screenshots before deciding what originates in a map or the mod.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Each of the eight maps loads on a raw game and the missing assets are fixed or the warnings explained with pictures.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [ ] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [ ] #3 The matching page under _Modding/docs and the line in docs/changes.md are part of the same commit
- [ ] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Confirmed in 20261227T154825Z-map_loads on Drekplaats. All four starting bases, 26 points and AI movement passed. The log names brick_2x2_windmill_01. Clean exit with one missing-art failure.
<!-- SECTION:NOTES:END -->
