---
id: TASK-28.5
title: Replace the old game on the D drive and initialise Tales of Valor 2.602
status: In Progress
assignee: []
created_date: '2026-12-30T01:54:18Z'
updated_date: '2027-01-02T10:02:33Z'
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
- [x] #1 The fresh D drive installation starts with its required components and an original executable verified against the patch input.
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

Verified the original setup executables have valid Authenticode signatures. The five patch wrappers are unsigned. The provided internal archives all passed integrity checks. Require the exact hashed media on the remote PC before setup. Use the original installation process, without transferring any licence file.

Remote backup comparison repeated after transfer. Zero differences for all 524 profile, 77 map and 78 data files. No running game or installer, no uninstaller registered. Remove the standalone old game from its active location by a reversible rename on D. Keep the rollback until a functioning replacement has been proved. Launch the verified original Setup.exe in the signed-in desktop via a temporary on-demand Windows task removed after use. Inspect only installer-specific state. Use the vendor wizard, request any necessary local licence steps and apply the verified patches to the D installation.

Verified Setup.exe on the remote PC and started it interactively after moving the prior standalone installation to a rollback directory on the same D drive. The original, signed GameInst application is at the blank Product Key screen. Asked the owner to supply their licensed input there only. Do not copy any key or capture a filled field. Keep rollback and profile backup intact.

The licence step has been completed on the second PC. Setup exited 0, the new D installation has 533 files including the English uninstaller and RelicCOH 2.500.0.127 (20dc974181f598016114f851fce4c9c3d27f7d478b672a0eaf3286cbeef3f477). Run each of the five verified official patches in sequence, check the exact prior file version and log the next. Inspect only patcher controls. Leave any licence acceptance to the user.

All five English patch applications completed normally. Verified 2.501.0.134, 2.502.0.137, 2.600.0.163, 2.601.0.169 and 2.602.0.199. WW2Mod.dll matches, but the new stock executable has SHA-256 a78ae62fe0a827731bf8e36a32d8f891065f3ea3ec13a166d08530e334491770, outside the two known inputs. Hold sync and investigate before modifying anything.

Initialise the second PC with a single windowed, silent launch of the actual installed Hedgefire game. Use a single on-demand task with the interactive account. Inspect fresh game status only, no licence data, no desktop input, and close only the process started for this test. Check profile and save preservation.

After the two windowed starts, all 16 save files in the original profile still matched their on-device independent backup by SHA-256. The stock game requests the original game disc. No licence input or modified executable was used to dismiss this request. Asked the owner for a supported original source. Both trees are retained.

The owner's 2.602.0.199 launch reached the menu at 07:34. The installed files, both inputs and the game library remain intact. A disposable same-PC copy with the real launcher installed completed P000014, the modded two-PC network scene. Confirm final placement before changing the active game. Preserve the signed base separately, already backed up.
<!-- SECTION:NOTES:END -->
