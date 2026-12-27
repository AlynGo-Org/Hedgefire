---
id: TASK-9
title: The test of the AI's Field Support truck sets it up as a player does
status: Done
assignee:
  - '@claude'
created_date: '2026-12-26T10:19:53Z'
updated_date: '2026-12-27T00:09:25Z'
labels:
  - tooling
  - computer-players
dependencies: []
documentation:
  - Hedgefire/Source/docs/runtime-testing.md
priority: low
type: chore
ordinal: 22000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
`ai_weapon_production` puts the British AI's truck up through its upgrades alone. Once, on 2026-12-16, the truck then left its queued team unmade for thirteen minutes; the case is known to fail now and then for that reason (marked TODO(quality) in the case).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The truck is set up by the order a player gives
- [x] #2 The case passes five times in a row for the British AI
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Approved by the owner on 2026-12-27, together with TASK-5.

**Plan:** the truck is driven to open ground of its player and set up by its own ability, ordered again while it stands unset, as TZ_TruckSetupSteps does it; but beside the minutes of the case, by a rule of its own (TZ_TruckSetupBeside in the harness, both on one description of the truck, TZ_Truck). Then five runs in a row.

**Two causes, not one.**
1. The truck, as the card says: it is driven to open ground of its player now and set up by its own ability, ordered again every 15 s while it stands unset, beside the minutes of the case (TZ_TruckSetupBeside in the harness, on one description of the truck, TZ_Truck, with the steps other cases use). In the first of the five runs below the first order did not take and the second did.
2. The case did not see everything the AI bought: a truck has two production queues, its squad's and its entity's, and TZ_ProductionQueue read the squad's alone. Measured in 20261226T233031Z: both of the AI's first weapons stood in the entity's queue, for 20 s each. So the case said "no rifle or machine gun was bought" while one had been made (20261226T231946Z, and 20261208T091937Z before). It reads both now. Nothing in the mod reads these queues.

**Five runs in a row, 10 checks each, no failure:** 20261226T233244Z, 20261226T233615Z, 20261226T234531Z, 20261226T234908Z, 20261226T235233Z. Cases that use the same helpers: infantry_squads with the British AI 20261226T235603Z, weapon_production_ui British 20261227T000701Z-weapon_production_ui (7 checks, driven by posted clicks).
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
The British AI's case sets its truck up as a player does and sees both queues of a truck; it passed five times in a row.
<!-- SECTION:FINAL_SUMMARY:END -->
