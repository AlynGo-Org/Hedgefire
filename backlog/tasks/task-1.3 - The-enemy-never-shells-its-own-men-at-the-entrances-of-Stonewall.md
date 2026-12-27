---
id: TASK-1.3
title: The enemy never shells its own men at the entrances of Stonewall
status: Done
assignee:
  - '@claude'
created_date: '2026-12-26T10:19:00Z'
updated_date: '2026-12-26T18:22:59Z'
labels:
  - stonewall
dependencies: []
parent_task_id: TASK-1
priority: high
type: bug
ordinal: 4000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Before the enemy enters, shells fall near the entrance. Now and then they fall on the enemy itself, as if it were wounding its own men; the owner takes it for two things happening at once that should not.

One suspect to look at first: the player's own reward, the battery that shells the next three waves' assembly areas. The owner had chosen it in wave 5. If that is it, the game has to say clearly whose shells these are.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 What fell on the enemy in the owner's match is known and written down, with the place in the script
- [x] #2 Shells of the enemy fall before its men are there, or where the players' men stand, never on a place where its own squads are
- [x] #3 Shells of the players' own reward or tools are announced and marked so that nobody takes them for the enemy's
- [x] #4 The headless matches count shells that land within their own side's squads, and find none
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [x] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [x] #3 The matching page under Hedgefire/Source/docs and the line in CHANGELOG.md are part of the same commit
- [x] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
1. Find what fell on the enemy in the owner's match: the script's shells (waves, events, bosses, the reward's battery, the Gunner's tool) and the enemy squads' own barrages.
2. Every shell of the enemy asks whether his own men stand there; the opening barrage falls before they enter.
3. The headless engine counts shells on a side's own men; whole matches must find none.
4. In the game: stonewall_events on both sides.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
**What it was.** Three things fell where the enemy's men were: the barrage that opens a wave came down while his first squads already walked through the entrance; his mortars and rockets chose the place with the most defenders without looking who else stood there; and the players' own reward battery shells the assembly area of a wave without a word, which looked like the enemy's own fire.
**What changed** (hedgefire_stonewall_waves.scar, _enemy.scar, _town.scar): the opening barrage falls first and the squads of that road enter after it; `SW.OwnMenNear` is asked before every shell and barrage; the reward's battery and the Gunner's tool announce themselves with a message and a mark on the map; a mission's squad that waits for its friends is no target (`waits`), and its truck cannot be hurt before it sets off.

**Proof.** The cause: SW.OpeningBarrage shelled the roads' beginnings while the wave's men already stood there, and the plain mortars and rocket launchers aimed at a fight without asking who stood in it (hedgefire_stonewall_waves.scar, _enemy.scar; docs/stonewall.md). Now the barrage falls only where defenders wait and the men enter 18 seconds later; every shell asks once more as it is fired whether its own men are within 20 metres, an aimed barrage within 24. The players' battery and the gunner's strike say what they are, with the place marked. Seen: stonewall_events 20261226T160102Z, 71 of 71 checks (every boss, event and mission). The twelve matches without the game count own shells and find none.

**Definition of done:** with the guard against own shells taken out on a copy, a match without the game (axis, two players, seed 8) counts nine rockets on the enemy's own men and fails; with it the same match counts none.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
The enemy's opening barrage falls before his men enter and only where defenders wait; every shell asks as it is fired whether its own men are near. The players' own battery and the Gunner's strike say what they are and mark the place.
<!-- SECTION:FINAL_SUMMARY:END -->
