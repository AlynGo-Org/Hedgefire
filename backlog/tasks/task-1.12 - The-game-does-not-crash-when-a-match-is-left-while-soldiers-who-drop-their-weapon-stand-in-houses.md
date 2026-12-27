---
id: TASK-1.12
title: >-
  The game does not crash when a match is left while soldiers who drop their
  weapon stand in houses
status: Done
assignee:
  - '@claude'
created_date: '2026-12-26T15:46:47Z'
updated_date: '2026-12-26T18:23:03Z'
labels:
  - engine
  - stonewall
dependencies: []
documentation:
  - Hedgefire/Source/docs/runtime-testing.md
parent_task_id: TASK-1
priority: high
type: bug
ordinal: 25000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Found on 2026-12-26 at the end of a test match: the game closed with an error as it was left. Volkssturm, Stormtroopers, Panzerjaegers, Rangers, Assault Squads and others put their weapon on the ground as they die (copied from Blitzkrieg). As a match is left the engine deletes its houses, the soldiers inside die with them, and the action asked a world that makes nothing any more for the weapon.

**What a player sees:** the game closes to the desktop when a match is quit or ends while such a squad stands in a house. In every kind of match, since those weapon drops came.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A case that leaves a match with such squads in houses fails before the change and passes after it, for both sides
- [x] #2 Soldiers who die in a match still drop their weapon
- [x] #3 The engine module is built from the stock one with its tests passing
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
**Cause:** dumps of 20261226T152845Z (the end of a match) and T154339Z (the case) name SimEngine.dll+0x691d4: SpawnEntityAction (0x101E3510) hands on the 0 that EntityManager::CreateEntity gives while the world is being deleted.
**Red:** stonewall_leave 20261226T154339Z ended with 0xFFFFFFFD. **Green** with module version 13 (scripts/templates/leaving-world.asm): 20261226T154757Z (Wehrmacht), T154945Z (US). 37 tests of the module.

**Criterion 2** needs a soldier who dies in the open and leaves his weapon: the module's change touches only the case where the engine made nothing; in the matches since (20261226T164011Z and others) soldiers died by the hundred. A picture of a weapon on the ground is still to be taken.

**Criterion 2:** stonewall_leave 20261226T173037Z: eight squads killed in the open leave five Panzerschrecks on the ground (picture weapons), and the match is left without an error with four such squads in houses.

**Definition of done:** red 20261226T154339Z, green T154757Z, T154945Z, T173037Z. It concerns every kind of match and every player.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
The engine module (version 14) ends the action of a dropped weapon when the world gives none because it is being deleted. Soldiers who fall in a match still leave their weapon.
<!-- SECTION:FINAL_SUMMARY:END -->
