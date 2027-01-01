---
id: TASK-38
title: >-
  Pictures of the start-up film are counted from the game's window, not from the
  start of the program
status: Done
assignee: []
created_date: '2026-12-30T23:13:18Z'
updated_date: '2027-01-01T10:44:16Z'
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
- [x] #1 A check of the start-up film gives pictures from its first shot to its title on an idle PC and on a busy one, without a list of seconds fitted to the load
- [x] #2 It ends by itself after the film, and says so plainly when the window did not open within its limit
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [x] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [x] #3 The matching page under _Modding/docs and the line in docs/changes.md are part of the same commit
- [x] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
While the higher-priority camera comparison runs, cover the recorded missing-window failures using a simulated clock. Add a bounded window-relative movie check that reports late or absent windows, keeps ordinary frontend screenshots unchanged, and finishes automatically. Test the original project intro in a muted isolated frontend after the camera test, verify screenshots and timing under different loads, and record limitations. Do not edit the film or use desktop capture.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Before changes, four frontend tests failed because their capture stub lacks the window_only parameter used for film checks (local/check36/cam-check.log). Fix the fixture and retain that regression check. Keep numeric schedules available. Prepare an automatic mode for the project film in a separate test game using only existing project media. Verify actual frame coverage with game screenshots, no audio or soundtrack changes.

The installed game was opened separately. No frontend launch while it is running. Exercise the new matching and timing logic offline with the recorded busy-window run and simulated silent cases until the game is idle.

Three new timing tests failed before implementation. The 86 runtime runner tests plus 3 window tests now pass. Offline replay of actual 20261230T231316Z-frontend frames with their recorded times found 22 film frames from 0.5 to 14.5 seconds, then stopped at the recorded 117.02 s. Opening and title inspected. Pending a fresh idle run when the owner leaves the game.

Preserve the tool changes separately from the camera experiments. Check the movie sampling logic with a synthetic frame regression and replay the recorded first window and late window conditions. Record the need for an idle real launch if it cannot be run yet.

Game idle again. Use the existing owner-approved 15-second siege movie in the sandbox for the muted automatic test, check actual first and last frames and verify elapsed times after the camera probe.

2027-01-01. Real silent isolated run 20270101T104211Z-frontend with --frontend-screens auto --movies. Window opened after 44.3 s. 35 PrintWindow captures, 29 film matches from 0.25 through 14.75 s covering all six shots. Automatic stop after the title. Inspected opening and closing images. Also processed the busy run above. Tests cover a 192 s window delay, immediate window, no window, missing title, game opened during preparation, black frames, letterboxing and a truncated video. No audio or UI modifications. AI does not apply.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Added optional window-relative front-end timing with a bounded wait, film matching and automatic shutdown. Verified in an isolated game and against a slow-start capture sequence. Fixed the old window-only capture stub and kept numeric timing compatible.
<!-- SECTION:FINAL_SUMMARY:END -->
