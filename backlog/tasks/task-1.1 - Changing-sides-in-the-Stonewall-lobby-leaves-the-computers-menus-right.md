---
id: TASK-1.1
title: Changing sides in the Stonewall lobby leaves the computers' menus right
status: Done
assignee:
  - '@claude'
created_date: '2026-12-26T10:18:59Z'
updated_date: '2026-12-26T18:22:58Z'
labels:
  - stonewall
  - lobby
dependencies: []
parent_task_id: TASK-1
priority: high
type: bug
ordinal: 2000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The owner added three computer teammates in the lobby, set all of them to Expert and then changed sides (Swap): the choices in the teammates' menus were mixed up. In the owner's words, this part does not seem to have been tested properly, and that is right: the lobby had been tried with one computer and without the change of sides.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 With three computers set to Expert and the sides changed, every row shows its own player, army and difficulty, before and after a second change
- [x] #2 Each row's menus offer only what fits that row, and a choice made after the change goes to the row it was made in
- [x] #3 The match started from that lobby has the four defenders on the side shown, with the difficulty shown
- [x] #4 A lobby of two people and computers behaves the same for the host and the guest
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [x] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [x] #3 The matching page under Hedgefire/Source/docs and the line in CHANGELOG.md are part of the same commit
- [x] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
**Two machines** (20261226T165449Z, run-runtime-test.py --lan plain --stonewall lobby, pictures of host and guest at each state): two people, an Expert and a Normal; the sides changed: the same in the same rows; the Normal of the fourth row made Hard there: only that row changes; changed back: Expert and Hard. Host and guest show the same each time.

**One person and three computers** (front-end session of 2026-12-26, 18:57, by clicks, a picture at each step): Expert, Easy, Hard; the sides changed: the same rows; the Easy row's menu offers Open, Close, Move and the four levels, and Expert chosen there makes that row Expert; Hard made Normal; changed back: Expert, Expert, Normal. The match from that lobby: seat 2 level 3, seat 3 level 3, seat 4 level 1 (Expert, Expert, Normal).

**Definition of done:** red before the repair (front-end sessions of 13:17 and 13:21: the rows locked, a menu with one entry, every level Easy; the owner's own match log says the same), green after it (sessions of 13:52 and 18:57, and two machines 20261226T165449Z). docs/game-options.md, "The lobby's places".
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
A place takes its computer along with its level when the sides change, and a computer beside people has the ordinary row and menu. Made in Hedgefire's executable (version 6), only for Stonewall's lobby. Proved by clicks in the real lobby and between two copies of the game.
<!-- SECTION:FINAL_SUMMARY:END -->
