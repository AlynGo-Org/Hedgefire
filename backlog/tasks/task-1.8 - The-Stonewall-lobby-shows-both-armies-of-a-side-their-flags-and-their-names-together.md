---
id: TASK-1.8
title: >-
  The Stonewall lobby shows both armies of a side: their flags and their names
  together
status: Done
assignee:
  - '@claude'
created_date: '2026-12-26T10:19:02Z'
updated_date: '2026-12-26T18:23:02Z'
labels:
  - stonewall
  - lobby
  - art
dependencies: []
parent_task_id: TASK-1
priority: medium
type: enhancement
ordinal: 9000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The two armies of a side are one in this mode, and the lobby still shows one flag and one name. The owner suggests to join the flags and the names so that players understand what they get.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 In a Stonewall lobby a defender's army reads and shows as both armies of that side, and so does the enemy's
- [x] #2 The ordinary lobby and the other two operations show what they always did
- [x] #3 A guest sees the same as the host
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
Built together with TASK-1.1 in the executable (version 6): the stock game's own double flags and the names "Americans + British" and "Wehrmacht + Panzer Elite", only with Hedgefire's module and only on a Stonewall map. docs/game-options.md, "The lobby's places".

**Two machines:** 20261226T161328Z-lan-plain-stonewall, pictures lobby-host and lobby-guest: "Americans + British" and "Wehrmacht + Panzer Elite" with their split flags, the same on both.

**The other lobbies:** the ordinary lobby 20261226T170010Z-lobby, and by clicks in the front end the lobbies of Assault (Allies and Axis, the US flag) and Panzerkrieg (Allies and Axis, the split flag that the stock game has there): as they always were.

**Definition of done:** before: one flag and one name (front-end session of 08:24). After: 20261226T161328Z and T165449Z on both machines.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
The Stonewall lobby shows "Americans + British" and "Wehrmacht + Panzer Elite" with the stock game's double flags; every other lobby is as it was.
<!-- SECTION:FINAL_SUMMARY:END -->
