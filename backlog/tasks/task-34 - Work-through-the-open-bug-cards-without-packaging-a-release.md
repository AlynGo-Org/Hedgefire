---
id: TASK-34
title: Work through the open bug cards without packaging a release
status: Done
assignee: []
created_date: '2026-12-30T07:14:32Z'
updated_date: '2026-12-30T20:06:21Z'
labels:
  - tooling
  - stonewall
dependencies: []
priority: high
type: chore
ordinal: 90000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The owner switched from the 1.1.1 installer to the open board bugs. Address TASK-1.2, 31, 29.10, 29.3, 29.4, 29.5, 29.7, 29.8 and 8. Leave enhancements, feature requests and private screenshots alone. Retain the completed fixes and report each bug on its original card.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Assess the sound blocker and the Stonewall lobby behaviour. Record what can be tested locally and what needs the second computer.
- [x] #2 Each open bug has its own before and after results or a specific recorded blocker. Verify builds and documentation with the fixes.
- [x] #3 Keep the user's card text and images private. No setup, upload or publication during this batch.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Handle available critical checks and high priority gameplay bugs first. Check each affected build, reproduce in isolated games only and keep board evidence current. Track any new outcome before starting it.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Stopped preparation before any package was built. Nine open bug cards at intake including a partially verified speech bug, two high-priority Stonewall items, five medium playtest reports and the low-priority intro timing report. The four TASK-29 non-bug requests remain deferred.

Post-reboot US and German warning checks pass. Two clients on one PC do not meet the two-machine requirement. The owner selected strict Infantry. All five map checks passed.

All nine affected build checks passed, including generated portraits and both decorator layouts. The Infantry and artillery cards are closed in 7e66ffad. Game-only verification and potential mixer limitations remain on the individual cards.

Six bug cards now closed. In addition to the gameplay tests, the Stonewall clients passed 20 checks each and 54 matching log lines. TASK-1.2 has replies on all four armies but still needs a second physical computer. TASK-8 has no multi-second drift in 20 measured frames, pending the owner's normal-start listening check. Remaining weapon and deployment work is separate.

After all checks, six of nine bug cards have proof and are closed. TASK-29.7 has 28 single-player checks and 9 on each LAN client, pending audible words and a campaign shop. TASK-1.2 needs two physical machines. TASK-8 needs the owner's normal-start listening check. TASK-34.3 and TASK-34.8 track additional listening checks. TASK-34.6 confirms local deployment and backup. Private owner cards and images were kept out of Git. No release suite, setup, tag, upload or publication in this batch.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Finished the locally testable bug work, applied the verified changes and recorded the remaining audio and two-machine requirements on their own cards. Packaging stays paused.
<!-- SECTION:FINAL_SUMMARY:END -->
