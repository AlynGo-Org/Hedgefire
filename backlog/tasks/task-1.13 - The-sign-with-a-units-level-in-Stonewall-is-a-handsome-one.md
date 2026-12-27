---
id: TASK-1.13
title: The sign with a unit's level in Stonewall is a handsome one
status: Done
assignee:
  - '@claude'
created_date: '2026-12-26T20:23:56Z'
updated_date: '2026-12-26T22:35:17Z'
labels:
  - stonewall
  - art
  - units
dependencies: []
documentation:
  - Hedgefire/Source/docs/stonewall.md
parent_task_id: TASK-1
priority: high
type: enhancement
ordinal: 27000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The owner, 2026-12-26: "I do not like the design of the number with the units' level below their icon in Stonewall. Please make a more beautiful one." Today it is the engine's own box for Assault's heroes: a black rectangle with a yellow line and a plain white number beside the unit's sign, over every unit from level 1 on.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The level stands in a sign that belongs to the family of the game's own badges and of the units' signs, and the owner likes it
- [x] #2 It is easy to read from 1 to 99 at the size it has in a match, on bright and dark ground, for one's own units, a teammate's and in the selection
- [x] #3 It does not cover the unit's sign, its health bar or the marks beside them
- [x] #4 Assault, which draws its heroes' level with the same part of the engine, and the ordinary game look as they did
- [x] #5 A match between two machines stays in step
- [x] #6 The shield carries one star more at each of the levels 5, 10, 20, 30 and 40, and the stars can be counted at the size they have in a match
- [x] #7 It stands in the middle under the unit's sign, not beside it
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [x] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [x] #3 The matching page under Hedgefire/Source/docs and the line in CHANGELOG.md are part of the same commit
- [x] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
**The owner's choice, 2026-12-26**, from three designs laid over real pictures at their true size (medal, shield, plate): the **shield**, with two changes: a star on it for every step that gives a unit what the five stars used to give (levels 5, 10, 20, 30, 40), and its place nearer the middle; they do not like where it stands now.

**Built:** 99 pictures (scripts/level_signs.py, settings `sign` of config/stonewall-levels.json); a hidden widget for them in both screens of decorators, one for squads and one for vehicles (scripts/lib/level-sign.js); and the engine module, version 15, which shows it with the picture of the level where the mode's script asks for it (scripts/templates/level-sign.asm). docs/stonewall.md, "The sign of a level".

**Found on the way:** the first form put the picture into the stock box itself, and the page said that Assault keeps its box. It did not: a hero bought from the bunker had a shield too, with stars that mean nothing there. Now the stock box is untouched, the script adds 100 to a level of Stonewall's, and only that shows the shield. Assault's hero and Panzerkrieg's tank have the black box with the yellow line again (sessions through the real lobby, looked at as pictures).

**Seen in the game:** stonewall_signs, ten levels side by side: 20261226T205134Z showed BAD UI (the engine takes the name from art\\ui, not art\\ui\\ingame); T205706Z, T205817Z, T210116Z on brown ground, T210220Z on snow (the stars have a dark edge for it), T212709Z with a little more room under the icon, and in the final form T214909Z (Wehrmacht) and T221036Z (US; also three squads in one house, over which the mod's small signs stand and no shield). The runner's own check for missing pictures had not noticed the first one; it does now. A teammate's units: pictures of 20261226T211259Z-lan-plain-stonewall. Two copies of the game in a network match on the final module: 20261226T215732Z-lan-plain-stonewall, in step.

**Without the game:** 41 tests of the engine module, 12 matches of the scripts, the checks of the builds touched.

**Definition of done:** before: the box of 20261226T160535Z, picture 03. The owner chose the design from three and has pictures of the running game; the first criterion waits for their word on them.

**The owner, 2026-12-27**, with the picture of the running game before them: "it is good".
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
The level of a unit stands in a shield in the middle under its sign: a star for each of the levels 5, 10, 20, 30 and 40, a rim of steel, bronze, silver or gold, and another ground from 50, 75 and at 99. Assault and Panzerkrieg look as they always did.
<!-- SECTION:FINAL_SUMMARY:END -->
