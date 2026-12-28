---
id: TASK-19
title: Check fire from Wehrmacht Pak 38 and Pak 40 emplacements built by halftracks
status: Ready
assignee: []
created_date: '2026-12-28T09:47:03Z'
labels:
  - defences
dependencies: []
priority: high
type: bug
ordinal: 46000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Raw 1.1.0, defences --race axis --enemy-race allies. The crew was in each gun nest in 20261228T092615Z and T093017Z. Neither recorded a shot or damage within 100 simulation seconds against the target. Both matches completed without a fatal script error. Check firing arcs and line of sight before changing weapons.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Verify that each crew fires on a target in range and deals damage on a raw game, and distinguish a setup problem from a weapon problem.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [ ] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [ ] #3 The matching page under _Modding/docs and the line in docs/changes.md are part of the same commit
- [ ] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->
