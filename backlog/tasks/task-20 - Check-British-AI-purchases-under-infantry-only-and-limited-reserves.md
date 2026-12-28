---
id: TASK-20
title: Check British AI purchases under infantry only and limited reserves
status: Ready
assignee: []
created_date: '2026-12-28T11:35:34Z'
labels:
  - ai
dependencies: []
priority: high
type: bug
ordinal: 47000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
In the combined game options test on the 1.1.0 raw game, the British AI made infantry after its reserve was spent and the queue was empty. T104325Z on 2026-12-28 counted three and T104726Z counted one. The second game also logged a Bofors gun while infantry only was on. Both matches completed without a fatal script error. Check for spawned crews as well as direct purchases.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Explain each extra squad and prove the intended infantry, gun and reserve limits in the combined game_options case.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [ ] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [ ] #3 The matching page under _Modding/docs and the line in docs/changes.md are part of the same commit
- [ ] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->
