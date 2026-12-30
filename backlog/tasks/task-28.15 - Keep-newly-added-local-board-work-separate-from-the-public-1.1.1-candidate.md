---
id: TASK-28.15
title: Keep newly added local board work separate from the public 1.1.1 candidate
status: Done
assignee: []
created_date: '2026-12-30T02:34:59Z'
updated_date: '2026-12-30T07:13:13Z'
labels:
  - release
  - board
dependencies: []
parent_task_id: TASK-28
priority: high
type: chore
ordinal: 88000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Two additional owner cards appeared while testing. They are outside the approved fix set. Extend the private file check without editing their content, changing their status or adding them to Git.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Only confirmed local board files are excluded in the release process. The release guard still rejects an unrelated or tracked change.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
At the final preflight also identify the third new local card, keep all three untouched, and verify the release still fails on any other pending change.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Matched the original 15 local paths and the two new owner cards by ID and exact name. The first verification correctly rejected this new release card. After distinguishing the two local paths, the guard still exposed TASK-28.15 and rejected tracked changes. No persistent Git setting changed.

Rechecked after the pause. The only other new local file was TASK-33, also outside the approved eleven. Matched its ID before adding the exact path to the process-only list. TASK-28.15 is still visible to Git.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
The release process checks the exact 18 local-only paths. All three new owner cards and the earlier private material are untouched. Unexpected changes still fail preparation.
<!-- SECTION:FINAL_SUMMARY:END -->
