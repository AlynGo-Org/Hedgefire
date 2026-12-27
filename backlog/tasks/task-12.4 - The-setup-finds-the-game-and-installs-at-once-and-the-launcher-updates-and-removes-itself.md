---
id: TASK-12.4
title: >-
  The setup finds the game and installs at once, and the launcher updates and
  removes itself
status: Ready
assignee: []
created_date: '2026-12-27T10:27:33Z'
labels:
  - launcher
dependencies: []
documentation:
  - Hedgefire/Source/docs/plans/2026-12-27-one-repository-and-setup.md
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
- [ ] #1 The game is found through what Windows knows, shortcuts and a short walk through the drives
- [ ] #2 After the setup the mod is installed without a press, also into a protected folder after one question
- [ ] #3 An update is taken by itself, can be put off, and can never go in circles
- [ ] #4 A removal leaves the raw game as it was
- [ ] #5 RustDesk can be installed from the Friends page, and the development PC starts the release with a button of its own
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [ ] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [ ] #3 The matching page under Hedgefire/Source/docs and the line in CHANGELOG.md are part of the same commit
- [ ] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->
