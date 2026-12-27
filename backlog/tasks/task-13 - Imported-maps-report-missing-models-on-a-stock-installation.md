---
id: TASK-13
title: Imported maps report missing models on a stock installation
status: Done
assignee: []
created_date: '2026-12-27T15:28:56Z'
updated_date: '2026-12-27T21:21:46Z'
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
- [x] #1 Each of the eight maps loads on a raw game and the missing assets are fixed or the warnings explained with pictures.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [x] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [x] #3 The matching page under _Modding/docs and the line in docs/changes.md are part of the same commit
- [x] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Confirmed in 20261227T154825Z-map_loads on Drekplaats. All four starting bases, 26 points and AI movement passed. The log names brick_2x2_windmill_01. Clean exit with one missing-art failure.

Reviewed all eight game screenshots. The six other maps show terrain at spawn, though reports include a windmill, vehicles and a gun mount. Dubna 20261227T160536Z and Kiev 20261227T160834Z show pink ground and placeholder scenery. The supplied archives have no matching snow tiles or winter trees. All eight reached gameplay and exited cleanly. The warnings still count as failures.

The owner supplied the second Blitzkrieg installation under Company of Heroes Relaunch. Take missing Blitzkrieg dependencies from that installation and verify them on a raw copy. Its 76 archive indexes contain the MG42 mount and smoke object, but no matching snow tiles, winter vegetation or Soviet vehicles.

The second supplied BKArt archive yielded seven runtime files, checked byte for byte. The independent stock test 20261227T205257Z on Dubna drew normal ground but still had one yellow box, despite the old green log check. The design log shows missing scenery definitions. BKAttrib supplies the MG42 bunker prop on Lyon. Check the design log and ground materials as well as the model list.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Stock tests with complete terrain and no missing object definitions passed on Dubna 20261227T210015Z, Kiev T210237Z, Lyon T210501Z, Anapa T210915Z, Voronezh T211118Z, Prokhorovka T211335Z and Tali-Ihantala T211540Z. The first replacement windmill existed only on low detail. Drekplaats T211814Z passed using the one in both detail archives. The game screenshots were reviewed and all AI bases sent squads. Eight files were extracted from the supplied Blitzkrieg archives. Seven maps reference available scenery, including grass in place of snow. Details in docs/map-making.md.
<!-- SECTION:FINAL_SUMMARY:END -->
