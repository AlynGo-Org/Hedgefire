---
id: TASK-28.5
title: Replace the old game on the D drive and initialise Tales of Valor 2.602
status: In Progress
assignee: []
created_date: '2026-12-30T01:54:18Z'
updated_date: '2027-01-01T14:46:44Z'
labels:
  - network
  - release
dependencies:
  - TASK-28.4
parent_task_id: TASK-28
priority: high
type: chore
ordinal: 75000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Reconfirm installation paths and permissions. Protect player saves, ensure the installer is usable, remove only the confirmed prior game, install from the supplied source and apply the five patches in order.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The fresh D drive installation starts with its required components and an original executable verified against the patch input.
- [ ] #2 Preserve personal saves and profiles. Remove temporary staging only after the clean installation is confirmed.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
With administrative SSH restored, inspect only game-related paths, uninstall metadata, signed installer options, personal save locations and running processes. Identify a reversible replacement and an official initialisation path. Leave the prior game intact pending verification of all source files and prerequisites.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Waiting for verified setup media and access to the second PC. The previous installation remains intact.

The owner has restored SSH. Prepare a safe installation plan while the verified transfer runs. Inspect relevant installed programs, save locations, installer requirements and the game state before any removal. Keep the old copy recoverable until replacement succeeds.

Remote inventory. No uninstall entry or installed Hedgefire launcher was found. The existing game is a standalone directory with 14,321 files, 155 custom map/data files, no internal saves and no reparse points. Its preserved original executable matches the expected 2.602.0.199 input. Player documents contain 16 save files and existing playback. Before switching versions create an independent, verified local-only backup of the game profile and the extra maps, outside any transfer cleanup path. Preserve the existing standalone tree until the new installation works. Never log licence values.

Before any replacement, verified an independent backup under the player's local application data on the second PC. All 524 profile files, including 16 saves, and all 155 optional map/data files matched SHA-256 after copying. Nothing from this backup left that PC. Recheck for changes before switching installations.
<!-- SECTION:NOTES:END -->
