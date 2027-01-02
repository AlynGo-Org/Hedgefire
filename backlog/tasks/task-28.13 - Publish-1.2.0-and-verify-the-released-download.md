---
id: TASK-28.13
title: Publish 1.2.0 and verify the released download
status: In Progress
assignee: []
created_date: '2026-12-30T01:54:26Z'
updated_date: '2027-01-02T10:16:14Z'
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

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Confirm two-PC results, completed release tests, local update checks, disk margin, publication notes, branch, pending changes and privacy exclusions. Run the existing publish command once the reviewed fixes, proofs and board are committed, then verify the hosted job, draft installation, published files and update feed.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
No candidate has been published. The real two-PC check and full test evidence are outstanding.

The owner requested publication of the combined release. Confirm the status of the remote test while preparing the local suite.

2027-01-01. Owner confirmed the second PC is on and the SSH tunnel available for tests. The physical test remains a prerequisite.

P000014 complete. Both physical clients reported identical results and a clean exit. Follow-up diagnoses continue. Free space on the Windows volume has fallen to 9.61 GiB. Retire only the unchanged duplicate cached 1.1.0 package in the completed private trial, after proving it matches the retained public file and the published feed. Do not remove any actual user installation or registration.

Rechecked origin/main at bc6a2dfa, latest public version v1.1.1 and no v1.2.0 tag. The official status reports ready for publish. Freed only a redundant 1,677,713,640-byte private test cache from 1.1.0, matching the retained public file and published SHA-256. Windows volume 11.1 GiB after this step.
<!-- SECTION:NOTES:END -->
