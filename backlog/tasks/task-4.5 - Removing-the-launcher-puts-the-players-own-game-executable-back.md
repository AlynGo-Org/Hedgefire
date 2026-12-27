---
id: TASK-4.5
title: Removing the launcher puts the player's own game executable back
status: Done
assignee:
  - '@claude'
created_date: '2026-12-27T00:56:09Z'
updated_date: '2026-12-27T02:52:05Z'
labels:
  - release
  - launcher
dependencies: []
documentation:
  - Hedgefire/Source/docs/release.md
parent_task_id: TASK-4
priority: high
type: enhancement
ordinal: 29000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The next release replaces `RelicCOH.exe` in the game folder for the first time and keeps the player's as `RelicCOH.exe.original`. Removing the launcher leaves Hedgefire's in place. The owner's decision, 2026-12-27: the whole file stays in the package, and removing puts the original back.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 After the launcher is removed `RelicCOH.exe` is the player's own file, byte for byte, and no `.original` is left
- [x] #2 It is put back only where the launcher put Hedgefire's there: another program's or a player's own later change stays
- [x] #3 A game that is running, a folder that cannot be written or that is gone does not stop the removal
- [x] #4 The public page says what stays in the game folder
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
**Built, 2026-12-27:** Core/Payload/ExecutableRestorer.cs, called from Velopack's uninstall hook (Program.cs), with ten tests: back byte for byte and no copy left; a read-only or missing executable; another program's or the game's own file in its place stays; a kept file that is not the game's; a running game; a development install is never touched. The public page says what stays and what to do by hand.

A test package has data folders of its own now (Core/LauncherPaths.cs), so that the end-to-end test keeps its hands off the player's settings. It installs, removes and looks at the executable: it runs with TASK-4.6, for it needs a committed tree and the new package.

**Proved, 2026-12-27:** the end-to-end test `local/releases/e2e-20261227T023638Z` (24 checks, all passed) installs a test release, syncs it into a game folder, removes the launcher and compares: `RelicCOH.exe` is the stock file byte for byte and no `.original` is left. The player's own settings and data folders were not touched.
<!-- SECTION:NOTES:END -->
