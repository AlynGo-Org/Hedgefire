---
id: TASK-8
title: The intro film's sound stays with its picture while the game loads
status: Ready
assignee: []
created_date: '2026-12-26T10:19:53Z'
updated_date: '2026-12-26T18:23:05Z'
labels:
  - sound
dependencies: []
documentation:
  - Hedgefire/Source/docs/intro.md
priority: low
type: bug
ordinal: 21000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Suspected, not confirmed: in runs without sound the film's first shot runs slow while the game loads and falls 2 to 5 seconds behind. If the player does not keep the picture on the sound, the shots' sounds come early.

**Why it is blocked.** It needs a person's ears at a normal start with the films on.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The owner has heard one normal start and said whether sound and picture agree
- [ ] #2 If they drift, the film starts only when the load no longer slows it
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Since 2026-12-26 the game's sound can be recorded without an ear (scripts/record-game-sound.cs, docs/runtime-testing.md, "Hearing what the game plays"), and pictures can be taken beside it, so that this no longer needs a person: a start with the films on, the first shots' times in both laid side by side.
<!-- SECTION:NOTES:END -->
