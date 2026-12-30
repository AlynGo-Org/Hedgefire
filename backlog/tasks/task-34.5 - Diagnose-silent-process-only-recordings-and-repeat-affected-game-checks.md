---
id: TASK-34.5
title: Diagnose silent process-only recordings and repeat affected game checks
status: Done
assignee: []
created_date: '2026-12-30T13:45:21Z'
updated_date: '2026-12-30T14:05:44Z'
labels:
  - sound
  - testing
dependencies: []
parent_task_id: TASK-34
priority: high
type: chore
ordinal: 95000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The isolated game stopped producing nonzero capture samples partway through T075434Z. Do not treat empty recordings as evidence or change Windows volume.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Confirm the recording contains audio across the test period, or record the specific blocker and affected cases.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Check loopback output for the authorised test PID and the game logs only. Re-run speech and movie tests after recovery. Keep sound settings unchanged.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Read-only Windows audio session inspection for the isolated game on the current run. Active game session, volume 1, mute 1. Its decoded signal meter was nonzero but the permitted process loopback after the mixer produced zeros. No device, service or volume change. Asked the owner and will continue with event counts, meter timing and visual tests.

T135804Z found the stored game-native audio function unavailable when invoked. Change to a Lua wrapper that resolves it at the moment of playback. Replace only the pending weapon-g1 queue waiter, before the next game starts, so it synchronises the new scripts first. Recheck both mission sound events and effect timing.

Owner asked to leave the app muted and continue the other checks. Its volume and mute state remain untouched. Numeric event timing and actual spoken content will be reported separately.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Found mute enabled on the isolated game session. Empty files are not playback evidence. Keep listening-dependent acceptance criteria open.
<!-- SECTION:FINAL_SUMMARY:END -->
