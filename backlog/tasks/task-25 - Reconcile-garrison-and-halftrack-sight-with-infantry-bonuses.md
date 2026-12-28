---
id: TASK-25
title: Reconcile garrison and halftrack sight with infantry bonuses
status: Ready
assignee: []
created_date: '2026-12-28T17:38:31Z'
labels:
  - infantry
dependencies: []
priority: high
type: bug
ordinal: 52000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
T131014Z and T131211Z on 2026-12-28 measured US sniper sight at 127 m both inside a house and outside. Rifleman sight was 35 m in a halftrack and 55 m on foot. The house firing checks passed.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Measure ground, house and vehicle sight with the current modifiers and resolve the discrepancy with the documented bonus.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [ ] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [ ] #3 The matching page under _Modding/docs and the line in docs/changes.md are part of the same commit
- [ ] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->
