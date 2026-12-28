---
id: TASK-24
title: Check the British AI rally order for a depleted squad
status: Ready
assignee: []
created_date: '2026-12-28T17:38:31Z'
labels:
  - ai
dependencies: []
priority: high
type: bug
ordinal: 51000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
In 20261228T123522Z and T123741Z a British Tommy squad received two orders but remained 58 or 59 m from the rally point at 90 s. Both matches completed without other failed assertions.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Show a depleted squad rallying in the officers case, or document the specific action that preempts it.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [ ] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [ ] #3 The matching page under _Modding/docs and the line in docs/changes.md are part of the same commit
- [ ] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->
