---
id: TASK-28.2
title: Prepare isolated game copies and recover test progress after restart
status: In Progress
assignee: []
created_date: '2026-12-30T01:54:13Z'
updated_date: '2026-12-30T01:54:14Z'
labels:
  - release
  - tooling
dependencies: []
parent_task_id: TASK-28
priority: high
type: chore
ordinal: 72000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Use separate game and profile folders. Reconcile interrupted runs without disturbing a player session. Manage disk space only within the marked temporary release folders.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The isolated copy runs the changed mod and leaves the installed game untouched.
- [ ] #2 Resume incomplete tests from their last usable evidence and check space before packaging.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Check process ownership and source changes before syncing test files. Keep proof logs and remove only obsolete, verified test slots through the release driver.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
2026-12-29. The local regression copy completed four sight cases. The release driver retired six obsolete 1.1.0 test slots after marker and path checks. 2026-12-30. Preserved completed logs and restarted the interrupted game_options case. About 24 GiB free before preparing the release.
<!-- SECTION:NOTES:END -->
