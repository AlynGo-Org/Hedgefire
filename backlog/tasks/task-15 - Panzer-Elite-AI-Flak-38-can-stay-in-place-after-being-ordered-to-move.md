---
id: TASK-15
title: Panzer Elite AI Flak 38 can stay in place after being ordered to move
status: Done
assignee: []
created_date: '2026-12-28T07:19:13Z'
updated_date: '2026-12-30T02:53:24Z'
labels:
  - ai
dependencies: []
priority: high
type: bug
ordinal: 42000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
On stock 1.1.0, ai_orders --enemy-race axis_panzer_elite --win-condition zannihilate, 20261228T070304Z and 20261228T071038Z. The quad gun took its position but stayed at zero metres after movement orders while attacking. The case requires at least 12 m. Both matches completed with exit 0 and no fatal script or art error. Investigate the unit and the setup in a gameplay session.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The in-game check shows at least 12 m of movement or proves that this is a stationary gun and verifies the intended order instead.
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
Identify the Flakvierling variants in data and live play. Test movement of mobile crews and effective fire and mode change of fixed defences.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
The Flakvierling on the nest uses tp_stationary. In 20261229T171512Z it took anti-air mode, left it and damaged the jeep without leaving the mount (0.0 m). The mobile squads retain the 12 m movement check. A separate page-turn check timed out in this partial run. Verify the full case.

20261230T014956Z full and T021659Z focused both passed the mount check. The quad returned to ground fire and hit the jeep, 0.2 m and 0 m respectively from its original position.

20261230T024206Z-ai_orders passed 190/190. The mount moved only 0.2 m and hit the jeep after returning to ground fire. Reviewed the crew and mount in capture 01.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
The nest has a stationary team weapon. Require effective fire after a mode change for this gun and retain the original 12 m movement requirement for mobile weapons.
<!-- SECTION:FINAL_SUMMARY:END -->
