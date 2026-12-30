---
id: TASK-23
title: Investigate the US computer leaving six field defences unbuilt
status: Done
assignee: []
created_date: '2026-12-28T17:38:31Z'
updated_date: '2026-12-30T03:28:59Z'
labels:
  - ai
dependencies: []
priority: high
type: bug
ordinal: 50000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The original two trials were cut short. After allowing enough time for four phases, solo runs 20261228T144922Z and T145907Z ended normally. The US AI did not finish the .50 cal nest, slit trench, secure nest, airborne MG nest, quad trailer or M55. The second run also missed the heavy mine. It did build other structures.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Prove the AI can finish each construction in a raw skirmish or explain and correct the test conditions.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [x] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [x] #3 The matching page under _Modding/docs and the line in docs/changes.md are part of the same commit
- [x] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Trace build permission and builders per phase, then verify every missing US defence with live completion checks.

For the US case present only the actual outstanding items of each phase to the stock defence and securing budgets. Leave demand conditions, production permissions, builders, placement and timing intact. Log failed list matches and require every construction to finish.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
The prior case switches companies in one match. Trace the AI build list, prerequisites, unit counts and site availability in each phase, including the heavy mine that failed intermittently.

The stock securing list includes an observation post, and the general list includes unrelated emplacements, all competing for the same sites. Existing attempts observed other buildings taking the available slots.

20261230T022159Z-ai_defences completed 10 of 11 constructions. Six of six in phase one, M55, quad trailer, forward HQ and heavy mine all finished. The Airborne MG nest was never started. Compare phase two in isolation with the full run. Trace availability, builders, AI conditions and placement before changing any expectation.

20261230T031006Z-ai_defences with --part 2 passed 6/6 in isolation. M55, quad trailer and MG nest were complete by 80, 96 and 108 s. The MG requires Infantry Company to be absent. Start with the two Airborne phases in the combined game, preserve --part numbering and defer cleanup until after each capture. The first snapshot showed the site after cleanup.

20261230T031437Z passed all four Airborne checks (MG nest at 98 s). A new ownership check then raised an engine error for a neutral slit trench. Guard World_OwnsEntity before reading a player. Track fresh construction separately from pre-existing neutral cover and keep the requirement for completion.

20261230T032156Z-ai_defences passed 17/17 with all 11 constructions complete. Airborne MG 128 s, quad trailer 180 s, M55 70 s, .50 cal nest 138 s, trench 414 s, secure nest 294 s and heavy mine 50 s. Capture 02 shows the finished Airborne nest with its crew. The game reported no fatal script or art errors.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Run Airborne first and isolate the outstanding entries in the stock defence and securing lists. The AI still selects sites and sends its builders. Match the trench to the construction site that the AI owned before completion. Normal purchase frequencies are outside the scope of this case.
<!-- SECTION:FINAL_SUMMARY:END -->
