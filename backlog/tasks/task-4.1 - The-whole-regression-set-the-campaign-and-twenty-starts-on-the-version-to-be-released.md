---
id: TASK-4.1
title: >-
  The whole regression set, the campaign and twenty starts on the version to be
  released
status: Done
assignee: []
created_date: '2026-12-26T10:19:51Z'
updated_date: '2026-12-28T17:41:30Z'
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
- [x] #1 Every case that is no probe has run for each army it takes, and each failure is mended or explained
- [x] #2 Twenty starts without a crash, a mission of the campaign and an ordinary skirmish are played by the tests
- [x] #3 The load of all rules together is measured again (batch_load) and stays playable
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
The 1.1.0 release candidate still needs the in-game set, including startup, LAN, campaign and four stock skirmishes. Test progress is tied to the digest reported by release.py status. A mission reaching the loading screen is insufficient.

All 20 launches passed on the launcher-installed raw game, 20261227T153143Z-boots. The first US and Wehrmacht stock skirmishes also passed. Campaign evidence is still required.

All four skirmishes on stock Angoville Farms passed, including Commonwealth 20261227T154740Z-smoke and Panzer Elite 20261227T154924Z-smoke. AI and map tests continue separately. The twenty boots were on the same payload.

Campaign run 20261227T160222Z-campaign used a fresh launcher install, a temporary profile, and the real Tiger Ace menu. Villers-Bocage began with one player and three computers. The first objective became active, the Tiger moved on command and the convoy count went from 13 to 10. The window was closed by its test with no fatal SCAR or AI error. This was an opening engagement test, not a complete playthrough.

Batch run 20261227T160959Z finished all 12 phases with 206 squads, 1024.375 simulation seconds in 1384 real seconds in parallel. The old Boucamps test points to the replaced stock operation. Five shop cases still request manual ACTION presses while the release runner listens only for click lines. Correct the test inputs and rerun. First results remain in local/runs.

The game loaded the wrong Boucamps file in the obsolete stock test and case.scar stopped. With stonewall_boucamps_town the same case passed (20261227T205049Z). The automatic shop button sequence passed the US queue, cancellation and delivery checks in 20261227T205520Z. Pioneer first aid passed on its current page in 20261227T205248Z. A different grenadier check needs a repeat. Several simultaneous games logged DXGI_ERROR_DEVICE_REMOVED. All affected cases must be checked again, independently of any clean retries.

American weapons 20261227T205741Z passed 85 checks. Infantry orders 20261227T210616Z, Stonewall warning events T210843Z, British artillery T211254Z and the Panzer Elite support test T211659Z passed using the current command pages, real shared timers and an explicit squad target. No unit rules changed. The warning test checks events, not the recorded speech.

All six network scenarios passed on two isolated copies of d5ee1f8436b9 on 2026-12-28. Logs 20261228T061335Z (Stonewall), T062739Z (lobby and replay), T064238Z (Stonewall leave), T065027Z (tunnel interruption), T065556Z (plain) and T070000Z (different release). All 34 checks passed with zero crash reporters. This was loopback testing on one machine.

Reviewed 20261228T070304Z and T071038Z on final payload d5ee1f8436b9. Both Panzer Elite AI runs exited 0 with the same two gameplay failures. TASK-15 and TASK-16 track them, with a player-facing note linked to both runs. The test stays failed. Sleep-interrupted attempts are retained separately in local/runs.

Solo load check 20261228T072544Z on the rebuilt raw game finished all twelve phases with no failures in 982.7 s including startup. Under activity, 38.73 wall seconds per game minute with rules on versus 47.39 off. After activity, 61.66 versus 60.20, a 2.43 percent difference with 206 squads. The early phases vary considerably. This is a single run, not a speedup claim. All six earlier graphics-device exit cases completed without another such exit under single-copy play.

