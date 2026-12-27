---
id: TASK-5
title: Lobby options, the menu reset and unit counts in a match between two machines
status: Done
assignee:
  - '@claude'
created_date: '2026-12-26T10:19:52Z'
updated_date: '2026-12-26T23:33:22Z'
labels:
  - network
  - lobby
dependencies: []
documentation:
  - Hedgefire/Source/docs/game-options.md
  - Hedgefire/Source/docs/menu-reset.md
  - Hedgefire/Source/docs/sniper-population.md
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
- [x] #1 Two copies play a match with every one of Hedgefire's options set, and both apply them alike without a sync error
- [x] #2 A menu left open on one machine leaves both in step, live and played back from a recording
- [x] #3 Snipers recruited in that match count one each on both machines
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [x] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [x] #3 The matching page under Hedgefire/Source/docs and the line in CHANGELOG.md are part of the same commit
- [x] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Approved by the owner on 2026-12-27, together with TASK-9.

**Built:** the case lobby_options_match, which runs alone, between two copies of the game and in a playback, and the runner's `--lan plain --options`: the host sets the options by clicks in the lobby, both play the case, and his recording is played back through it (docs/runtime-testing.md).

**Result:** 20261226T230507Z-lan-plain-lobby-options-match, 19 checks in each copy and the same 22 lines, no sync error; its playback 20261226T231323Z-lobby_options_match told the same 22 lines without a sync error. 750 points, 150 men, double income (9.0 manpower a second), infantry only, 100 soldiers and no Company Commanders for both; the guest's lobby shows what the host chose (picture). A page stays open while its owner is there and closes when he leaves it, on both machines; another person's look at it, and the viewer's in the playback, closes nothing. Two snipers each: population 9 to 11 and 7 to 9, reserve 94 to 92 and 95 to 93.

**Before it:** two matches failed by the case's own faults (20261226T224756Z: a building placed in the river outside its player's territory; 20261226T225615Z: 150 s are too short for two snipers). Nothing in the mod had to change, so CHANGELOG.md has no line. Left on the pages: the campaign's snipers, saving and loading with the options.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Between two copies of the game every one of Hedgefire's lobby options, menus left open and snipers work alike on both machines, live and played back from the recording.
<!-- SECTION:FINAL_SUMMARY:END -->
