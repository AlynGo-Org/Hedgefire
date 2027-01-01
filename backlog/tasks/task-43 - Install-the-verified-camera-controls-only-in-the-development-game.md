---
id: TASK-43
title: Install the verified camera controls only in the development game
status: Done
assignee: []
created_date: '2027-01-01T10:48:04Z'
updated_date: '2027-01-01T10:49:59Z'
labels:
  - controls
  - development
  - verification
dependencies: []
priority: medium
type: chore
ordinal: 112000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The live managed game is the development deployment. The group release is a separate 1.1.1 under local/play. Apply only the two verified control changes and preserve release play.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The two development files match the clean camera test. Both previous files have exact backups.
- [x] #2 The stock original and the separate friends release remain unchanged, and the managed game verifies cleanly.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Check for a running game. Confirm the current development manifest, tested sandbox hashes, original, and 1.1.1 release files. Deploy by manage.py, inspect the backup and check again. No install or publication.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Clean camera run 20270101T104357Z and commit ded03624. Preflight found zero drift and exactly two differences among 9,153 paths. The original verified against stock. Compared both player programs with the separate v1.1.1 tag and took hashes of the release record and stock original.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
manage.py deploy and check passed. The two live programs match the sandbox and the source. Both backups in before-deploy-20270101T104915639681Z match the previous deployment. The original, local/play release marker and both 1.1.1 player programs are unchanged.
<!-- SECTION:FINAL_SUMMARY:END -->
