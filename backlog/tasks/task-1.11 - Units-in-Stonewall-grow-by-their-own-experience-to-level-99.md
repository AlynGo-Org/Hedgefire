---
id: TASK-1.11
title: Units in Stonewall grow by their own experience, to level 99
status: Done
assignee:
  - '@claude'
created_date: '2026-12-26T10:59:39Z'
updated_date: '2026-12-26T18:23:03Z'
labels:
  - stonewall
  - units
  - computer-players
dependencies:
  - TASK-1.9
documentation:
  - Hedgefire/Source/docs/stonewall.md
  - Hedgefire/Source/docs/veterancy.md
parent_task_id: TASK-1
priority: high
type: feature
ordinal: 24000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Decided by the owner on 2026-12-26 (decision-1), after the working of Assault's heroes was laid open (TASK-1.9): every unit a person or a computer buys grows by what it does itself. It makes keeping a unit alive worth something, and gives a long match a second thread besides the headquarters.

**Terms.** 99 levels, slower than Assault's. Experience by the weight of what was destroyed or by the damage dealt, never by the number of kills. A unit's experience is its own and dies with it. The five stars and what they gave are merged into the levels as milestones. Points are spent by hand as in Assault, by computers for themselves.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A unit gains experience by the worth of what it destroys: a tank brings clearly more than a squad of riflemen, in a measured case for infantry, a gun and a tank
- [x] #2 Its level stands above it as a number up to 99, and rising is seen and heard; a unit of level 1 has exactly the normal game's health and damage
- [x] #3 Points are spent on the unit itself on Weapons, Armour, Speed or Skill, with what a point gives said in the button's text, and several selected units can be served at once
- [x] #4 Every gift of the stars, of all four armies, comes at a level of its own, and no stars show in this mode
- [x] #5 Computers spend their units' points sensibly by the kind of unit
- [x] #6 A unit that is lost loses its level; the next one begins at 1
- [x] #7 A match between two machines stays in step, and a match of four with some eighty units keeps its pace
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
1. The engine's own experience as the measure (probe_squad_experience: a soldier 1, light vehicle 3 to 5, tank 10).
2. The copies keep the five ranks with thresholds out of reach and hidden marks; the script gives a rank at levels 5, 10, 20, 30, 40.
3. Forty rank upgrades of four paths that ask for a point and take it; four buttons of their own beside the unit's picture.
4. Three gifts past the stars (50, 75, 99); the drill school's higher start.
5. stonewall_levels in the game, whole matches headless.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
**Proof.** stonewall_levels: US 20261226T160535Z, Wehrmacht T135613Z, 26 of 26 each: 1 for a man, 10 for a tank; level 1 has the normal game's health (330, 636, 700, 555); points by clicks on one unit and on several; the five ranks at levels 5 to 40, for units without stars too; the gifts of 50, 75 and 99; 99 is the end; a computer spends all. A lost unit takes its level along (the record goes with the squad). In play: the best of four computers' units reached 33 by wave 13 (T152845Z).

**Two machines and a computer:** 20261226T161328Z: both people spent two points by clicks (level 11), 48 units with 261 levels at the end, every line of both logs the same, no sync error, 8.0 of 8 frames a second on both.

**Criterion 7:** two machines: 20261226T161328Z in step to the end, 8.0 of 8 frames a second on both. Four computers on The Castle War (T173151Z): 78 units at once, 51 of the defenders and 27 enemies, and 836 seconds of the game in 372 of the clock with the loading; the whole match on Dawnville (T164011Z) with up to 61 squads of the defenders: 2266 seconds in 600.

**On the final files:** two machines 20261226T175832Z. **Definition of done:** a new thing, so nothing could fail before; the game's own experience was measured first (probe_squad_experience). docs/stonewall.md, "The levels"; docs/veterancy.md.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Every unit of a person or a computer grows to level 99 by the worth of what it destroys and loses it with its life; a point every third level for Weapons, Armor, Speed or Skill, spent by hand (by computers at once); the stars' gifts at levels 5, 10, 20, 30 and 40; three more at 50, 75 and 99.
<!-- SECTION:FINAL_SUMMARY:END -->
