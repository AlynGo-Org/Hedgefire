---
id: TASK-28.10
title: Check installation, updates from previous versions, repair and removal
status: In Progress
assignee: []
created_date: '2026-12-30T01:54:23Z'
updated_date: '2027-01-01T21:26:41Z'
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
- [x] #1 Record the actual versions, hashes, install and update results and rollback evidence.
- [ ] #2 Check the Windows validation run and failed or declined update handling.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Verify the previous official 1.1.1 package against the published SHA-256 and tagged digest. Exercise the isolated 1.1.0 and 1.1.1 upgrade paths to 1.2.0, single-file repair, repeat sync, removal and save preservation. Re-run the headless installer E2E and check hosted Windows validation before the public handoff.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
2026-12-30. e2e-20261230T021227Z passed 25/25, including three separate test packages, delta delivery, missing delta fallback, removal, stock executable restoration, and shortcut checks. release_flow.require_installer() accepted the report. An isolated 1.1.0 to 1.1.1 upgrade, byte repair, repeat sync and removal test is prepared in local/validation-111. It still needs the actual candidate.

Paused at the owner's request on 2026-12-30. The preparation driver stopped during identity checking, before packaging. Only highlights.md was written in the 1.1.1 release folder. No candidate exists. Keep prior test evidence separate from any future build.

e2e-20270101T134902Z passed all 25 checks and the publisher accepted the evidence. Verified a real 0.0.1-e2e to 0.0.2-e2e delta, full fallback to 0.0.3-e2e from 0.0.1-e2e, sync and complete removal. Also downloaded the official v1.1.1 full package, SHA-256 a2abcfcb5e407910d007b083b2525b27ae3800d8bb1e2f1fedb67c9b5f3ba34d. Its extracted manifest digest matches the exact tag. Testing actual game updates from both prior versions on isolated disposable copies.

local/validation-120-from-110 and local/validation-120-from-111 both passed on the candidate d8e7a685975acb37026ac5176dc83df266274ab85d6aae18c00e116ee5536aa7 with both prior manifests verified against their own tags. Each sync verified 132 files. Both upgrades copied 7 files and rebuilt 2 programs with 123 files up to date. Injecting one corrupt archive into each disposable copy caused exactly one repair. Repeat sync did nothing. Both removals preserved the save marker, removed the mod and restored the original executable SHA-256 3eaa2d28b4566de167d4141f38221af0699139bd19706121d0b92967902332b3. These test installed game content. Actual hosted release and feed checks remain.

Re-ran both Release-mode Windows launcher test assemblies without rebuilding. 263/263 core and 54/54 UI tests passed, zero skipped. Private TRX reports confirm offline play, declining a full download, postponing the update, preserving Play after a broken download, and offering a failed install again without looping. Hosted validation remains pending.

The isolated 1.2.0 candidate installer and shell guards passed. Re-sync after campaign play reported 132 files current, no new copies or rebuilt programs, and one deletion. Check the launcher cleanup list and compare the test folder before and after another sync. Confirm whether generated runtime material explains the count and check for unintended removal.

Reproduced with before_play on the isolated campaign game. A second idle sync made no changes, 132 current. Pre-play generated Hedgefire/Locale/EnglishBase/RelicCoH.English.ucs. Sync removed exactly this file and kept 132 current. Running preparation again reproduced the identical file list. No game or profile loss.
<!-- SECTION:NOTES:END -->
