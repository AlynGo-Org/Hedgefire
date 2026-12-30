---
id: TASK-28.3
title: Confirm authorised access and inspect the second Windows installation
status: Done
assignee: []
created_date: '2026-12-30T01:54:14Z'
updated_date: '2026-12-30T01:54:15Z'
labels:
  - network
  - release
dependencies: []
parent_task_id: TASK-28
priority: high
type: chore
ordinal: 73000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Use the trusted project key and owner-opened tunnels to check the destination, capacity, running games and prerequisites without changing the existing game.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Confirm the expected host and permissions, game path, available space, DirectX components and current version.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Use the known host entry and read only installation metadata.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
2026-12-29. Host key and machine matched. Administrative access, a D drive with 636.69 GiB free, the existing game directory, a saved executable at 2.602.0.199 and the 32-bit DirectX component were confirmed. No removal or installation performed.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Preflight completed before the restart. Reconfirm access and current state when the connection returns.
<!-- SECTION:FINAL_SUMMARY:END -->
