---
id: TASK-34.3
title: Make the squad loss warning test reliable on Central Island
status: Blocked
assignee: []
created_date: '2026-12-30T07:55:15Z'
updated_date: '2026-12-30T14:20:05Z'
labels:
  - testing
  - sound
  - stonewall
dependencies: []
parent_task_id: TASK-34
priority: high
type: chore
ordinal: 93000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The squad in the centre survived the timed tank fire again at T074732Z. Verify loss by enemy fire with reliable positioning and record the actual warning separately from the player's purchase.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Show that the targeted squad is lost and the warning is audible on Central Island without changing gameplay.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Keep the attack on a separate squad. Place tanks close to its actual spawn in two directions to reduce cover and line of sight dependence. Check the game recording.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
The targeted squad was destroyed by flanking tanks in 7.25 s at T141011Z. The test game meter registered separate activity after the attack and after the loss. Kept the trigger deterministic without changing game mechanics. No listening verification with the app muted.
<!-- SECTION:NOTES:END -->
