---
id: TASK-1.9
title: How Assault's heroes grow by experience, and a proposal for Stonewall's units
status: Done
assignee:
  - '@claude'
created_date: '2026-12-26T10:19:02Z'
updated_date: '2026-12-26T10:59:39Z'
labels:
  - stonewall
  - units
dependencies: []
parent_task_id: TASK-1
priority: high
type: spike
ordinal: 10000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
In the operation Assault a hero takes a long row of upgrades while gaining experience. The owner wants the same for Stonewall: every unit that a person or a computer buys grows by its own experience in that manner. First the working of Assault is to be understood exactly, then the owner hears how it could be built and what is proposed, with questions, and decides.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 What a hero can take, when, how many times and at what price is written down from the game's own files
- [x] #2 A proposal says what it would mean for 132 units of four armies, for computer players and for a match between machines
- [x] #3 It is reconciled with the decision that health and damage stay those of a normal match, or that conflict is put to the owner
- [x] #4 The owner's decisions are recorded, and the building is a card of its own
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
**How Assault does it** (read on 2026-12-26 in `CoH/OPS/Archives`: `assault_sourdeval.scar` lines 2350 to 2420, `assault_veterancy.scar`, the 42 files `upgrade/push_*.rgd`):
- One hero a player. Experience = enemies killed + 3 for every building destroyed, counted for the player, so that it outlives the hero.
- 21 levels, at 3, 7, 11, 17, 23, 29, 37, 45, 54, 64, 75, 87, 100, 114, 129, 145, 162, 180, 199 and 219 points.
- Every level gives 5 munitions, which is the price of exactly one upgrade, and by itself 5 % more maximum health, a gold flash and a line in the event list; the level stands as a number above the hero.
- Four rows of upgrades: Armor 1 to 10 (each 10 % less damage taken), Weapon 1 to 10 (each 10 % more damage), Speed 1 to 10 (each 0.2 m a second), Grenade 1 to 3 (each 50 % more). All ten Weapon ranks together make 2.6 times the damage, all ten Armor ranks leave 35 %.
- Each class of hero has one passive ability besides (the medic heals, the heavy has more health, the sniper is more accurate).

**What the engine offers for Stonewall's units:** `Squad_GetKillCount` counts for each squad by itself, `UI_SetSquadSpecialLevel` puts a number above any squad, an upgrade of the squad carries modifiers that new men of the squad get too, and `Squad_HasUpgrade` tells every machine the same. Of the 132 units' cards all but the Pioneers' have a free cell on the first page.

**Proposal:** ten levels a squad by its own kills (a soldier 1, a vehicle or gun 3; at 3, 7, 12, 18, 25, 33, 42, 52, 63 and 75), the number above it, and one point a level that goes to the path the squad is on: Weapons, Armour, Speed or Skill. One button on its card shows the path and changes it; it begins with the path that suits the unit, so that a player who does nothing and a computer both get the good of it. The stars of the normal game stay beside it.

Put to the owner: how far it may touch health and damage, who chooses, and what becomes of a dead squad's level.

**Decided by the owner on 2026-12-26** (decision-1): 99 levels, slower than Assault; experience by the weight of what was destroyed or the damage dealt; each unit its own, lost with it; the stars' gifts become milestones of the levels; points spent by hand, computers for themselves. Built as TASK-1.11.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Assault's growth was read from the game's own files and is written on this card. The proposal for Stonewall was put to the owner with four questions; the answers are decision-1, the building is TASK-1.11.
<!-- SECTION:FINAL_SUMMARY:END -->
