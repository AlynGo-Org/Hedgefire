---
id: TASK-4.3
title: What the package and the files of a release become, after Blitzkrieg's manner
status: Done
assignee:
  - '@claude'
created_date: '2026-12-26T10:19:51Z'
updated_date: '2026-12-27T00:56:08Z'
labels:
  - release
  - launcher
dependencies: []
documentation:
  - Hedgefire/Source/docs/game-options.md
  - Hedgefire/Source/docs/hedgefire-design.md
parent_task_id: TASK-4
priority: medium
type: spike
ordinal: 17000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
On 2026-12-07 the owner decided that Hedgefire behaves and is laid out exactly like Blitzkrieg, and that the changes of release and packaging which follow are talked over with the owner after the work then in hand.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The differences that are left between the two are listed, with what each change would mean for a player who has 1.0.1
- [x] #2 The owner's decisions are written down
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
The owner, 2026-12-27: this comes next. The facts first, then their decisions; the release itself stays on hold.

**The differences, 2026-12-27:** docs/release.md, "Against Blitzkrieg, before the next release", each with what it means for a player who has 1.0.1. Four need the owner: Blitzkrieg's own work in a public package (60 % of the mod), the four maps, the game's two binaries, archives or loose files. The rest needs no decision: the module names the release's version, the texts in a game of another language, a page with the makers' names.

**The owner's decisions, 2026-12-27:** no release is meant now, only the first preparations and the tidying. Archives, as Blitzkrieg has them. The game's binaries stay whole files in the package, and removing the launcher puts the player's own back. Blitzkrieg's work and the maps: nothing to do while nothing is published. The work is TASK-4.4 to TASK-4.8.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
The differences between our release and Blitzkrieg's are measured and listed, and what is to change is decided; five cards carry it out. Nothing is published.
<!-- SECTION:FINAL_SUMMARY:END -->
