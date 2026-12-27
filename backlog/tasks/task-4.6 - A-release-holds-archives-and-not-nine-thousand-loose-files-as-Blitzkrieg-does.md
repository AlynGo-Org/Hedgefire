---
id: TASK-4.6
title: A release holds archives and not nine thousand loose files, as Blitzkrieg does
status: Ready
assignee:
  - '@claude'
created_date: '2026-12-27T00:56:09Z'
labels:
  - release
  - tooling
dependencies: []
documentation:
  - _Modding/docs/release.md
parent_task_id: TASK-4
priority: medium
type: feature
ordinal: 30000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The owner's decision, 2026-12-27, after that of 2026-12-07 (laid out exactly like Blitzkrieg). Today the package holds 9,050 loose files, 915 MB. Blitzkrieg has archives by kind, attributes, data, art, sound, and one for each map, with loose folders over them for fixes.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The release's builder packs the mod into archives of those kinds with the game's own tool or its format, one for each map, and the module files name them
- [ ] #2 What the launcher rewrites at every start (loading pictures, menus) and the texts and films stay loose over them
- [ ] #3 The game starts from the packed form as from the loose one: the start-up check, a skirmish, Stonewall and a network match, and no file is missing
- [ ] #4 The launcher takes a player from the loose 1.0.1 to the archives, and the old files go
- [ ] #5 The development copy stays loose; docs/release.md says how the two are kept alike
<!-- AC:END -->
