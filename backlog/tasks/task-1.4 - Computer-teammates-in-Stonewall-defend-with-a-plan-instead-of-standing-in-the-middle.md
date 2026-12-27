---
id: TASK-1.4
title: >-
  Computer teammates in Stonewall defend with a plan instead of standing in the
  middle
status: Done
assignee:
  - '@claude'
created_date: '2026-12-26T10:19:00Z'
updated_date: '2026-12-26T18:23:00Z'
labels:
  - stonewall
  - computer-players
dependencies: []
documentation:
  - Hedgefire/Source/docs/stonewall.md
  - Hedgefire/Source/docs/ai-usage.md
parent_task_id: TASK-1
priority: high
type: enhancement
ordinal: 5000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The owner found the three teammates slow and dull: they kept their men in the middle of the map and neither attacked nor defended as they should. The computer is wanted to play Stonewall as an intelligent defender.

**Known.** Their men are led by the stock AI of a skirmish, which looks for points to capture and enemy bases to attack; Stonewall has neither. The mode only buys for them, sends a squad into a free special building and calls back those who leave the town.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Each teammate has a part of the town of its own, and together they cover every entrance of the wave that is coming
- [x] #2 Before a wave its men stand at that entrance in cover or in houses, machine guns and guns facing the road, tanks behind them
- [x] #3 When a place is attacked the nearest free squads and tanks of all teammates come to help, and go back afterwards
- [x] #4 A weakened squad goes back in time, is brought up to strength and returns; a damaged tank is repaired
- [x] #5 In a match of computers alone on Urban Battle the special buildings stand longer than on 2026-12-26 (all four until wave 8, three lost by wave 13)
- [x] #6 A person's teammates leave that person's squads and place alone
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
1. Of the game's own AI keep the tactics only; its strategy looks for points and bases that Stonewall does not have.
2. hedgefire_stonewall_ally.scar leads: entrances shared out, a post for every kind of unit, an alarm, retreat and refill, houses, missions.
3. The purse by what the next wave brings, with the new upgrades.
4. Whole matches headless, then the same match as on the morning of 2026-12-26 (four computers, Urban Battle) for comparison.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
**What the matches in the game showed** (2026-12-26, four computers on Urban Battle, wave 13 of 16; the case now writes a track of the battle, drawn from above by scripts/draw-stonewall-track.py):
- 20261226T140050Z: the lines stood at the end of each road, and the maps' roads lead on into the middle of the town. The church and the bank stood before the line and fell first. The line now stands 40 m before the first building a road comes near.
- 20261226T142547Z (lines before the houses): all four buildings whole until wave 12, one lost at wave 13, 202 enemies fallen, 49 squads left (this morning's match: three buildings lost, 160 fallen, 18 squads). The boss's rocket battery shelled the town from its camp and nobody went for it: strikes added.
- 20261226T144833Z (stonewall_allies): a weak squad went back but never filled up, and the engineers did not mend the tank beside them. probe_stonewall_wounded, 20261226T145548Z: the engine passes over a script's Cmd_ReinforceUnit for a computer's squad; Cmd_InstantReinforceUnit works; engineers mend only when ordered. Both rebuilt.

**The matches since** (Urban Battle, four computers, to wave 13): T150355Z showed one Sherman shooting two buildings down with twelve squads of infantry beside it, T151545Z and T152243Z that the game's own AI spent the manpower on random upgrades (its "add-ons") and that no tank came before wave 10. With armor counted apart, the way to tanks first and those purchases taken away: **T152845Z: 210 enemies fallen, 54 squads lost, 45 left, all four buildings standing at wave 13, all three missions done.** The computers' level is now the same on every machine of a network game (engine module 14; 20261226T161328Z).

**His own case on the final scripts:** stonewall_allies 20261226T163320Z, 10 of 10: every road of the coming wave has its line; 11 of 12 squads at their posts or in houses after 32 s; a squad with two men left goes back at once and is full after 21 s; a tank at 30 % is mended in 80 s; both return; seven attackers at the farthest building bring help in 12 s; the person's squads did not move. Red before: T144833Z, T150103Z (never filled up, never mended).

**The Castle War again**, on the final scripts (20261226T173151Z): all four buildings taken before the first wave and standing at wave 7, 95 enemies fallen, 13 squads lost. In the run before (T170253Z) a rush by a road outside the wave's list took the manor and the church's guard had entered the tower beside it: the fronts now cover every road on which an enemy comes, and a guard in the wrong house goes on to his own.

**Definition of done:** red before: four computers led by the game's AI (T071036Z), the wounded never filled up (T144833Z); green: stonewall_allies T171444Z, and whole matches on all five maps. docs/stonewall.md, "Computer teammates", with the table of the runs.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Computer teammates defend by a plan of the mode's own: lines before the houses, a post for every kind of unit, a guard in each special building, help where a place is attacked, strikes on what shells the town, the wounded filled up, tanks mended, a purse that saves for tanks. Four of them alone hold sixteen waves.
<!-- SECTION:FINAL_SUMMARY:END -->
