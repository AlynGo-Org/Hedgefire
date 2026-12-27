---
id: TASK-1.7
title: Icons that show whether a button opens a menu, buys an upgrade or makes a unit
status: Done
assignee:
  - '@claude'
created_date: '2026-12-26T10:19:02Z'
updated_date: '2026-12-26T18:23:02Z'
labels:
  - stonewall
  - headquarters
  - art
dependencies:
  - TASK-1.5
parent_task_id: TASK-1
priority: high
type: enhancement
ordinal: 8000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Only after the match did the owner see that some of the headquarters' icons lead into submenus: they look like units. The request: proper icons, made with the Codex image skill, for every side: the way into a submenu, an upgrade and a unit each have to say what they are and to look different from one another.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The three kinds are told apart at the size they have on the card, without reading a text
- [x] #2 Every way into a submenu and every upgrade of both headquarters has a picture of its own that says what is behind it
- [x] #3 The pictures belong to the family of the game's own icons, and were looked at in the running game
- [x] #4 No two buttons of a card look alike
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
One language for the card, made with the Codex image skill for both sides: a menu is a steel plate of the stock Back button's family with an arrow to the right, a page the same plate with its number, an upgrade a painted object with the stock blue badge and the number of its step, a role a round enamel badge, a unit its own portrait. Units of one page with the same portrait get a small mark. Masters in design/hedgefire/stonewall, exported by scripts/export-stonewall-icons.py.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
**Proof.** 36 masters made with the Codex image skill (design/hedgefire/stonewall/), 175 textures. Told apart by kind: a menu or a page is a grey steel plate with an arrow or a number and dots, an upgrade a painted object with the blue badge and its step, a role a round badge, a unit its portrait; portraits that were alike carry a mark ("76", "E8", "6 PDR"). Looked at in the running game on both sides' cards (pictures 03, 05 to 16 and 19 of 20261226T141016Z).

**Definition of done:** before: a page, an upgrade and a unit all showed a portrait (20261226T022258Z, picture 01-card). After: the pictures of 20261226T141016Z and T132537Z. Counted on the final files: 132 units on 16 pages, none with the picture of another on its page, and no two of the 175 pictures the same.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
175 pictures from 36 masters made with the Codex image skill, for both sides: a menu and a page are steel plates, an upgrade a painted object with a badge and its step, a role a round badge, a unit its portrait.
<!-- SECTION:FINAL_SUMMARY:END -->
