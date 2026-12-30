---
id: TASK-28.14
title: >-
  Investigate the intermittent AI command page timeout during the Panzer Elite
  test
status: In Progress
assignee: []
created_date: '2026-12-30T01:56:02Z'
updated_date: '2026-12-30T01:56:03Z'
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
- [ ] #1 Show both page changes during the full case and the focused run. Identify and fix any timing or setup problem without dropping the check.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Inspect the order, current stance, next page time, proximity to enemies and the directly observed page changes.
<!-- SECTION:PLAN:END -->
