---
id: TASK-36.1
title: Build and verify a compressed file index for direct launcher updates
status: Done
assignee: []
created_date: '2026-12-30T20:33:12Z'
updated_date: '2026-12-30T20:47:22Z'
labels:
  - launcher
  - release
dependencies: []
parent_task_id: TASK-36
priority: high
type: chore
ordinal: 104000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
TASK-33 requires skipping releases without transferring unchanged content. The published feed contains only the latest full package and a delta from its immediate predecessor. Provide a compact per-file index for that full package while preserving all current client assets.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 List the exact compressed ranges and digests, including packaging metadata required to reproduce the full archive byte for byte. Test existing packages without making a new setup.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Exercise index generation on small fixtures, then on archived launcher test packages. Keep normal Velopack files and the existing feed schema unchanged.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Before the change the focused test failed with the absent .parts.json. The two index and asset-selection tests now pass. Unmodified archived 0.0.1 and 0.0.3 test packages each yielded 249 records in 73,855 bytes. The archived 1.1.0 full package yielded 375 in 119,310 bytes. All three SHA-256 values match the original feeds. No setup built.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Hosted builds generate and validate a compact package index alongside the current files. No old package is included. Two focused Python tests and three archived package checks passed.
<!-- SECTION:FINAL_SUMMARY:END -->
