---
id: TASK-34.10
title: Restore isolated windowed test starts after the LAN harness finishes
status: In Progress
assignee: []
created_date: '2026-12-30T19:27:45Z'
updated_date: '2026-12-30T19:32:16Z'
labels:
  - testing
  - recovery
dependencies: []
parent_task_id: TASK-34
priority: high
type: chore
ordinal: 100000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
After the two-client Stonewall run the five following isolated runs exited immediately or produced no pictures. The game returned 3221225781. These runs cannot verify play.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Identify why the isolated process failed and recover the sandbox without changes to the owner's operating system or game. Re-run each affected check, retain evidence, and prevent repetition after a LAN run.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Inspect the isolated artifacts, process exit and runner setup. Restore only generated sandbox support files or correct the runner. Resume game-only muted tests with the last verified mod files.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
At T145025Z, T145030Z, T145032Z, T145033Z and T145035Z the previous LAN run had cleaned up HedgefireLanShim.dll. The isolated executable remained, and the runner checked its timestamp only. The runner now checks for the library too. T192943Z regenerated it automatically, reached the game loader and continued past the previous immediate failure. Reruns in progress.
<!-- SECTION:NOTES:END -->
