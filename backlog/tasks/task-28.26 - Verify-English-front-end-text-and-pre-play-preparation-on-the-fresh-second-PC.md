---
id: TASK-28.26
title: Verify English front-end text and pre-play preparation on the fresh second PC
status: Done
assignee: []
created_date: '2027-01-01T21:49:49Z'
updated_date: '2027-01-02T05:09:44Z'
labels:
  - release
  - launcher
  - localization
dependencies: []
parent_task_id: TASK-28
priority: critical
type: bug
ordinal: 123000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The first silent game start after headless sync displayed numeric No Range placeholders in an original game dialog. Identify whether the release or a missing pre-play step caused it.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Show actual English menu and dialog text on the installed candidate, preserve the original game locale file and document the correct launch path. Do not mask a failed normal player launch.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Inspect the published launcher preparation behavior and local language files on the two machines. Close only the test process and use the normal launcher's pre-play method. Verify with a game-window image, without global input or a desktop capture.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Headless sync is distinct from Play. Ran the actual ArtworkRotation.Apply method from the locally installed release launcher library on each PC. Both produced 25 aliases and English UCS SHA-256 f85f8e5c4a4cb03975aa955fa72a06b946cd2144299251c5b35a1f6f45de1a08. Original UCS a5151eb14ca9d06c07ffd18055d495aaf9f1122e1d02e2fd705a64ced0160665 unchanged. A game-only dialog image now shows the English request for the original game disc. Check available installation media and obtain the player's licensed disc if needed.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
A headless sync followed by a direct process start missed the launcher's English preparation. Called the real pre-play method from the installed candidate library. A new game-window capture showed English text in the same dialog. The stock file hash stayed identical. Documented the distinction from normal Play. Entering the menu still requires the original disc.
<!-- SECTION:FINAL_SUMMARY:END -->
