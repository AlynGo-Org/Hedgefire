---
id: TASK-28.29
title: Investigate the first failed LAN guest departure in the 1.2.0 suite
status: In Progress
assignee: []
created_date: '2027-01-02T05:01:13Z'
updated_date: '2027-01-02T05:07:24Z'
labels:
  - testing
  - network
  - release
dependencies: []
parent_task_id: TASK-28
priority: critical
type: bug
ordinal: 126000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The Stonewall leave LAN line passed on retry after an initial not passed result. A desync or crash blocks release.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Preserve both reports and identify whether there was a networking defect or an incomplete harness run. Verify the clean case through the ordinary checks.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Read both peer logs and timings, inspect every LAN test for exit or desync markers and compare with the current launcher behavior. Repeat in isolation if necessary.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Host exited 0xFFFFFFFD at 05:19:59 in the first attempt 031504Z. DXGI_ERROR_DEVICE_REMOVED and dx10error.c/63 in host-warnings match System nvlddmkm 153 at 05:19:32. No desync in either peer log. Second run 032003Z passed five scene checks, surviving guest departure and reaching the host end. Treat the first LAN process loss as an unsafe result in the publisher as well. Add a regression test for failed LAN scene records, retain the original in the parallel archive, and require a fresh exact serial run.

Three focused tests reproduced acceptance of a LAN host exit, desync and crash reporter hidden by a passing retry. After the stricter LAN check, 52/52 registration, shortcut, release_flow, release_publish and release_tests checks passed. Queued fresh official serial runs after the other three test cases, retaining the original archive plus matched driver events.
<!-- SECTION:NOTES:END -->
