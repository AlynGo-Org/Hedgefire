---
id: TASK-30.1
title: Restore the local project board after the restart
status: Done
assignee: []
created_date: '2026-12-30T01:53:27Z'
updated_date: '2026-12-30T01:53:28Z'
labels:
  - tooling
dependencies: []
parent_task_id: TASK-30
priority: high
type: chore
ordinal: 68000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The previous server stopped at reboot. Start only the Hedgefire board in the background without changing the active window.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The local board responds on port 6421 with the correct project name and the task list loads.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Start the project board with the NoOpen switch and verify the site and API.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
2026-12-30. The port was idle. The project script started a loopback listener. The home page returned HTTP 200, the API identified Hedgefire and returned 55 cards before the new batch.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Service restored for this Windows session.
<!-- SECTION:FINAL_SUMMARY:END -->
