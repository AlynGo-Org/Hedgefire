---
id: TASK-28.27
title: Verify the release check for the last localised text
status: Done
assignee: []
created_date: '2027-01-02T05:00:01Z'
updated_date: '2027-01-02T05:16:06Z'
labels:
  - release
  - localization
  - testing
dependencies: []
parent_task_id: TASK-28
priority: high
type: bug
ordinal: 124000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Both mod_texts runs report a mismatch for 19025358, Rapid Shots. Determine whether the catalogue or a stale test expectation is wrong.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Show the intended text, including the actual last ID, resolves in the packed game and retain meaningful coverage.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Inspect the two logs, the source text catalogue, the last published version and runtime assertions. Fix the issue and rerun the real release case.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
The candidate catalogue ends at 19025370. The former last ID 19025358 now means new: Rapid Shots. Keep a check for both strings as well as the first string and the stock title. Run the new test against the unchanged candidate.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Corrected the stale test, leaving the game catalogue intact. Fresh official run 20270102T051226Z passed six checks in 103 s including Rapid Shots at 19025358 and the legend text at 19025370.
<!-- SECTION:FINAL_SUMMARY:END -->
