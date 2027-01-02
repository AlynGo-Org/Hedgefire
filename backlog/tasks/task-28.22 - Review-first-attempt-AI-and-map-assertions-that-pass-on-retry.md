---
id: TASK-28.22
title: Review first-attempt AI and map assertions that pass on retry
status: Done
assignee: []
created_date: '2027-01-01T21:01:53Z'
updated_date: '2027-01-02T10:17:11Z'
labels:
  - release
  - computer-players
  - tooling
dependencies: []
parent_task_id: TASK-28
priority: high
type: chore
ordinal: 119000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Record and investigate intermittent failures including the heavy mine, AI orders and weapon production, and map openings.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Explain discrepancies from both attempts, track any actual defects separately and retain the evidence.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Compare the two attempts, isolate deterministic issues from AI behavior and inspect additional retries as the suite progresses.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Compared the saved first and second runs. The US AI heavy mine was absent in 161406Z then built at 30 s in 162858Z. The PE AI order run 163504Z missed the halftrack posture, quad ground hit and stubby departure. 164544Z hit the jeep and moved the tank but reports engine refusal for the halftrack. Commonwealth 173724Z and PE 190301Z queued only anti-tank weapons after the tank appeared. The first handed over 2/3 and the second laid both. The repeat runs 174615Z and 190912Z queued 2 and 1 infantry items, handing over 3/3 and 1/2 respectively. Tali-Ihantala 203202Z completed loading with a slow AI opening. Its repeat 203522Z passed all five checks with the last departure at 34.5 s. Review the AI controls, posture refusals and whether loadout and placement affect the choices before closure.

Compared the minute logs against the AI rules. The PE AI had no eligible receiver from minutes 5 through 9 and all receiving squads were full on the first drop. This reproduces the previously accepted capacity limitation described under Measured (2026-12-11) in docs/weapon-production.md. The British run had one eligible receiver and the unlock, so lack of space alone does not explain that delay. Both shop cases logged every made item as handed over or laid. The PE AI order case logs an engine refusal as information instead of checking that posture. Track the remaining uncertainty separately.

Verified the original reports again. The US builders never placed a heavy mine in the first opening. On the identical line they began it at 16 s and completed it at 30 s. Both Tali-Ihantala runs had six populated bases and 17 points, no missing models, fatal SCAR or AI errors. The last AI departure missed 60 s once and finished after 34.5 s on retry. Both runs exited 0. No map loading failure. Independent production and posture evidence belongs to TASK-28.30 and TASK-28.31. Retain the timing and construction variability as observations, without claiming their exact causes.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Separated a slow opening and a missed AI construction from load errors, tracked the confirmed missing upgrade prerequisite and shop diagnostics independently, and kept all original evidence.
<!-- SECTION:FINAL_SUMMARY:END -->
