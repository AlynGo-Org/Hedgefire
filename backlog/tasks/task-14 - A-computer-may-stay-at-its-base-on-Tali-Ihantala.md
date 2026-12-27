---
id: TASK-14
title: A computer may stay at its base on Tali-Ihantala
status: Done
assignee: []
created_date: '2026-12-27T15:29:43Z'
updated_date: '2026-12-27T21:21:47Z'
labels:
  - maps
dependencies: []
priority: high
type: bug
ordinal: 41000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
In 20261227T131713Z-map_loads the check for every computer to send a squad out timed out at 60 simulation seconds. The map loaded. Reproduce separately from the reported missing art.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A raw release run shows a squad moving from every AI base or identifies and corrects a false alarm in the case.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [x] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [x] #3 The matching page under _Modding/docs and the line in docs/changes.md are part of the same commit
- [x] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Tali-Ihantala passed the movement check twice on the raw game, at 50.5 and 28 simulation seconds in 20261227T161222Z-map_loads and 20261227T161441Z-map_loads. Both runs had all six bases and 17 points. The art failures remain in TASK-13. No gameplay or timeout change.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
The original timeout did not recur in the two raw rechecks or after the map import update in 20261227T211540Z. The last test passed all checks including movement and graphics. The start screenshot and the six starting places were reviewed. No gameplay change.
<!-- SECTION:FINAL_SUMMARY:END -->
