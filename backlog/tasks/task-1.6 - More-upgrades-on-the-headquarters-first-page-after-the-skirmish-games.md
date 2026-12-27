---
id: TASK-1.6
title: More upgrades on the headquarters' first page, after the skirmish game's
status: Done
assignee:
  - '@claude'
created_date: '2026-12-26T10:19:01Z'
updated_date: '2026-12-26T18:23:01Z'
labels:
  - stonewall
  - headquarters
dependencies:
  - TASK-1.5
parent_task_id: TASK-1
priority: medium
type: feature
ordinal: 7000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
With the units gone from the first page there is room. The owner asks for more upgrades there, with the skirmish game as the source of ideas, to make the mode more attractive.

Health and damage stay those of a normal match: what an upgrade gives has to be something the normal game gives too.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The first page offers more upgrades than the four lines and the capacity, each with a clear use in this mode
- [x] #2 Every one is an upgrade the skirmish game has, or built from one, and none changes health or damage beyond what the normal game's research does
- [x] #3 Each says in its text what it does here and what it costs
- [x] #4 Computer teammates buy them too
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
Beside the capacity and the four lines, after the skirmish game's buildings: the arsenal (what its armories research, step by step), the supply line (its Supply Yard: more income), the drill school (units begin at a higher level, TASK-1.11) and the field services (medics and mechanics at the headquarters). The computers' purse buys them too (hedgefire_stonewall_ally.scar, next_step).
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
**Proof.** Nine upgrades with steps: Capacity, Supply Line, Infantry Training, Weapons Depot, Motor Pool, Armor Command, Arsenal (the skirmish armories' researches), Drill School, Field Services. Bought by clicks with their prices in stonewall_panel 20261226T141016Z; each tooltip says what the step brings. The computers' purchases: T152845Z.

**Correction:** in T152845Z the computers bought the supply line, the four lines and capacity, but not once the Drill School, the Field Services or the Arsenal: tanks took their place in the order. The order is being balanced; criterion 4 stays open until a match shows them bought.

**Criterion 4 proved** by 20261226T164011Z: by the end the four computers had bought steps of the four lines, the supply line, the Drill School, the Field Services, the Arsenal and capacity.

**Definition of done:** before: five upgrades, the four lines and the capacity (20261226T022258Z, picture 01-card). After: the runs above.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Nine upgrades with steps on the first page. New: the Arsenal (the skirmish armories' researches), the Drill School (units bought afterwards begin three levels higher) and the Field Services (medics, mechanics, a wider reach).
<!-- SECTION:FINAL_SUMMARY:END -->
