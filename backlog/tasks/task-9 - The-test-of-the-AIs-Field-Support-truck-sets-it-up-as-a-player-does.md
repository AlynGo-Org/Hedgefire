---
id: TASK-9
title: The test of the AI's Field Support truck sets it up as a player does
status: Ready
assignee: []
created_date: '2026-12-26T10:19:53Z'
labels:
  - tooling
  - computer-players
dependencies: []
documentation:
  - _Modding/docs/runtime-testing.md
priority: low
type: chore
ordinal: 22000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`ai_weapon_production` puts the British AI's truck up through its upgrades alone. Once, on 2026-12-16, the truck then left its queued team unmade for thirteen minutes; the case is known to fail now and then for that reason (marked TODO(quality) in the case).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The truck is set up by the order a player gives
- [ ] #2 The case passes five times in a row for the British AI
<!-- AC:END -->
