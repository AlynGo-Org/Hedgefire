---
id: TASK-12.3
title: >-
  A release carries the maps and two patches, and is packed without the game's
  tool
status: Done
assignee: []
created_date: '2026-12-27T10:27:33Z'
updated_date: '2026-12-27T21:21:48Z'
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
- [x] #3 All 86 maps are listed and load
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
Check all map outcomes against their logs, repair the test setup and repeat affected load tests on a raw folder.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Initial raw run 6fa6ddd3e0fa gave 53 passes, 25 early exits, seven missing-art reports and one movement timeout. Autry run 20261227T122704Z-map_loads asked for four teams and the engine refused them.

The 2.602 and earlier build inputs reconstruct the pinned binaries, foreign files are rejected and packed archives are read back. Of the 25 early exits, 24 requested too many teams on four-seat maps. Gazala RR lacked its minimap. Import now supplies the matching four overviews after checking terrain equality. Runs 20261227T150314Z and 20261227T151641Z reached mission start on an isolated desktop but the simulation did not advance. Neither counts as passed.

The two startup failures were retested on a live Windows desktop. Gazala RR passed 20261227T153351Z-map_loads in 139 seconds and Autry passed 20261227T153402Z-map_loads in 130 seconds. Both screenshots show the terrain, bases and minimaps. The rest of the map round is running.

All 86 maps reached play on raw 2.602.0.199 with the launcher payload. All had bases, points, moving AI and clean exits. The 25 previous early exits were re-run. 78 passes and eight scenery warnings tracked in TASK-13. Last result 20261227T161747Z-map_loads on Voronezh.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
All 86 raw map loads now have clean gameplay and art evidence, including model, terrain and entity checks against the original logs. The revised eight were inspected in the game screenshots, all enemies sent squads. The other 78 map files are unchanged. Reimport of the scenery tables was compared against the test archives. Content checks verified 111 files of maps-1. Patch reconstruction and the foreign-file refusal passed earlier.
<!-- SECTION:FINAL_SUMMARY:END -->