Campaign recheck 20261228T074254Z-campaign on the newly prepared candidate d5ee1f8436b9, using a fresh stock copy installed by the launcher. Screens 18, 19, 26, 31 and 33 show Stop Vehicle Convoy, two separate moves of the Tiger and the engagement at the road. No fatal script errors. This verifies the opening engagement only.

20261228T081255Z-blitzkrieg_teams shows the British 4.2-inch mortar absent from cell five. The case granted the weapon steps but omitted the required Royal Canadian Artillery company and first node, which the commander test checks separately. Supply those prerequisites in the team fixture and verify production at the real price.

20261228T082550Z-blitzkrieg_teams passed after selecting Royal Canadian Artillery and its first node. The team cost 440 manpower and was produced after 61.5 seconds. The earlier failed test remains recorded. The final candidate booted cleanly 20 times (20261228T074833Z) and passed six smoke runs including the four armies on stock Angoville Farms.

Two pe_scorched_earth runs 20261228T093731Z and T094036Z asked for an incendiary grenade from the wrong page. The current ability checks for the submenu mark and costs 15 munitions. Test on its actual second page. The tank destroyer call-in and the German gun nest checks need separate investigation. A parallel Panzer Elite shop run reported another display-device removal, so a single-copy rerun is required.

The Spotter driver ignored the legacy hover lines during 20261228T101341Z. The corrected test in T102054Z showed both tooltips, no purchase away from base, one charge of 200 manpower near HQ and a second man after 10.75 s. All seven checks passed. The driver now records when the case asks it to close a completed Stonewall game. Verify both endings again with this evidence. The draft smoke check also reads the actual exit code.

Task 18 and task 19 have two complete, clean-exit logs each. The two gameplay findings are tied to the exact failed assertions, cards and notes. In the Airborne case T100339Z and T100625Z the next 76 mm gun and mortar orders preceded expiry of the shared 20 or 40 second weapon-drop timer. The US AI defence test T100332Z outlasted the runner budget but was still simulating. Allow time for all four phases and rerun separately.

The owner wants a first build for friends. As of 264 results, TASK-20 to TASK-22 record the British AI reserve and gun limits, US sniper sight and Stonewall ally timing. Both complete logs for each are retained with their original failed checks. T103018Z exposed the absent British tank in ai_weapon_production. The US airborne package in T110933Z requires its second page. In all four tank_commander cases the current tankmoving_penalties adds 20 m to a stationary stock tank. Measure the commander at 62 m between the observed 55 m and 70 m. Recheck these eight affected cases on the same payload.

Eight corrected cases passed on the same d5ee1f8436b9 payload. T113622Z grenade paid 15 munitions and T113627Z weapon drops all came. T113951Z the AI answered the Cromwell with a Pak 36. T114510Z six men held six weapons. The first 62 m tank target remained visible to the Cromwell alone. On the original lane the truck placed 66 m away was hidden until the commander boarded for all four races, with 35 to 38 successful checks per case (T114605Z, T114730Z, T114849Z, T115126Z). The logs and first outcomes remain under local/runs and local/map-art/final.

Sector Propaganda levels two to four were ordered too soon in T120121Z and T120412Z. Each of the four abilities has the same 240-second player timer. In 20261228T121202Z all four cost 90 munitions after waiting and all 52 checks passed. Another display-device removal in a simultaneous build menu case T120648Z is queued for a solo check.

Final local suite on 2026-12-28: 429 recorded, 418 passed, 11 completed with gameplay findings linked to TASK-15, TASK-16 and TASK-18 through TASK-26. No missing case. The 142 retained passes include comparison reasons. The last Tank Hunter case T173758Z passed all 26 after opening the correct page for Mark Target and returning for the grenades. The full US defence case completed at T144922Z and T145907Z. No repeat graphics failures when testing one copy. T151809Z confirmed the intentional process close at the end screen. release.py test still lists all 11 failures. The separate evidence review accepts only those precise findings for publication.
<!-- SECTION:NOTES:END -->
