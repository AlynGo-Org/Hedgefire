---
id: TASK-34.9
title: Verify that only the buyer gets the weapon effect in an ordinary LAN match
status: Done
assignee: []
created_date: '2026-12-30T14:34:23Z'
updated_date: '2026-12-30T20:04:21Z'
labels:
  - sound
  - network
  - tests
dependencies: []
parent_task_id: TASK-34
priority: medium
type: chore
ordinal: 99000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
TASK-29.7 covers modes with the shared shop. A single-player order cannot establish what the other player's client does. A spectator or replay may also have no local player.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 In a silent match between two clients, both copies see the same delivered weapons and each requests the effect for its own purchase only. Check the no-local-player path and record any campaign testing gap.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Use the isolated LAN harness and a targeted case. Check the local-player guard, ordinary two-client state and unmodified campaign test capabilities. Leave Windows audio, the release suite and the owner's profiles alone.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
The test of the actual delivery template failed at Game_GetLocalPlayer when the mock viewer had no local player. Added the same Game_HasLocalPlayer check as the menu rule. All four Lua 5.0 deliveries now pass with one buyer effect, including the other player and a computer takeover. Preparing the separate LAN purchase test.

T195740Z, --lan plain --weapon-delivery. A real order from each shop in turn, a drop on both clients per purchase and one local effect on the buyer only. Both passed 9/9 with ten matching result lines and no sync errors. Command-line checks reject incompatible scenes. The existing Tiger Ace campaign case has no purchase. Matching the LAN result to audible campaign play is outside this silent check.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Verified the shared shop delivery path for two clients, the local player guard and AI takeover. No other client's cue on either side.
<!-- SECTION:FINAL_SUMMARY:END -->
