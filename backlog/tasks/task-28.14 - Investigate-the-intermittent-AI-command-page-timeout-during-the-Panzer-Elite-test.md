---
id: TASK-28.14
title: >-
  Investigate the intermittent AI command page timeout during the Panzer Elite
  test
status: Done
assignee: []
created_date: '2026-12-30T01:56:02Z'
updated_date: '2026-12-30T02:53:27Z'
labels:
  - computer-players
  - release
dependencies: []
parent_task_id: TASK-28
priority: high
type: bug
ordinal: 84000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The focused Flak and trap run 20261229T171512Z passed both mechanics, but the idle squad did not flip its orders page twice. Determine whether the setup or the live order prevented it.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Show both page changes during the full case and the focused run. Identify and fix any timing or setup problem without dropping the check.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Inspect the order, current stance, next page time, proximity to enemies and the directly observed page changes.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
20261230T014956Z reproduced the command page timeout as the only failed check of 190. The test spawned a vulnerable idle squad close to hostile HQ guns. Protect and reposition that squad, and measure its own page marker, not other squads switching.

20261230T021659Z-ai_orders passed all 20 targeted assertions. The same squad switched its ability marker on and back off in 40.25 s. Repeat the full Panzer Elite game.

20261230T024206Z-ai_orders, 190/190. The same squad toggled to the second page and back in 41 s during the full case.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Protected the test squad and moved it away from hostile HQ fire. Both targeted and full runs verified two actual squad-specific page transitions.
<!-- SECTION:FINAL_SUMMARY:END -->
