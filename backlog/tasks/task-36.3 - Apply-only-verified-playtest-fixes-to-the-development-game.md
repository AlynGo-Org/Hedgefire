---
id: TASK-36.3
title: Apply only verified playtest fixes to the development game
status: Done
assignee: []
created_date: '2026-12-31T03:08:38Z'
updated_date: '2026-12-31T13:13:17Z'
labels:
  - testing
  - gameplay
dependencies: []
parent_task_id: TASK-36
priority: medium
type: chore
ordinal: 108000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Keep test builds inside the isolated copy. Once fixes pass their in-game cases, compare the development deployment with the source, retain backups, and deploy only when no unrelated change or active game could be affected. No installer.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Before any live change, attest the changed files belong to tested work and no owner game is running.
- [x] #2 Verify the development game against the tracked deployment after applying the fixes, or record what prevents the update.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Review the deployment manifest, the current intro film state, deployment checks and managed backup path. Keep a failed experiment out of the live game.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
The three intro files from the separate session already match their recorded live hashes. The sandbox retains its own prior movie files, which the windowed tests skip. Preflight found the expected original taskbar and engine files in that sandbox, separate from the live game.

Compared the content of all 9,153 managed files with the deployment manifest. No live drift. Exactly seven changed source files, all byte-identical to their tested copies (5b81c80f): four screens, taskbar.lua, lobby SCAR and HedgefireMod.dll. Title localization unchanged. Deployment waits for the isolated camera test to exit and a fresh process check.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Deployed the seven verified gameplay files to the development game after the test exited. The managed check passed with 9,153 files and zero problems. All seven live files match the tested bytes. All seven backups under before-deploy-20261231T040047558314Z match the previous manifest. No installer or public release.
<!-- SECTION:FINAL_SUMMARY:END -->
