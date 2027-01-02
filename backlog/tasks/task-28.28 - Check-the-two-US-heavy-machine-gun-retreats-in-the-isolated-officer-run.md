---
id: TASK-28.28
title: Check the two US heavy machine gun retreats in the isolated officer run
status: Done
assignee: []
created_date: '2027-01-02T05:00:05Z'
updated_date: '2027-01-02T10:21:29Z'
labels:
  - release
  - testing
  - gameplay
dependencies: []
parent_task_id: TASK-28
priority: high
type: bug
ordinal: 125000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The isolated officers run on the 1.2.0 build ended normally. Two crews stopped 20.7 m and 20.1 m from the destination.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Prove the two crews reach the correct officer under the intended conditions, with no error or crash. Retain the original failed evidence.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Compare the logs, retreat timing, path, officer position and destination checks before repeating the exact tests. Do not waive failed assertions.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
The old test measured the position two seconds after the retreat flag dropped, without checking whether the crew was still moving. Log both the original measurement and movement, then require a stop before measuring the final distance. Keep the 18 m limit and the 45 second timeout. Verify in the game.

20270102T052014Z completed all 43 checks with exit 0. Both observed US gun sections were stopped at the two second sample, 11.4 m from the Ranger Captain and 11.6 m from the Airborne HQ team, against the unchanged 18 m bound. A third crew was 15.1 m from the retreat point. The earlier failed run did not report movement state, so its precise cause remains unproven. Check the same polling code on the other three armies in isolated copies.

The target condition for both US crews is proven on the current digest by the 43-check official run. The two-second observation and the final distance are both retained. Additional cross-army regression runs 08 through 10 are queued with the supplementary checks under TASK-28.8.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Verified both named US crew destinations and the unchanged bounds with the new stopped-state check. Kept the earlier failed run and its uncertainty. Cross-army checks are supplemental.
<!-- SECTION:FINAL_SUMMARY:END -->
