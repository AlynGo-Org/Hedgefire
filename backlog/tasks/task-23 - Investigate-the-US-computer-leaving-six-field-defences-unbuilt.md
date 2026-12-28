---
id: TASK-23
title: Investigate the US computer leaving six field defences unbuilt
status: Ready
assignee: []
created_date: '2026-12-28T17:38:31Z'
labels:
  - ai
dependencies: []
priority: high
type: bug
ordinal: 50000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The original two trials were cut short. After allowing enough time for four phases, solo runs 20261228T144922Z and T145907Z ended normally. The US AI did not finish the .50 cal nest, slit trench, secure nest, airborne MG nest, quad trailer or M55. The second run also missed the heavy mine. It did build other structures.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Prove the AI can finish each construction in a raw skirmish or explain and correct the test conditions.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [ ] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [ ] #3 The matching page under _Modding/docs and the line in docs/changes.md are part of the same commit
- [ ] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->
