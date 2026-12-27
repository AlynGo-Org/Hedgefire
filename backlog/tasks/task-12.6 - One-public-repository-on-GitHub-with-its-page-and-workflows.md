---
id: TASK-12.6
title: One public repository on GitHub with its page and workflows
status: Ready
assignee: []
created_date: '2026-12-27T10:27:35Z'
labels:
  - release
  - documents
dependencies: []
documentation:
  - Hedgefire/Source/docs/plans/2026-12-27-one-repository-and-setup.md
parent_task_id: TASK-12
priority: high
type: feature
ordinal: 39000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Tasks 18 and 19.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 AlynGo-Org/Hedgefire is public and holds source, page and releases; the old address leads to it
- [ ] #2 Every push is built and tested, a tag makes a draft that was installed on a fresh Windows
- [ ] #3 Nothing private is in the public history, and a hook keeps it so
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [ ] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [ ] #3 The matching page under Hedgefire/Source/docs and the line in CHANGELOG.md are part of the same commit
- [ ] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->
