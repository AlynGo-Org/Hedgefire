---
id: TASK-5
title: Lobby options, the menu reset and unit counts in a match between two machines
status: Ready
assignee: []
created_date: '2026-12-26T10:19:52Z'
labels:
  - network
  - lobby
dependencies: []
documentation:
  - _Modding/docs/game-options.md
  - _Modding/docs/menu-reset.md
  - _Modding/docs/sniper-population.md
priority: medium
type: chore
ordinal: 18000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Three things were left for a second PC when they were built: the ordinary lobby's five options as a guest sees them and as the match applies them, the menus' reset on deselection, and the snipers' population. The test of two copies on one PC exists since 2026-12-25, so they no longer need one.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Two copies play a match with every one of Hedgefire's options set, and both apply them alike without a sync error
- [ ] #2 A menu left open on one machine leaves both in step, live and played back from a recording
- [ ] #3 Snipers recruited in that match count one each on both machines
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [ ] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [ ] #3 The matching page under _Modding/docs and the line in docs/changes.md are part of the same commit
- [ ] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->
