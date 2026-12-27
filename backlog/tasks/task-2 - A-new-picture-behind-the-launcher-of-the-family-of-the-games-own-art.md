---
id: TASK-2
title: A new picture behind the launcher, of the family of the game's own art
status: Done
assignee:
  - '@claude'
created_date: '2026-12-26T10:19:03Z'
updated_date: '2026-12-26T20:10:41Z'
labels:
  - launcher
  - art
dependencies: []
priority: medium
type: enhancement
ordinal: 11000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The owner asks for a new background of the launcher, made with the Codex image skill, to the standard of the pictures made before and of the same family as the game's own.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The picture was made with the Codex image skill and belongs to the family of the menu's and the loading screen's pictures
- [x] #2 The launcher's texts and buttons are easy to read on it, at 100 % and 150 % scaling
- [x] #3 No wrong hands, no false writing, no foreign insignia
- [x] #4 The owner has seen the launcher with it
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
Two pictures with the Codex image skill, with the menu's and the loading screen's pictures as references for the style; both drawn into the launcher's window by its UI tests; the better one becomes the master.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
**The picture** (2026-12-26): two were made with the Codex image skill, with the menu's and the loading screen's pictures as style references. Chosen: an American sergeant and his men beside a hedgerow on fire, a Sherman with hedge-cutter prongs breaking through it, the old campaign map fading out on the left: the mod's name in one scene, in the colours of the other pictures. The other (soldiers of four armies in a row) was very near the loading screen's first picture, and its tank stood behind the title.
**Looked at:** the launcher's window drawn by its own UI tests with both (launcher/artifacts/ui/ready.png and forty other states, all tests passed): title, card, buttons and status read easily; the window is drawn at 1100 x 620 from a picture of twice that size, so that 150 % and 200 % scaling stay sharp. Hands and faces checked at full size: five fingers each, no writing, no insignia but the white star.

**In its place** (2026-12-26, 16:21): the development launcher is built with the picture. Its folder could not be exchanged because RustDesk, opened by the launcher this morning, still stood in it; the launcher now starts RustDesk in Windows' own folder (a test first, red then green), and the script exchanges the files where the folder itself is held.

**Left:** the owner's own look at the launcher (criterion 4). The second picture is kept beside the chosen one in case they like it better.

**The owner, 2026-12-26:** they like the picture, and want three more beside it, one drawn at each start: a card of its own.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
The launcher has a new picture made with the Codex image skill: an American sergeant and a Sherman with hedge-cutter prongs at a burning hedgerow, of the family of the menu's and the loading screen's pictures.
<!-- SECTION:FINAL_SUMMARY:END -->
