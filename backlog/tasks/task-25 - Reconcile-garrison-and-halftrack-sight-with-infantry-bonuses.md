---
id: TASK-25
title: Reconcile garrison and halftrack sight with infantry bonuses
status: Done
assignee: []
created_date: '2026-12-28T17:38:31Z'
updated_date: '2026-12-30T03:10:37Z'
labels:
  - infantry
dependencies: []
priority: high
type: bug
ordinal: 52000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
T131014Z and T131211Z on 2026-12-28 measured US sniper sight at 127 m both inside a house and outside. Rifleman sight was 35 m in a halftrack and 55 m on foot. The house firing checks passed.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Measure ground, house and vehicle sight with the current modifiers and resolve the discrepancy with the documented bonus.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [x] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [x] #3 The matching page under _Modding/docs and the line in docs/changes.md are part of the same commit
- [x] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Measure changes on entering and leaving a structure and a half-track. Keep the house bonus confined to structures and prove visibility and firing in the game.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
20261229T170643Z passed 39 checks. Sniper sight 70 / 77 / 70 m on entry and exit. Riflemen 55 / 60.5 m in a building and 55 / 35 / 55 m on boarding and leaving a half-track. The transport remained at 35 m. Repeat after the final sight change.

20261230T021433Z-garrison_occupants passed 39/39 on the final revision. Add house and half-track captures to the existing test for the visual check, repeat and inspect them.

20261230T030501Z repeated 39/39 with the visual checkpoints. Reviewed the occupied house and transport screenshots. The script checked actual occupancy before each sight reading, including 35 m for both the passenger and the half-track. On foot the rifleman returned to 55 m.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
A house increases actual ground sight by 10 percent. A passenger receives neither stationary sight nor the house bonus. The shared rule and the sniper fix were checked with real shots and sight measurements.
<!-- SECTION:FINAL_SUMMARY:END -->
