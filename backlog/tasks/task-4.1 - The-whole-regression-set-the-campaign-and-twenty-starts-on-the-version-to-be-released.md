---
id: TASK-4.1
title: >-
  The whole regression set, the campaign and twenty starts on the version to be
  released
status: Blocked
assignee: []
created_date: '2026-12-26T10:19:51Z'
updated_date: '2026-12-27T16:11:56Z'
labels:
  - release
  - tooling
dependencies: []
documentation:
  - Hedgefire/Source/docs/runtime-testing.md
parent_task_id: TASK-4
priority: high
type: chore
ordinal: 15000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Between releases a change runs only its own case (the owner's decision of 2026-12-16). So the full set has not run since the December features were built: the Company Commander trees of four armies, officers, houses with twice the soldiers, crew population, Stonewall, the link layer. It belongs before a release, once.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Every case that is no probe has run for each army it takes, and each failure is mended or explained
- [x] #2 Twenty starts without a crash, a mission of the campaign and an ordinary skirmish are played by the tests
- [ ] #3 The load of all rules together is measured again (batch_load) and stays playable
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
The 1.1.0 release candidate still needs the in-game set, including startup, LAN, campaign and four stock skirmishes. Test progress is tied to the digest reported by release.py status. A mission reaching the loading screen is insufficient.

All 20 launches passed on the launcher-installed raw game, 20261227T153143Z-boots. The first US and Wehrmacht stock skirmishes also passed. Campaign evidence is still required.

All four skirmishes on stock Angoville Farms passed, including Commonwealth 20261227T154740Z-smoke and Panzer Elite 20261227T154924Z-smoke. AI and map tests continue separately. The twenty boots were on the same payload.

Campaign run 20261227T160222Z-campaign used a fresh launcher install, a temporary profile, and the real Tiger Ace menu. Villers-Bocage began with one player and three computers. The first objective became active, the Tiger moved on command and the convoy count went from 13 to 10. The window was closed by its test with no fatal SCAR or AI error. This was an opening engagement test, not a complete playthrough.
<!-- SECTION:NOTES:END -->
