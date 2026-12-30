---
id: TASK-28.7
title: Prepare the 1.1.1 candidate and confirm the release contents
status: Blocked
assignee: []
created_date: '2026-12-30T01:54:21Z'
updated_date: '2026-12-30T07:14:29Z'
labels:
  - release
  - launcher
dependencies:
  - TASK-28.6
parent_task_id: TASK-28
priority: high
type: chore
ordinal: 77000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Check the release status, changelog, version calculation, available space, revision and working tree. Keep unrelated board work, private screenshots and whole game programs out of publication.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The release tool selects 1.1.1 from fixes only and produces a reproducible manifest and installer.
- [ ] #2 Check patch-only delivery, clean source scope and the full headless validation set.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Check scope, available space, launcher prerequisites, full headless checks and version selection while the remaining isolated games run. Deploy only the verified changes, check the deployed copy, commit the evidence and prepare a clean local candidate. No public release until the local and two-machine checks finish.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
All 50 checks in scripts/check-all.py passed on 2026-12-30. See local/111-full-a-checks.txt. Retest any changed writer before packaging.

release.py status selected 1.1.1 with 429 cases estimated at 18.8 hours serially. All 62 release script tests passed across five test files.

Version confirmed again after the eleven fixes. manage.py check returned ok with no problems. Inspect the final package and its manifest after the clean-scope and identity checks.

Paused at the owner's request on 2026-12-30. The preparation driver stopped during identity checking, before packaging. Only highlights.md was written in the 1.1.1 release folder. No candidate exists. Keep prior test evidence separate from any future build.
<!-- SECTION:NOTES:END -->
