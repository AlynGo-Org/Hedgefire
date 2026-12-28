---
id: TASK-21
title: Check the five star sniper sight bonus with and without a Spotter
status: Ready
assignee: []
created_date: '2026-12-28T11:35:34Z'
labels:
  - infantry
dependencies: []
priority: high
type: bug
ordinal: 48000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Runs 20261228T105320Z and T105541Z. The US sniper and the control both measured 127 m. Losing the Spotter left the same sight. The documented figures are 70 m alone and 110 m with him. The purchase and Spot checks still pass. Inspect the passive bonuses and rank effects together.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Check sight in all three states in the game and reconcile the rule, the tooltip and the measured values.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [ ] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [ ] #3 The matching page under _Modding/docs and the line in docs/changes.md are part of the same commit
- [ ] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->
