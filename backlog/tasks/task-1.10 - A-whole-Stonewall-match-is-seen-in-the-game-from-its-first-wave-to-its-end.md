---
id: TASK-1.10
title: A whole Stonewall match is seen in the game from its first wave to its end
status: Done
assignee:
  - '@claude'
created_date: '2026-12-26T10:19:50Z'
updated_date: '2026-12-26T18:23:03Z'
labels:
  - stonewall
  - tooling
dependencies:
  - TASK-1.4
documentation:
  - Hedgefire/Source/docs/stonewall.md
parent_task_id: TASK-1
priority: medium
type: chore
ordinal: 13000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
On 2026-12-26 no match was watched in the game from the first wave to the last in one go. The longest reached wave 15 of 16 and was closed by the test's time limit; the last wave, the relief column and the end were tested by themselves.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A match of 16 waves runs in the game from its preparation to the relief column and the end, without a hand in between
- [x] #2 No part of the scripts fails in it, and the pace stays playable to the last wave
- [x] #3 How the defenders stood wave by wave is written into Hedgefire/Source/docs/stonewall.md
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
**20261226T164011Z** (stonewall_match --part free, Dawnville, US, four computers, headquarters that can fall): held in wave 16 after 37 minutes of the game, 4 bosses, 5 events, 3 of 4 missions, 259 squads sent, 295 enemies fallen, 42 squads lost before the last wave, 616 men filled up; the relief column came and the match ended by itself. 0 errors of the scripts. The pace: 2266 seconds of the game in 600 seconds of the clock, so nearly four times the normal speed with 60 squads of defenders. Wave by wave in docs/stonewall.md.

The other four maps to wave 7 with four computers: T170757Z, T171133Z, T173151Z, and Urban Battle to wave 13 T152845Z.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
A whole match of sixteen waves runs in the game by itself, from the preparation to the relief column, without a script error and at a playable pace; the table of its waves is in docs/stonewall.md.
<!-- SECTION:FINAL_SUMMARY:END -->
