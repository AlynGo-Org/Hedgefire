---
id: TASK-24
title: Check the British AI rally order for a depleted squad
status: Done
assignee: []
created_date: '2026-12-28T17:38:31Z'
updated_date: '2026-12-30T03:05:23Z'
labels:
  - ai
dependencies: []
priority: high
type: bug
ordinal: 51000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
In 20261228T123522Z and T123741Z a British Tommy squad received two orders but remained 58 or 59 m from the rally point at 90 s. Both matches completed without other failed assertions.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Show a depleted squad rallying in the officers case, or document the specific action that preempts it.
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
Measure what order and target the British squad has before and during the retreat. Verify the entire rally under fire.

Read each officer retreat ability's own negative entity requirement. Check the same exclusion before spending the AI retry timer. Repeat the officer cases for the armies sharing the rule.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
1.1.0 reported a full squad of five at 40 percent health, two gather orders and 59 m remaining. Check stance, order page, leadership target and actual retreat before calling a fix.

The British retreat_to_captain_ability is forbidden when cw_retreat_point exists. The AI checks the captain first. The same negative gate appears on the US, Wehrmacht and Panzer Elite officer variants.

20261230T020102Z on the earlier build reproduced 2 ineffective orders and 58 m left. The squad had neither a cover stance nor its second page active when asked to retreat. The generator now records each negative retreat-point requirement. British, American, Wehrmacht and Panzer Elite checks are queued.

Capture the rally position before cleanup to compare the sight of the squad and point with the measured distance. Retain the original assertion and time limit.

20261230T021940Z-ai_orders passed all 10 assertions. An unhurt British squad stayed in place. At 40 percent health, the same five men retreated on one order in 9.75 s to within 13 m of the point. The rally capture shows the group beside the point. Repeat and check the other factions.

Panzer Elite 20261230T024206Z produced a single order and a 10.5 s retreat to within 11 m of the point. The full game passed 190/190.

20261230T025254Z US 10/10, T025643Z Wehrmacht 7/7 and T030005Z repeat British 10/10. Each used one order to get within 6 m, 13 m and 15 m respectively. Together with the Panzer Elite and first British results this covers all armies.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
The AI honours the officer ability restriction when a retreat point is present. Hurt squads reached the active point in all four armies. Unhurt squads stayed put.
<!-- SECTION:FINAL_SUMMARY:END -->
