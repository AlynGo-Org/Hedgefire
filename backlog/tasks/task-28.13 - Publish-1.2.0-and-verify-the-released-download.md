---
id: TASK-28.13
title: Publish 1.2.0 and verify the released download
status: Blocked
assignee: []
created_date: '2026-12-30T01:54:26Z'
updated_date: '2027-01-01T14:13:30Z'
labels:
  - release
dependencies:
  - TASK-28.8
  - TASK-28.9
  - TASK-28.10
  - TASK-28.11
parent_task_id: TASK-28
priority: high
type: chore
ordinal: 83000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Only after the approved test scope passes, run the publication workflow for the verified revision. Check the draft, tag, release notes, public installer, update feed and actual download.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Record the download URL, checksum, revision, final test totals, remaining limitations and the user handoff.
- [ ] #2 Public 1.2.0 and the update feed match the tested digest and the correct repository.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
No candidate has been published. The real two-PC check and full test evidence are outstanding.

The owner requested publication of the combined release. Confirm the status of the remote test while preparing the local suite.

2027-01-01. Owner confirmed the second PC is on and the SSH tunnel available for tests. The physical test remains a prerequisite.
<!-- SECTION:NOTES:END -->
