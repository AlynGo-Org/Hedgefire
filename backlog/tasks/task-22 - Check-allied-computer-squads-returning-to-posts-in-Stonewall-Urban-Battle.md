---
id: TASK-22
title: Check allied computer squads returning to posts in Stonewall Urban Battle
status: Ready
assignee: []
created_date: '2026-12-28T11:35:35Z'
updated_date: '2026-12-28T11:37:18Z'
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
- [ ] #1 Verify the return after repairs and the return after an alarm on Urban Battle. Check where the delayed squads stop.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [ ] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [ ] #3 The matching page under _Modding/docs and the line in docs/changes.md are part of the same commit
- [ ] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
The T112241Z run also exceeded the initial post and repair time limits. T112624Z completed those steps successfully. Include both conditions in the investigation.
<!-- SECTION:NOTES:END -->
