---
id: TASK-1.5
title: >-
  The headquarters' first page holds upgrades only, and units are bought on
  their own pages
status: Done
assignee:
  - '@claude'
created_date: '2026-12-26T10:19:01Z'
updated_date: '2026-12-26T18:23:01Z'
labels:
  - stonewall
  - headquarters
dependencies: []
documentation:
  - Hedgefire/Source/docs/stonewall.md
parent_task_id: TASK-1
priority: high
type: enhancement
ordinal: 6000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
In the original Stonewall nothing can be bought on the headquarters' first page: it holds upgrades, and the units stand in submenus. The owner asks for that order again. There are more units than free cells, so the submenus need pages to turn, so that every unit can be seen and chosen.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The first page buys no unit: it holds the upgrades and the ways into the submenus
- [x] #2 Every unit of the side is reached from there, and a submenu with more units than cells turns its pages forward and back
- [x] #3 A unit that is not open yet shows which upgrade opens it
- [x] #4 Back is always in the same cell, and the card is on its first page again when the headquarters is selected anew
- [x] #5 Computer teammates still buy everything
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [x] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [x] #3 The matching page under Hedgefire/Source/docs and the line in CHANGELOG.md are part of the same commit
- [x] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
1. config/stonewall.json: two menus of units with four pages of nine cells, the first page for upgrades only.
2. build-stonewall.js: the engine's unit pages 1 to 8, and pages 9 and 10 as the two menus' own buttons (a page's button is drawn with that page's picture and words).
3. build-command-card.py: the two buttons on the first page, the neighbours' buttons on every page.
4. stonewall_panel: the whole way by clicks, on both sides.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
**Proof.** stonewall_panel: US 20261226T141016Z, 39 of 39 (the first page's nine upgrades, both menus and their eight pages turned by clicks, "Requires: Infantry Training 2" on a locked unit, Back in its cell, the first page again when selected anew), Wehrmacht T132537Z. stonewall_units: all 66 units of each side (T155303Z, T155429Z). Computers buy units and upgrades through the match (T152845Z: 75 units and 41 steps).

**Correction:** by wave 13 of T152845Z the four computers had bought 68 units, 31 steps of the lines and 14 of capacity (not the numbers above).

**Definition of done:** before: the first version's first page, half of it six portraits of soldiers and vehicles that opened pages (20261226T022258Z, picture 01-card). After: the runs above.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
The first page sells upgrades only; units are bought in two menus of four pages each, with Back, page before and page after always in the same cells.
<!-- SECTION:FINAL_SUMMARY:END -->
