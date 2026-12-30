---
id: TASK-21
title: Check the five star sniper sight bonus with and without a Spotter
status: Done
assignee: []
created_date: '2026-12-28T11:35:34Z'
updated_date: '2026-12-30T02:15:26Z'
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
- [x] #1 Check sight in all three states in the game and reconcile the rule, the tooltip and the measured values.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [x] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [x] #3 The matching page under _Modding/docs and the line in docs/changes.md are part of the same commit
- [x] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Isolate the two stationary sight bonuses at five stars and retest the Spotter at rest, nearby and separated. Check text against actual radii.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
20261229T170357Z on the isolated copy passed 63 checks. The sniper saw 70 m alone, 110 m with a living Spotter and 70 m after loss. The English purchase text promises 110 m. Repeat after the early-star correction.

20261230T021036Z-sniper_spotter passed 63/63 on the final sight rules. The two-man team is visible in the close-up. Measured 70 m alone, 110 m with the Spotter and 70 m after loss. The ability is shared by human and AI players.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Kept five-star sniper sight and the Spotter purchase consistent with the English tooltip. The former 127 m cap no longer hides the purchase benefit.
<!-- SECTION:FINAL_SUMMARY:END -->
