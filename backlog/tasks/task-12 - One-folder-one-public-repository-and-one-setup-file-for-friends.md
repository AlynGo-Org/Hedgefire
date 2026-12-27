---
id: TASK-12
title: One folder, one public repository and one setup file for friends
status: In Progress
assignee: []
created_date: '2026-12-27T08:55:51Z'
updated_date: '2026-12-27T15:29:44Z'
labels:
  - release
  - launcher
  - tooling
  - documents
dependencies: []
documentation:
  - Hedgefire/Source/docs/plans/2026-12-27-one-repository-and-setup-design.md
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
- [ ] #2 A friend with the raw game gets from the download to Play with one file, and the game is found by itself
- [ ] #3 An installed launcher takes an update by itself
- [ ] #4 The public page, the workflows and the release rule stand, and 1.1.0 is published after its tests
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [ ] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [ ] #3 The matching page under Hedgefire/Source/docs and the line in CHANGELOG.md are part of the same commit
- [ ] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
The owner approved the design on 2026-12-27, everything up to the release of 1.1.0. Plan: Hedgefire/Source/docs/plans/2026-12-27-one-repository-and-setup.md

The kit is now the sole project repository under Hedgefire/Source. The local 1.1.0 candidate is for testing only. No public repository operation has taken place.
<!-- SECTION:NOTES:END -->
