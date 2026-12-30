---
id: TASK-34.6
title: Apply only verified fixes to the owner's local game and verify deployment
status: Done
assignee: []
created_date: '2026-12-30T14:01:35Z'
updated_date: '2026-12-30T20:06:20Z'
labels:
  - testing
  - deployment
dependencies: []
parent_task_id: TASK-34
priority: high
type: chore
ordinal: 96000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The board fixes are tested in the isolated game first. Keep the existing installation usable, leave the original engine untouched and do not package or publish a release.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The local game has the verified files, with no pending installer, tag or upload. Keep unverified fixes in the worktree.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Review the deployment procedure and file set, separate any unverified changes. Deploy when the game is idle, check deployed files against source and keep the evidence here.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Preflight compared all 294 mod paths since the regression baseline. Every source file was byte-identical to the copy used by the final game tests. No local edit outside the prior deployment manifest on those paths. Expected 144 replacements and two new crew portraits. Wait for the last ordinary LAN purchase test before local deployment.

Applied the verified mod through manage.py deploy and checked with manage.py check. 9,153 files total, 144 replacements and 2 new portraits, zero retired, no pending update or check error. All 144 backup hashes match the prior deployment manifest in local/backups/before-deploy-20261230T200451029276Z. All 146 new or changed files read back with the expected hashes. No other original game file replaced. No intro edit, new setup or upload. Remaining speech content and two-machine verification are tracked separately.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Local game now has the verified files. Original program preserved and prior mod files backed up.
<!-- SECTION:FINAL_SUMMARY:END -->
