---
id: TASK-34.1
title: Bind local voice verification to the isolated test process
status: Done
assignee: []
created_date: '2026-12-30T07:18:31Z'
updated_date: '2026-12-30T07:25:20Z'
labels:
  - tooling
  - sound
dependencies: []
parent_task_id: TASK-34
priority: high
type: chore
ordinal: 91000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The first sound test and loopback recorder launched 91 ms apart. The recorder was still waiting with no output. Prevent a missed recording by checking readiness or selecting the verified test PID and start time. Preserve Windows volume and services.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Only the isolated child supplies audio. Verify a nonempty speech segment and healthy services after closing.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Use a local recorder adapter with an exact process identity, guard against concurrent recordings and inspect speech at logged test times.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
The first recorder missed process creation. The replacement accepts only the expected HedgefireTest PID and its exact creation timestamp, checked against the isolated installation. Captured 175.3 seconds including nine voiced intervals. The Windows audio service remained running.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Verified the process-specific recording using the local recogniser and simulation times. Kept raw audio and logs local.
<!-- SECTION:FINAL_SUMMARY:END -->
