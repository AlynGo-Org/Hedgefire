---
id: TASK-28.16
title: >-
  A network match with computer players falls out of step when a computer gets a
  shop weapon
status: In Progress
assignee: []
created_date: '2026-12-31T16:25:31Z'
updated_date: '2027-01-02T10:02:30Z'
labels:
  - network
  - computer-players
dependencies: []
parent_task_id: TASK-28
priority: critical
type: bug
ordinal: 109000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Owner's report, 2026-12-31: the first real evening over RustDesk on the released 1.1.0, three people (Wehrmacht) against three US computers on 6p_close_river_combat, ended after eight minutes with 'Sync-error detected'. The two friends' games agreed; the host's alone differed.

Cause read in the code: scripts/templates/weapon-production.scar hands a computer's weapon to one of its squads when AI_IsEnabled(player) says yes, and lays it on the ground otherwise. AI_IsEnabled asks for the computer itself, which lives on the host's machine alone (docs/stonewall.md). So the host hands the weapon over while every other machine lays it on the ground. AI_IsAIPlayer reads the player's own field (+0x858), which every machine has.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Two copies in a LAN match with a computer player: the computer's shop makes a weapon, both copies do the same with it and neither log holds a sync error; the same run fails on the script of 1.1.0
- [x] #2 Every other rule of the mod's scripts that runs in a network game is read for a question only one machine can answer, and each finding is mended or explained
- [x] #3 The recording of the owner's match is played back and the first frame that differs is explained
- [ ] #4 The owner's group plays a match with computers over the network to its end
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
1. LAN scene with a computer that is given a shop weapon, seen failing. 2. AI_IsAIPlayer in the delivery rule. 3. The same scene passing. 4. Playback of the kept recording (local/desync-20261231). 5. Page and changelog.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
2026-12-31, evidence from the host's files of that match (local/desync-20261231/host):
- The engine reports every station whose checksum differs from the one most have; it named the host alone, so the two friends agreed.
- The checksum in the error (906B58A6) is that of frame 3945; frame 3944 still matched.
- The recording has the orders of computer 1003 coming from the host's machine, those of 1004 and 1005 from the friends': a match shares its computers out. Computer 1003 ordered squad blueprint 0, hedgefire_weapon_bar, at frame 3781, the first shop weapon of the match. 20 s are 160 frames: ready at 3941, delivered about 3943, apart at 3945. The engine's 'Cannot find any entity in the squad ... rifleman_squad' was written at 18:08:58.578, about frame 3943.
Read for the same fault: every AI_ and local-player question in the mod's scar and ai scripts. ai-orders and sniper-spotter ask AI_IsAIPlayer; Stonewall's AI_IsEnabled only steers the machine's own computer, whose purchases it switches off; the .ai scripts only read the world. No other place.
Mended on branch fix/computer-weapon-delivery. Headless: tests/headless/weapon_delivery.lua fails on the old rule (a computer's weapon lies on the ground where the computer is another machine's) and passes on the new one; test_lan_match 31 OK. Left: the two-copy match in the game, red and green, the playback, the group's match. They wait until the owner's own game is closed.

In the game, 2026-12-31, both on the files of the published 1.1.0 in a raw game folder:
- Red: 20261231T191145Z-lan-plain-weapon-delivery. The people's two weapons were the same on both sides; as the computer was given its weapon both logs said 'Sync Error Detected - Frame=412'.
- Green: 20261231T194326Z, the same folder with the mended script over it. 11 checks on each side, '1 handed, 0 laid, 1 held' on both, 12 equal lines, 7.9 of 8 frames a second, no sync error.
- The owner's match played back with the script of 1.1.0 (20261231T195136Z-probe_recording): in step to its end, which was not expected; in a playback AI_IsEnabled says yes, so it goes the host's way. It shows the one shop weapon a computer got in the whole match, player 4 at 492.625 s, frame 3941, handed over. With the mended script the playback differs from frame 1 on, as with any other script, and says nothing (20261231T200642Z). Both ran into the time limit, as the recording stops just before the probe's end.
Two runs before the red one said nothing: the scene took the computer for a person (T184955Z), and the host lost a click on a busy PC (T190429Z). Both mended in the harness.
The owner approved on 2026-12-31 a release at once with this fix alone, from 1.1.0, if the tests pass: branch hotfix/1.1.1. The batch planned as 1.1.1 (TASK-28) takes the next number.

Released as 1.1.1 on 2026-12-31 23:26 UTC (hotfix/1.1.1 from v1.1.0, docs/release.md "Results for 1.1.1"). On the packed 1.1.1: 20261231T203432Z-lan-plain-weapon-delivery, 11 checks on each side, no sync error; the 21 release cases the change can reach passed; the installer test passed 25 checks. The 1.1.0 launcher is offered the update of 0.5 MB. Merged back into main and installed in the development copy; the match with a computer now belongs to the release set. local/play holds 1.1.1.

The publisher's push check stopped the first try: a friend's name from the launcher's settings lay inside a plain word of the code. With the owner's approval such a name now counts as a word of its own (scripts/check-identity.py).

Open: criterion 4, the group's own match with computers on 1.1.1.

Development copy after the merge: 20261231T235001Z-lan-plain-weapon-delivery, 11 checks on each side, '1 handed, 0 laid, 1 held' on both, no sync error in either log (judged from the kept logs, for the harness failed at closing, TASK-41). The run before it, 20261231T234243Z, never began: on the busy PC the games needed almost five minutes to their menus.

2027-01-01. The owner confirmed the group has not yet played the full network match with computers on 1.1.1. Criterion 4 stays open. Do not equate local two-copy evidence with this playtest.

Additional 1.2.0 evidence in P000014. Two physical machines, one Normal computer, direct LAN, 11/11 on each and 12 identical result lines through the computer handoff. No synchronization errors, both exited 0. Keep criterion 4 open for a complete match with the owner's group.
<!-- SECTION:NOTES:END -->
