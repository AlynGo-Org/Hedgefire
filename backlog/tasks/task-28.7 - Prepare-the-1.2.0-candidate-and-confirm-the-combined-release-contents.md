---
id: TASK-28.7
title: Prepare the 1.2.0 candidate and confirm the combined release contents
status: In Progress
assignee: []
created_date: '2026-12-30T01:54:21Z'
updated_date: '2027-01-01T13:45:40Z'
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
- [ ] #1 Check patch-only delivery, clean source scope and the full headless validation set.
- [ ] #2 The release tool selects 1.2.0 for the combined batch and produces a reproducible manifest and installer.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Audit both sessions, Git and working copies, preflight status, private inputs, disk and build requirements. Reconcile the public scope, run the focused and headless checks and prepare a verified candidate. Preserve all earlier evidence.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
All 50 checks in scripts/check-all.py passed on 2026-12-30. See local/111-full-a-checks.txt. Retest any changed writer before packaging.

release.py status selected 1.1.1 with 429 cases estimated at 18.8 hours serially. All 62 release script tests passed across five test files.

Version confirmed again after the eleven fixes. manage.py check returned ok with no problems. Inspect the final package and its manifest after the clean-scope and identity checks.

Paused at the owner's request on 2026-12-30. The preparation driver stopped during identity checking, before packaging. Only highlights.md was written in the 1.1.1 release folder. No candidate exists. Keep prior test evidence separate from any future build.

Preflight 2027-01-01. Public release 1.1.1 confirmed, HEAD e60b06d8 includes both sessions including the siege intro. status gives 1.2.0 and 430 cases, 18.9 hours serial. Use up to three isolated slots subject to the existing CPU and game guards. Consolidate the eight highlights for players, especially WASD and the new intro. Retain the 18 known private board paths and two archived unrelated cards locally by exact path only. Check managed deployment, disk, Git identity, map inventory and candidate contents. Full headless validation started.

No outstanding product edits outside these release changes. Confirmed 302 changed mod files relative to the hotfix, including both JSON engine patches. Verified the repository, sole main worktree, remote baseline bc6a2dfa, local 20-path board allowlist and 72 focused tests. Starting the clean preparation while the independent writer checks continue.
<!-- SECTION:NOTES:END -->
