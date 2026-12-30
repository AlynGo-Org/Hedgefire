---
id: TASK-38
title: >-
  Pictures of the start-up film are counted from the game's window, not from the
  start of the program
status: Ready
assignee: []
created_date: '2026-12-30T23:13:18Z'
labels:
  - tooling
dependencies: []
documentation:
  - Hedgefire/Source/docs/intro.md
  - Hedgefire/Source/docs/runtime-testing.md
priority: low
type: enhancement
ordinal: 107000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`run-runtime-test.py --frontend-screens SECONDS --movies` takes its pictures at seconds counted from the start of the program. How long the game needs until its window opens depends on the load of the PC: 53 and 73 s in a release's game folder, 95 to 133 s and more than 185 s in the installed one while other work kept every core busy (2026-12-30 and 2026-12-31). A list that is too short ends without a single picture and starts over; one that is long enough costs minutes. It happened in runs 20261230T194019Z-frontend (90 requests before the window), 20261230T230140Z-frontend and 20261230T230414Z-frontend (no picture at all).

What would do: the check waits for the window with a limit, takes its pictures while the film runs, and ends some seconds after the last picture that is not the film's.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A check of the start-up film gives pictures from its first shot to its title on an idle PC and on a busy one, without a list of seconds fitted to the load
- [ ] #2 It ends by itself after the film, and says so plainly when the window did not open within its limit
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [ ] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [ ] #3 The matching page under _Modding/docs and the line in docs/changes.md are part of the same commit
- [ ] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->
