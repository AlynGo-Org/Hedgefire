---
id: TASK-20
title: Check British AI purchases under infantry only and limited reserves
status: Done
assignee: []
created_date: '2026-12-28T11:35:34Z'
updated_date: '2026-12-30T02:39:06Z'
labels:
  - ai
dependencies: []
priority: high
type: bug
ordinal: 47000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
In the combined game options test on the 1.1.0 raw game, the British AI made infantry after its reserve was spent and the queue was empty. T104325Z on 2026-12-28 counted three and T104726Z counted one. The second game also logged a Bofors gun while infantry only was on. Both matches completed without a fatal script error. Check for spawned crews as well as direct purchases.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Explain each extra squad and prove the intended infantry, gun and reserve limits in the combined game_options case.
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
Distinguish the AI order, construction, passenger, crew or scripted source of post-reserve infantry. Trace the Bofors and verify combined options with the original game settings.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
20261229T170904Z exposed the standalone Bofors construction path. 20261230T014448Z passed the gun checks but a commonwealth_securement_team_ability call produced an extra squad beyond the queued FHQ Tommies. Cover direct construction and infantry calls at zero. Verify arrival blueprints against queued entries, including squads lost during the watch.

20261230T020611Z-game_options passed 43/43 on the isolated installation. The British AI had no outstanding squads when the reserve was locked, ordered no replacements and received none, including squads lost in battle. The earlier attempts identified the separately built Bofors and the mobile securement call-in. Repeat on the same game files before closing.

20261230T023352Z repeated 43/43, including British field guns, emplacements, HQ trucks and the empty reserve. Both final runs saw zero new squads with zero queued at lock. The reserves-spent capture displays zero soldiers. Verified all three squad-producing action field forms and the construction lists for players and AI.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Closed two routes around the limits. Direct gun construction now respects Infantry Only. At zero reserves 43 crew-producing constructions and 79 squad call-ins are blocked. Existing queue entries are still allowed to finish.
<!-- SECTION:FINAL_SUMMARY:END -->
