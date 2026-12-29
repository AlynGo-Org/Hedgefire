---
id: TASK-12.4
title: >-
  The setup finds the game and installs at once, and the launcher updates and
  removes itself
status: Done
assignee: []
created_date: '2026-12-27T10:27:33Z'
updated_date: '2026-12-29T00:10:36Z'
labels:
  - launcher
dependencies: []
documentation:
  - Hedgefire/Source/docs/release.md
parent_task_id: TASK-12
priority: high
type: feature
ordinal: 37000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Tasks 9 to 15.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The game is found through what Windows knows, shortcuts and a short walk through the drives
- [x] #2 After the setup the mod is installed without a press, also into a protected folder after one question
- [x] #3 An update is taken by itself, can be put off, and can never go in circles
- [x] #4 A removal leaves the raw game as it was
- [x] #5 RustDesk can be installed from the Friends page, and the development PC starts the release with a button of its own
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
Finish steps 11-15 from the Release session. Check protected folders, automatic updates, cancellation, uninstall and both buttons in the headless launcher tests.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Resumed after the Windows platform check failed. The revised tests cover a declined takeover, locked settings and safe removal. 251 Core tests and 48 headless UI tests passed, including the optional RustDesk command with a fake process. Inspected the new UI states. Local Velopack run e2e-20261227T151045Z passed 25 checks including upgrade from a loose folder, delta, fallback to full and executable restoration. The RustDesk installer itself was not run.

The automatic sync and protected-folder request are covered by the flow and Windows folder-rights tests. The setup in the local end-to-end feed was installed silently and no UAC prompt was accepted on this PC. Ready 1.1.0 now has its own rendered state. The live RustDesk install and removal belong to the separate hosted Windows test.

251 Core and 49 UI tests include the Friends command and the separate release action. The hosted installation test 52408442156 ran the bundled optional setup and verified sustained removal. The installed launcher library found the correct 2.602.0.199 game without a saved path, recognized the development checkout and reported the separate local/play copy as 1.1.0. The draft installed 130 files and made both patched programs. No AI behavior applies.
<!-- SECTION:NOTES:END -->
