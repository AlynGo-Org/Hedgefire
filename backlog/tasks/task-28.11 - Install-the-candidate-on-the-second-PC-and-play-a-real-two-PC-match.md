---
id: TASK-28.11
title: Install the candidate on the second PC and play a real two-PC match
status: Blocked
assignee: []
created_date: '2026-12-30T01:54:24Z'
updated_date: '2026-12-30T01:54:25Z'
labels:
  - network
  - release
dependencies:
  - TASK-28.5
  - TASK-28.7
parent_task_id: TASK-28
priority: high
type: chore
ordinal: 81000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Install the same candidate on the freshly prepared second PC and verify both program patches, settings and version. Exercise the game tunnel, lobby, match start, orders and synchronisation on both machines.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Both PCs run the same verified installer build.
- [ ] #2 Record both peers joining, loading, playing and ending a match without a desync or crash. A local two-copy run is separate evidence.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Requires the second PC, a clean installation and the candidate. No real two-PC result yet.
<!-- SECTION:NOTES:END -->
