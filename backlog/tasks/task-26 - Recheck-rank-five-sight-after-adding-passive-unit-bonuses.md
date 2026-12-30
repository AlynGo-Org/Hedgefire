---
id: TASK-26
title: Recheck rank five sight after adding passive unit bonuses
status: Done
assignee: []
created_date: '2026-12-28T17:38:32Z'
updated_date: '2026-12-30T02:42:39Z'
labels:
  - veterancy
dependencies: []
priority: high
type: bug
ordinal: 53000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
In T130225Z and T130435Z the Sherman and US machine gun measured 82.5 m and the sniper 127 m. In T121606Z and T121833Z the Panzer IV measured 82.5 m, the MG42 72.5 m and the sniper 127 m. Existing assertions use earlier base values. Check the interaction of stationary bonuses and rank effects before changing gameplay.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Document the intended base and rank effects for each unit and prove their actual combined sight in both army cases.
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
Measure stationary and base sight. Preserve the fixed stationary bonus separately from rank scaling. Prove the US and Wehrmacht cases in game.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Owner decision: only base sight scales for tanks and machine guns. 20261229T165803Z and T170108Z passed 27 and 66 checks. Tanks 55 m at rest before promotion, 72.5 m after, Sherman moving 52.5 m. Five-star MGs 72.5 m, US and German snipers 70 and 80 m. T171237Z found 78 m at the US first and fourth stars. Test a US-only standing bonus requirement to reach 65, 66, 70 m with unchanged stock ranks.

20261230T020335Z passed 31/31. A US-only ability gate produced 65 m at rank zero, 66 m at ranks one and four and 70 m at rank five. The stock rank check passes. Repeat the German case on this revision.

20261230T023847Z repeated 66/66 with the final ability requirements. The stationary Panzer IV rose from 55 to 72.5 m, the MG42 measured 72.5 m, the sniper 80 m, the Puma 52.5 m and the motorcycle 82.5 m. The US case T020335Z passed 31/31. Reviewed the Panzer rank panel and verified the generated Stonewall rank descriptions. AI and player squads share the same rank data.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Applied rank scaling to base sight and kept the stationary bonus flat on tanks and machine guns. Reconciled the earlier MG42 bonus and prevented the standing sniper bonuses from multiplying the fifth rank.
<!-- SECTION:FINAL_SUMMARY:END -->
