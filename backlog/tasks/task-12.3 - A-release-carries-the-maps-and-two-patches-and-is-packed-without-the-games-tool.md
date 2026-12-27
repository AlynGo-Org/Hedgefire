---
id: TASK-12.3
title: >-
  A release carries the maps and two patches, and is packed without the game's
  tool
status: Ready
assignee: []
created_date: '2026-12-27T10:27:33Z'
labels:
  - release
  - maps
  - engine
dependencies: []
documentation:
  - Hedgefire/Source/docs/plans/2026-12-27-one-repository-and-setup.md
parent_task_id: TASK-12
priority: high
type: feature
ordinal: 36000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Tasks 6 to 8: our own archive writer, patches in place of the two whole binaries, the 86 maps.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The packed mod holds every file byte for byte and runs in the game
- [ ] #2 Both binaries come out bit for bit from the stock file and from 2.603, and foreign files are refused
- [ ] #3 All 86 maps are listed and load
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [ ] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [ ] #3 The matching page under Hedgefire/Source/docs and the line in CHANGELOG.md are part of the same commit
- [ ] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->
