---
id: TASK-12.5
title: Releases are proved on a raw game and made by one tool
status: Ready
assignee: []
created_date: '2026-12-27T10:27:34Z'
labels:
  - release
  - tooling
dependencies: []
documentation:
  - Hedgefire/Source/docs/plans/2026-12-27-one-repository-and-setup.md
parent_task_id: TASK-12
priority: high
type: chore
ordinal: 38000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Tasks 16 and 17: the raw game folder, release.py in four steps, the release set, the end-to-end update test.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The launcher itself installs into a folder that holds nothing but the raw game, and the mod runs there
- [ ] #2 The release set can be interrupted and goes on
- [ ] #3 What is published equals what was tested, by digest
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [ ] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [ ] #3 The matching page under Hedgefire/Source/docs and the line in CHANGELOG.md are part of the same commit
- [ ] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->
