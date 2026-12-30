---
id: TASK-8
title: The intro film's sound stays with its picture while the game loads
status: In Progress
assignee: []
created_date: '2026-12-26T10:19:53Z'
updated_date: '2026-12-30T13:56:44Z'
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

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Check the intro timing using the project's own windowed film test. Compare the game process audio events and captured frames during startup, without changing system volume or recording other apps. Keep owner confirmation separate from automated observations.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Since 2026-12-26 the game's sound can be recorded without an ear (scripts/record-game-sound.cs, docs/runtime-testing.md, "Hearing what the game plays"), and pictures can be taken beside it, so that this no longer needs a person: a start with the films on, the first shots' times in both laid side by side.

The owner allows windowed tests with recording restricted to the test process. Compare behaviour with sound on and avoid inferring drift solely from a silent boot.

T085640Z, timestamped in-game captures from PrintWindow show first picture at about 95 s since launch under heavy load. The first shot changed after about 2.8 seconds. Audio was muted by the Windows application mixer. This is inconclusive on drift. See TASK-34.5.
<!-- SECTION:NOTES:END -->
