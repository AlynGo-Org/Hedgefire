---
id: TASK-11
title: The launcher shows one of four pictures, drawn anew at each start
status: Done
assignee:
  - '@claude'
created_date: '2026-12-26T20:10:42Z'
updated_date: '2026-12-26T20:18:16Z'
labels:
  - launcher
  - art
dependencies: []
documentation:
  - Hedgefire/Source/docs/hedgefire-design.md
priority: medium
type: enhancement
ordinal: 26000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The owner, 2026-12-26, on the new picture: "make the launcher's picture random; four pictures in all, one shown at random at every start. I like the present one too." It makes the launcher look alive, and the mod's four armies can each have a picture.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The launcher has four pictures: the present one and three new ones made with the Codex image skill, of the same family
- [x] #2 At every start one of them shows, drawn at random and never the one of the start before
- [x] #3 The title, the card, the status and the buttons are easy to read on each of the four, at 100 % and 150 % scaling
- [x] #4 No wrong hands, no false writing, no foreign insignia on any of them
- [x] #5 The package and the start time do not grow noticeably, and a picture that cannot be read never keeps the launcher from starting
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
**The pictures**, one for each army: american (the one of today), british (a sergeant, a Churchill on a canal bridge, a broken glider at dawn), wehrmacht (a sergeant in a shelter cape, a Tiger in a burning street in the rain), panzer-elite (a panzergrenadier with a Panzerfaust, a Panther and a half-track in an orchard at sunset). Hands, weapons and vehicles looked at enlarged: no writing, no insignia but the Sherman's star. One retouch: a leaf over an apple blossom that did not belong beside ripe apples.

**The drawing:** WindowArtwork.Draw at each start, never the picture of the start before, remembered in the launcher's settings; settings that cannot be written or a picture that cannot be read leave the launcher standing (tests). With the memory taken out two tests fail.

**Looked at:** the window drawn with each of the four at 100 % and at 150 % (launcher/artifacts/ui/artwork-*.png). Launcher tests: 163 and 43 passed. One picture is read at a start, as before; the launcher's folder grew by 1.3 of 208 MB. The development launcher was built and put in its place at 22:17.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
The launcher shows another of four pictures at every start, one for each army of the mod, all of one family and made with the Codex image skill; the picture of the start before never comes twice in a row.
<!-- SECTION:FINAL_SUMMARY:END -->
