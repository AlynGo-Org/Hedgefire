---
id: TASK-12.3
title: >-
  A release carries the maps and two patches, and is packed without the game's
  tool
status: In Progress
assignee: []
created_date: '2026-12-27T10:27:33Z'
updated_date: '2026-12-27T15:48:15Z'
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
- [x] #1 The packed mod holds every file byte for byte and runs in the game
- [x] #2 Both binaries come out bit for bit from the stock file and from 2.603, and foreign files are refused
- [ ] #3 All 86 maps are listed and load
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [ ] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [ ] #3 The matching page under Hedgefire/Source/docs and the line in CHANGELOG.md are part of the same commit
- [ ] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Check all map outcomes against their logs, repair the test setup and repeat affected load tests on a raw folder.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Initial raw run 6fa6ddd3e0fa gave 53 passes, 25 early exits, seven missing-art reports and one movement timeout. Autry run 20261227T122704Z-map_loads asked for four teams and the engine refused them.

The 2.602 and earlier build inputs reconstruct the pinned binaries, foreign files are rejected and packed archives are read back. Of the 25 early exits, 24 requested too many teams on four-seat maps. Gazala RR lacked its minimap. Import now supplies the matching four overviews after checking terrain equality. Runs 20261227T150314Z and 20261227T151641Z reached mission start on an isolated desktop but the simulation did not advance. Neither counts as passed.

The two startup failures were retested on a live Windows desktop. Gazala RR passed 20261227T153351Z-map_loads in 139 seconds and Autry passed 20261227T153402Z-map_loads in 130 seconds. Both screenshots show the terrain, bases and minimaps. The rest of the map round is running.
<!-- SECTION:NOTES:END -->
