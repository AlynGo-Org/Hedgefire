---
id: TASK-15
title: Panzer Elite AI Flak 38 can stay in place after being ordered to move
status: Ready
assignee: []
created_date: '2026-12-28T07:19:13Z'
labels:
  - ai
dependencies: []
priority: high
type: bug
ordinal: 42000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
On stock 1.1.0, ai_orders --enemy-race axis_panzer_elite --win-condition zannihilate, 20261228T070304Z and 20261228T071038Z. The quad gun took its position but stayed at zero metres after movement orders while attacking. The case requires at least 12 m. Both matches completed with exit 0 and no fatal script or art error. Investigate the unit and the setup in a gameplay session.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The in-game check shows at least 12 m of movement or proves that this is a stationary gun and verifies the intended order instead.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [ ] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [ ] #3 The matching page under _Modding/docs and the line in docs/changes.md are part of the same commit
- [ ] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->
