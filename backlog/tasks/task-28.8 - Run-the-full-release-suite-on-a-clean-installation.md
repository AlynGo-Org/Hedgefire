---
id: TASK-28.8
title: Run the full release suite on a clean installation
status: In Progress
assignee: []
created_date: '2026-12-30T01:54:22Z'
updated_date: '2027-01-02T10:21:30Z'
labels:
  - release
  - maps
dependencies:
  - TASK-28.7
parent_task_id: TASK-28
priority: high
type: chore
ordinal: 78000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Use the release driver for the full gameplay matrix, maps, startup repetitions, skirmishes and lobby checks with a clean game. Recheck every previously failing case on the candidate.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Record the manifest digest, exact totals and logs from the current payload.
- [ ] #2 Explain and resolve any new failures. The previous version’s failure review cannot stand in for proof.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Run release.py test --slots 3 with a separate game and profile per slot. The existing runner throttles extra games above 75% CPU and waits for the player's game to close. All 430 cases, including 86 maps and seven serial network checks, need evidence against this new payload. No reuse from 1.1.1. Review the first and final attempts and keep the evidence.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Paused at the owner's request on 2026-12-30. The preparation driver stopped during identity checking, before packaging. Only highlights.md was written in the 1.1.1 release folder. No candidate exists. Keep prior test evidence separate from any future build.

2027-01-01. Starting all 430 cases on the new 1.2.0 digest d8e7a685975acb37026ac5176dc83df266274ab85d6aae18c00e116ee5536aa7. Local progress log local/120-suite.log, atomic ledger local/releases/1.2.0/tests.json. The serial estimate excludes time waiting on other CPU use.

2027-01-01. The session interruption stopped the local runner after ten completed passes. The two remaining folders lack final results. Confirm no processes are left, preserve their evidence, and resume the same digest from the atomic ledger with separately logged workers. Verify the resumed process and protect subsequent progress.

Resumed 2027-01-01. All ten completed passes retained on the same digest, including all 20 starts with zero startup crashes. Repeating only interrupted or not-yet-run cases. Resume logs local/120-suite-2.log and .err and PID file beside them.

At 231/430 all 86 maps had loaded and passed, with one first-attempt AI opening timeout on Tali-Ihantala. 229 latest attempts passed. Two scenario failures still require proof, as do the three earlier display resets. Independent serial rechecks queued after the runner exits, original report retained.

Original 430/430 release lines completed. Latest attempts 427 passed, 3 failed. The unmodified gate also blocks 3 lines with driver loss on the first attempt. All LAN lines finished. Full original report archived byte for byte before running the independent serial diagnostics, SHA-256 8adab2a3510df1d85ab0735d4808094508692e0586d1e53a0b8014c5af8e4684.

Official release status for payload d8e7a685975acb37026ac5176dc83df266274ab85d6aae18c00e116ee5536aa7 is 430/430 passed, 0 failed, 0 missing. See local/releases/1.2.0/tests.json, serial-recheck-01 and serial-recheck-02, local/120-suite-2.log, 120-regular-retry.log and 120-serial-recovery.log. Follow-up diagnoses and the real two-PC check remain distinct from that tally.

With the two-PC proof now complete, the remaining work is diagnosis of nonfatal first-attempt assertions. All 430 release lines and all 86 maps passed on the accepted digest. No known issue waiver is used. Supplementary tests are kept in diagnostics-120, outside the official ledger.

Supplementary cases have their own results outside the release ledger. The remaining cross-army officer cases are 08 to 10 in the local follow-up plan. Run these serially after the main release test processes finish, with a pause for the hosted draft smoke.
<!-- SECTION:NOTES:END -->
