---
id: TASK-14
title: A computer may stay at its base on Tali-Ihantala
status: Ready
assignee: []
created_date: '2026-12-27T15:29:43Z'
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
- [ ] #1 A raw release run shows a squad moving from every AI base or identifies and corrects a false alarm in the case.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [ ] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [ ] #3 The matching page under _Modding/docs and the line in docs/changes.md are part of the same commit
- [ ] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->
