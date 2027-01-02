---
id: TASK-28.21
title: Investigate the short-range infantry approach reported on the release build
status: In Progress
assignee: []
created_date: '2027-01-01T21:01:52Z'
updated_date: '2027-01-02T05:16:08Z'
labels:
  - release
  - units
dependencies: []
parent_task_id: TASK-28
priority: high
type: bug
ordinal: 118000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
In both attempts of infantry_behaviour, a squad finished 13.1 metres from its target against a 12 metre bound.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Prove whether the order is followed, address the cause and verify the original intent in game.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Review the exact starting positions, terrain, range and movement in D2.1 and D2.2. Compare with the previous build and rerun after resolving the cause.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Both failures were at the fixed west start. The 17.5 m starting gap became 13.1-13.3 m in three of six runs even though all engineers fired. The target did not warp. The squad plan is unchanged since v1.1.1. Instrument distances and positions in the released game to distinguish genuine approach failures from placement or cover. Keep the existing distance limit while diagnosing.

20270102T040412Z and official 20270102T050446Z both passed all 23 checks on the packed release, with D2 gaps of 10.2/10.3/9.7 and 10.2/10.5/9.4 metres respectively. Keep the 12 m bound. Reproduce the original outlier with the new per-soldier traces to determine placement sensitivity.
<!-- SECTION:NOTES:END -->
