---
id: TASK-28.19
title: Diagnose three abnormal game exits during the parallel 1.2.0 suite
status: In Progress
assignee: []
created_date: '2027-01-01T21:01:50Z'
updated_date: '2027-01-02T05:04:22Z'
labels:
  - release
  - engine
  - tooling
dependencies: []
parent_task_id: TASK-28
priority: critical
type: bug
ordinal: 116000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The first attempts of officers, Stonewall Boucamps and Stonewall seats exited with -3. Each second attempt passed. A crash or failed start blocks release.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Preserve the first attempt evidence, identify the cause and prove a fix or safe recovery on the exact build. No ignored unsafe exits.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Read result files, timestamps, logs and related Windows events. Verify whether the failures are gameplay, startup or host resource problems. Keep the release blocked until resolved.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Each original log shows the D3D10 device removed fatal exit in spDx10.dll (code -3). Windows System log has three matching nvlddmkm 153 events at 19:58:12, 20:24:49 and 20:36:04 local, all inside the three affected sessions. This matches the documented external driver reset in docs/runtime-testing.md. Retain all original results and rerun exactly these three cases alone on the same payload after the parallel suite.

Snapshot the System event timestamps and the original results before rechecks. Queue one game at a time once the primary suite ends, using an independent report with the same digest, exact arguments and real exit records. Review both reports before using any new runs. Never change the publisher checks or classify an abnormal exit as a pass.

Verified the two initial Stonewall rechecks passed in isolation and the officer recheck reached normal exit, but two crew assertions need resolution under TASK-28.28. A fourth external reset is recorded under TASK-28.29. Move only the four invalidated lines with matched Windows events and exact log evidence into a private, retained archive and re-run those lines through the standard release runner. Never reuse their retry as the replacement. All four must have new clean game evidence.
<!-- SECTION:NOTES:END -->
