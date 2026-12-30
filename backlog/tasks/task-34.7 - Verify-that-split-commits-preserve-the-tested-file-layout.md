---
id: TASK-34.7
title: Verify that split commits preserve the tested file layout
status: Done
assignee: []
created_date: '2026-12-30T14:11:40Z'
updated_date: '2026-12-30T14:12:16Z'
labels:
  - testing
  - source
dependencies: []
parent_task_id: TASK-34
priority: high
type: chore
ordinal: 97000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The working scripts ran correctly but two insertions in the index landed at offsets from later edits. Preserve the tested versions and check the committed scripts directly.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The committed runner compiles. The artillery guard precedes scheduling in SW.Shell and is absent from the event handler. Both files match tested code outside intentional later changes.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Correct the two paths using whole-file index snapshots and compare the resulting Git objects with the tested working files before continuing. Preserve unrelated work and keep the repository local.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Compared staged file objects to tested worktree after excluding only the separate narrator and selector changes. Compiled the staged Python bytes. Verified the sole default-owner guard is inside SW.Shell and precedes SW.FireShells. The isolated test folders were never affected.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Restored the original tested positions for the shell guard and frontend sound switch using a forward correction. Future commits stage full files.
<!-- SECTION:FINAL_SUMMARY:END -->
