---
id: TASK-28.29
title: Investigate the first failed LAN guest departure in the 1.2.0 suite
status: Done
assignee: []
created_date: '2027-01-02T05:01:13Z'
updated_date: '2027-01-02T05:41:31Z'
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
- [x] #1 Preserve both reports and identify whether there was a networking defect or an incomplete harness run. Verify the clean case through the ordinary checks.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Read both peer logs and timings, inspect every LAN test for exit or desync markers and compare with the current launcher behavior. Repeat in isolation if necessary.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Host exited 0xFFFFFFFD at 05:19:59 in the first attempt 031504Z. DXGI_ERROR_DEVICE_REMOVED and dx10error.c/63 in host-warnings match System nvlddmkm 153 at 05:19:32. No desync in either peer log. Second run 032003Z passed five scene checks, surviving guest departure and reaching the host end. Treat the first LAN process loss as an unsafe result in the publisher as well. Add a regression test for failed LAN scene records, retain the original in the parallel archive, and require a fresh exact serial run.

Three focused tests reproduced acceptance of a LAN host exit, desync and crash reporter hidden by a passing retry. After the stricter LAN check, 52/52 registration, shortcut, release_flow, release_publish and release_tests checks passed. Queued fresh official serial runs after the other three test cases, retaining the original archive plus matched driver events.

20270102T052603Z-lan-plain-stonewall-leave passed the ordinary serial gate. Both peers loaded at 281.7 s, guest closed at 295 s, and the host finished five checks at 532.6 s. No sync error, no crash reporter. The parallel evidence and matched driver event remain in the serial-recheck archives.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
A display driver reset interrupted the first host. A clean serial run completed guest departure, and the release gate now rejects a hidden fatal LAN result.
<!-- SECTION:FINAL_SUMMARY:END -->
