---
id: TASK-28.4
title: Resume the setup transfer and verify the source on the second PC
status: Blocked
assignee: []
created_date: '2026-12-30T01:54:16Z'
updated_date: '2026-12-30T01:54:18Z'
labels:
  - network
  - release
dependencies: []
parent_task_id: TASK-28
priority: high
type: chore
ordinal: 74000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Use the supplied English installer and the five official patches from 2.500 to 2.602. Keep credentials and licence data off the board.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Keep the source inventory and digests for verification.
- [ ] #2 Recheck the expected host and resume incomplete files. Match all lengths and SHA-256 digests on the destination before replacing the old installation.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Check the trusted tunnel and use the inventory to skip complete files and verify or replace partial ones.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
535 files, 8655701971 bytes. The local digest list reached the second PC. The data stream disconnected. Following the restart the tunnels were absent and the owner confirmed that the second PC is unavailable. Transfer completion is unverified.
<!-- SECTION:NOTES:END -->
