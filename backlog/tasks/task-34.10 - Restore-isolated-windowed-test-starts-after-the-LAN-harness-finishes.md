---
id: TASK-34.10
title: Restore isolated windowed test starts after the LAN harness finishes
status: Done
assignee: []
created_date: '2026-12-30T19:27:45Z'
updated_date: '2026-12-30T19:58:02Z'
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
- [x] #1 Identify why the isolated process failed and recover the sandbox without changes to the owner's operating system or game. Re-run each affected check, retain evidence, and prevent repetition after a LAN run.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Inspect the isolated artifacts, process exit and runner setup. Restore only generated sandbox support files or correct the runner. Resume game-only muted tests with the last verified mod files.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
At T145025Z, T145030Z, T145032Z, T145033Z and T145035Z the previous LAN run had cleaned up HedgefireLanShim.dll. The isolated executable remained, and the runner checked its timestamp only. The runner now checks for the library too. T192943Z regenerated it automatically, reached the game loader and continued past the previous immediate failure. Reruns in progress.

After the automatic rebuild T192943Z (Germany), T193530Z (Panzer Elite speech), T194019Z (intro), T194340Z (British), T194853Z (Panzer Elite) and T195334Z (US) all launched successfully. The five matches passed 36 game checks in total. The intro yielded 103 frames. Its early window requests predate the window, as recorded on TASK-8.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Recovered all affected checks without changing the owner installation. The tested runner rebuilds a missing shared library before the next isolated launch.
<!-- SECTION:FINAL_SUMMARY:END -->
