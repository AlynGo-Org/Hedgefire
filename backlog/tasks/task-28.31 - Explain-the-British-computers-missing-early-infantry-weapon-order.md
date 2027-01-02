---
id: TASK-28.31
title: Explain the British computer's missing early infantry weapon order
status: Done
assignee: []
created_date: '2027-01-02T05:10:00Z'
updated_date: '2027-01-02T10:19:19Z'
labels:
  - ai
  - testing
  - gameplay
dependencies: []
parent_task_id: TASK-28
priority: high
type: bug
ordinal: 128000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
In one 1.2.0 run there was one receiver with room and ample munitions at minutes 4 and 8 but only anti-tank weapons were bought later. The repeat produced two infantry weapons.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Establish whether the shop or receiver was available and verify when an infantry weapon can be bought without weakening the anti-tank checks.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Inspect the shop, production list, squad and inventory rules. Use the actual army and unchanged game data. Record first and second outcomes, including the production checks and receiver counts.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
The first report at 173724Z shows one shop and one eligible squad through minute 8 with 800 munitions. Field Support could build at 213 s. It does not show the AI production list at that time. In 20270102T100412Z-ai_weapon_production the minute samples show zero options before the first unlock, then 13 eligible infantry weapons at 240 s, five anti-tank weapons after the second unlock and the switch to anti-tank demand after 540 s. The AI queued BAR at 184 s, Bren at 274 s, bazooka at 544 s and PIAT at 1054 s. It handed over three items and placed one. All 10 scenario checks and both log checks passed. The first team after the tank was a 75 mm gun. See diagnostics-120/shop-trace.txt. No change to gameplay or assertions.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Verified shop and receiver status, both production gates, infantry and anti-tank purchases and delivery on the release build. The original intermittent delay has no recorded internal production state and its exact cause remains unconfirmed. Keep the optional shop_trace case for a recurrence.
<!-- SECTION:FINAL_SUMMARY:END -->
