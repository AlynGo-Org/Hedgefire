---
id: TASK-28.10
title: Check installation, update from 1.1.0, repair and removal
status: Blocked
assignee: []
created_date: '2026-12-30T01:54:23Z'
updated_date: '2026-12-30T07:14:31Z'
labels:
  - launcher
  - release
dependencies:
  - TASK-28.7
parent_task_id: TASK-28
priority: high
type: chore
ordinal: 80000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Test the installer and launcher lifecycle on a disposable clean installation and an existing release. Verify that removal restores the original executable and leaves personal data intact.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Record the actual versions, hashes, install and update results and rollback evidence.
- [ ] #2 Check the Windows validation run and failed or declined update handling.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Check the launcher's automated update, fallback and removal suite on test copies. Plan an additional 1.1.0 to 1.1.1 payload exercise with repair and user-data checks after candidate preparation.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
2026-12-30. e2e-20261230T021227Z passed 25/25, including three separate test packages, delta delivery, missing delta fallback, removal, stock executable restoration, and shortcut checks. release_flow.require_installer() accepted the report. An isolated 1.1.0 to 1.1.1 upgrade, byte repair, repeat sync and removal test is prepared in local/validation-111. It still needs the actual candidate.

Paused at the owner's request on 2026-12-30. The preparation driver stopped during identity checking, before packaging. Only highlights.md was written in the 1.1.1 release folder. No candidate exists. Keep prior test evidence separate from any future build.
<!-- SECTION:NOTES:END -->
