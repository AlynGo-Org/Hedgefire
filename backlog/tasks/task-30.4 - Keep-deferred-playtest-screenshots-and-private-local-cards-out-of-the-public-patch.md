---
id: TASK-30.4
title: >-
  Keep deferred playtest screenshots and private local cards out of the public
  patch
status: Done
assignee: []
created_date: '2026-12-30T01:56:03Z'
updated_date: '2026-12-30T01:57:01Z'
labels:
  - tooling
  - release
dependencies: []
parent_task_id: TASK-30
priority: high
type: chore
ordinal: 85000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Maintain local Backlog image references, including the original player screenshot. Keep the unimplemented TASK-29 batch and unrelated local card out of release commits.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The local board can serve all three original images and all ten cards after handling the release workspace.
- [x] #2 Check the public staging scope and retain strict detection of unrelated changes.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Record an exact list of the local-only files and check it in the local release environment without changing the owner card. Include unrelated-change detection.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Verified the 15 exact local-only paths in the process-specific release list. All other release cards remained visible to Git and unexpected files remain an error. Rechecked ten Ready cards and all three PNG checksums through the local service. The owner card was untouched.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Board evidence stays local. Release preparation will recheck the final staging scope.
<!-- SECTION:FINAL_SUMMARY:END -->
