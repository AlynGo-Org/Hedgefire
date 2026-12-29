---
id: TASK-12
title: One folder, one public repository and one setup file for friends
status: Done
assignee: []
created_date: '2026-12-27T08:55:51Z'
updated_date: '2026-12-29T00:10:36Z'
labels:
  - release
  - launcher
  - tooling
  - documents
dependencies: []
documentation:
  - Hedgefire/Source/docs/release.md
priority: high
type: feature
ordinal: 33000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The owner, 2026-12-27: friends download one setup file; it finds the installed game by itself and installs Hedgefire into it; from then on the launcher looks for an update at every start and installs it. Before that the project is put in order: in the game folder only one Hedgefire folder with all of ours in it, stale data gone, one repository with a standard structure, names mended. Then versions, the release rule and CI/CD, on GitHub in the owner's organization, public.

**Their decisions of the same day.** One public repository, nothing encrypted. All of Blitzkrieg's maps go into the package. Friends have the raw game and no other mod, so whatever is needed has to be in the setup. The hold on releases is lifted: after the release tests pass, publish without asking again. Stale data goes, at the agent's discretion too. Work on features and bugs of the mod belongs to other sessions.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The game folder holds one folder of ours, and one Git repository in it
- [x] #2 A friend with the raw game gets from the download to Play with one file, and the game is found by itself
- [x] #3 An installed launcher takes an update by itself
- [x] #4 The public page, the workflows and the release rule stand, and 1.1.0 is published after its tests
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
The owner approved the design on 2026-12-27, everything up to the release of 1.1.0. Plan: Hedgefire/Source/docs/plans/2026-12-27-one-repository-and-setup.md

The kit is now the sole project repository under Hedgefire/Source. The local 1.1.0 candidate is for testing only. No public repository operation has taken place.

Completed the plan approved on 2026-12-27. The two superseded planning files remain in tag v1.1.0. See docs/release.md for the final evidence. The automatic discovery and upgrade flow tests, 25 end-to-end checks, fresh Windows installation and real raw-game run passed. Both old launchers saw the update. Version 1.1.0 is public, with all 11 reviewed gameplay failures and an optional installer caveat listed. Runtime coverage includes all maps, four armies and six two-copy network cases. No AI change in this batch.
<!-- SECTION:NOTES:END -->
