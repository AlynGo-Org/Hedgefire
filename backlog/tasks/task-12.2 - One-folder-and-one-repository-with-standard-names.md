---
id: TASK-12.2
title: One folder and one repository with standard names
status: Ready
assignee: []
created_date: '2026-12-27T10:27:32Z'
labels:
  - tooling
  - documents
dependencies: []
documentation:
  - Hedgefire/Source/docs/plans/2026-12-27-one-repository-and-setup.md
parent_task_id: TASK-12
priority: critical
type: chore
ordinal: 35000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Tasks 3 to 5: the kit in Hedgefire/Source, one module for places, mod, local, tests, one changelog, an index of the documents, the rules in the repository.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 In the game folder only Hedgefire and what has to be in the root is ours
- [ ] #2 Every check, every unit test and three runtime cases pass after the move
- [ ] #3 CHANGELOG.md is the one list of changes and AGENTS.md holds the release rule
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [ ] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [ ] #3 The matching page under Hedgefire/Source/docs and the line in CHANGELOG.md are part of the same commit
- [ ] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->
