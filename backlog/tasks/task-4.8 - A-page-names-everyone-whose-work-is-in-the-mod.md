---
id: TASK-4.8
title: A page names everyone whose work is in the mod
status: Done
assignee:
  - '@claude'
created_date: '2026-12-27T00:56:10Z'
updated_date: '2026-12-27T02:52:06Z'
labels:
  - release
  - launcher
  - documents
dependencies: []
documentation:
  - Hedgefire/Source/docs/release.md
parent_task_id: TASK-4
priority: medium
type: enhancement
ordinal: 32000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Hedgefire names nobody, while 60 % of it is the Blitzkrieg team's work and four maps are other people's. Blitzkrieg has a page with everyone who made a model, a skin, a sound or a map. Nothing is published for now; the names belong into the mod all the same.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 One file in the kit holds the names: the Blitzkrieg team as its own page lists them, the makers of the four maps, the fonts and tools whose licences ask for it
- [x] #2 The launcher shows it
- [x] #3 The release carries it
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
**Built, 2026-12-27.** `mod/Hedgefire/Credits.txt`: Relic, the Blitzkrieg team as `Blitzkrieg_license.rtf` lists it (without translators, map makers, installer and forum, whose work is not in Hedgefire), the makers of the four maps, the launcher's fonts and packages. The launcher holds the same file and shows it (Settings, Credits; pictures `launcher/artifacts/ui/credits.png`). The licence texts of its 24 packages are collected at each release (`scripts/licences.py`); 1.0.1 went out without them.

**In the release:** the test package holds `payload/Hedgefire/Credits.txt` and `licenses/third-party.txt` (end-to-end test `e2e-20261227T023638Z`).
<!-- SECTION:NOTES:END -->
