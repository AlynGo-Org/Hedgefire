---
id: TASK-28.10
title: Check installation, update from 1.1.0, repair and removal
status: Ready
assignee: []
created_date: '2026-12-30T01:54:23Z'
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
