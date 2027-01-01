---
id: TASK-42
title: >-
  Restore the player launcher shortcut after release checks and keep test
  installs from replacing it
status: Done
assignee: []
created_date: '2027-01-01T10:45:44Z'
updated_date: '2027-01-01T10:53:25Z'
labels:
  - launcher
  - release
  - regression
dependencies: []
priority: high
type: bug
ordinal: 111000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The normal Hedgefire desktop shortcut targets a deleted draft-install directory from the hotfix. The separate development shortcut resolves. Restore the user's existing player launcher link without changing versions, installing anything or touching the game. Identify and prevent the test side effect.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The player shortcut resolves to the local player installation, and the development link and live game remain unchanged by the repair.
- [x] #2 The relevant isolated release tests cannot leave the player's shortcut pointing into the test folder. Prove with a regression check.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Read only project launcher links, project installer records and release-test logic. Save the original link before a reversible repair, verify the correct installed executable, its identity and recorded metadata. Do not start it or perform a player update. Cover the cause with a local regression test and document it.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Both standard player links (Desktop root and Start Menu Programs root) point into the deleted draft-install. Two development links resolve and must stay byte-identical. Verify the installed player 1.1.0 launcher against its own cached package, then back up and retarget only the two broken release-test links using their exact paths. Check the launcher metadata without launching or updating anything. Review the draft install / cleanup code and guard this exact effect under success, failure and interruption.

Both broken link files backed up under local/backups/shortcut-42-20270101. Player launcher 1.1.0 matched its installed package byte for byte. Restored just the broken Desktop and Programs targets, working directories and icons and verified both via WScript.Shell. The two dev links and both development game program hashes remained unchanged. No installer ran. Add a draft-setup guard with temporary-folder tests covering cleanup and unrelated user edits.

2027-01-01. Before integration the interrupted fake setup left two draft targets instead of the player links (local/check36/draft-interrupt-red.log). The local draft test now saves both shell links outside draft-install and restores them in a finally block, preserving unrelated replacements and blocking on unresolved backups. python tests/scripts/run.py draft_shortcuts release_publish passed twice (8 + 12), including real Windows links in a temporary directory, interruption and timeout. Re-read both actual player link targets with the project configuration and confirmed the local installed launcher. Hard termination still requires inspection of the saved backup. No setup launched.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Restored the two broken player shortcuts from the draft path to the verified installed launcher. Protected subsequent local draft checks and added regression tests and recovery notes. All 20 focused tests passed. No installer was built or run.
<!-- SECTION:FINAL_SUMMARY:END -->
