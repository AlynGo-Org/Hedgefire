---
id: TASK-22
title: Check allied computer squads returning to posts in Stonewall Urban Battle
status: Done
assignee: []
created_date: '2026-12-28T11:35:35Z'
updated_date: '2026-12-30T02:02:09Z'
labels:
  - stonewall
dependencies: []
priority: medium
type: bug
ordinal: 49000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
On the raw game in 20261228T112241Z the pair returning to post missed the first time limit. In T112624Z the ally had ten of twelve squads back after the alarm. The engineer was 118 m from post and one tank 20 m away. The human squads were unaffected and both matches completed normally.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Verify the return after repairs and the return after an alarm on Urban Battle. Check where the delayed squads stop.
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
Trace repeat orders to obstructed posts. Retry nearby approaches when a vehicle stops short, without moving the assigned post or interrupting repairs. Recheck both the Urban Battle alarm and returns after repair.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
The T112241Z run also exceeded the initial post and repair time limits. T112624Z completed those steps successfully. Include both conditions in the investigation.

1.1.0 raw T165223Z passed but earlier traces show a tank fixed 36 m short across four samples and one at 20 m across six. A single green run cannot rule out a blocked route.

In Urban Battle 20261229T211102Z and 20261229T211410Z passed all 11 checks each. The engineer tried four and three alternative approaches. The post remains unchanged, only the approach to it changes. Both phases used the original time and distance limits.

Reviewed the Urban Battle alarm capture and in-game orders. In T211410Z both returned after 48.75 s, the alarm check passed after 20.75 s, and the person's squads moved 0.0 m. The Stonewall build and map checks passed. This change only affects computer teammates.
<!-- SECTION:NOTES:END -->
