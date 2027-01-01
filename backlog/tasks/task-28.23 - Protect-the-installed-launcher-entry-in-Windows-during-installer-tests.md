---
id: TASK-28.23
title: Protect the installed launcher entry in Windows during installer tests
status: Done
assignee: []
created_date: '2027-01-01T21:21:25Z'
updated_date: '2027-01-01T21:29:05Z'
labels:
  - release
  - launcher
  - testing
dependencies: []
parent_task_id: TASK-28
priority: high
type: bug
ordinal: 120000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The local per-user uninstall entry for the launcher points to a missing 1.1.1 draft path. A test installation must not register itself over the player launcher in Windows Settings.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Preserve the exact per-user launcher registration across draft tests, including failure, absent and unrelated-edit cases. Verify this with a temporary installer and keep real updates intact.
- [x] #2 Determine whether the existing missing-path entry has an unambiguous original install and repair only with verified data or document a safe recovery.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Inspect the launcher-specific install metadata, shortcuts and update paths read-only. Add focused regression tests and protect the draft and candidate setup paths. Do not edit any unrelated entry, replace a concurrent change, or guess registry values. Verify the protected test against the actual candidate, the release tooling and the player's shortcuts.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Both shell links target the per-user 1.1.0 launcher, but the per-user uninstall key references a removed 1.1.1 test path. Reproduced the overwrite with an isolated Windows registry key and simulated timeout. Added typed snapshot, draft ownership checks, safe restoration and unrelated-edit refusal. All 28 registration, shortcut and publisher tests now pass. Next prove both real setups with private backups, compare the installed launcher and cached package to the verified 1.1.0 build before choosing any recovery.

Isolated real installers for 1.2.0 and 1.1.0 both wrote test registrations. Compared snapshots after setup and verified exact restoration of the existing entry and both links. The 1.1.0 cache matches the official package hash, and Update.exe, launcher EXE, DLL and payload manifest match the verified 1.1.0 test installation. The existing per-user install location is unambiguous. Record a private typed backup before correcting the stale draft entry from the same package and verify all metadata and links again.

The per-user launcher install, updater and cached full package have the same original installation date. Corrected the stale 1.1.1 draft entry using the verified 1.1.0 registration and the actual player path and date. The exact stale snapshot is retained in ignored storage. The player programs, settings, versions and links did not change.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Prevented Velopack rehearsal installs from taking over the player's uninstall entry. Real 1.1.0 and 1.2.0 setup trials restored the typed entry and both shortcuts. Recovered the stale registration only after matching the installed package and programs to 1.1.0. Verified all restored values and both shortcut targets. Kept a private backup.
<!-- SECTION:FINAL_SUMMARY:END -->
