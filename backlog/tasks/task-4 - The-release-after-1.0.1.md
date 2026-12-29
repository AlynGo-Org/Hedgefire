---
id: TASK-4
title: The release after 1.0.1
status: Done
assignee: []
created_date: '2026-12-26T10:19:50Z'
updated_date: '2026-12-29T00:10:37Z'
labels:
  - release
dependencies: []
documentation:
  - Hedgefire/Source/docs/release.md
  - Hedgefire/Source/CHANGELOG.md
priority: high
type: chore
ordinal: 14000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Everything built since 2026-11-21 is unreleased. Friends can only play the new version, Stonewall included, once a release is out: every player of a match needs the same files.

**Why it is blocked.** The owner's hold of 2026-11-22: nothing is published until they say so. Publishing and every push need the owner's word in the conversation.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The owner has lifted the hold and named what goes in
- [x] #2 Every child of this card is done
- [x] #3 The release's notes are short lines, and the public address gives a package that installs and starts
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
The owner lifted the hold on 2026-12-27: 1.1.0 goes out after the release tests, without another question (TASK-12).

The owner approved 1.1.0 in the Release session. Public changes wait for proof of the repaired Gazala package, the full release set and the setup.

All eight children are done. Version 1.1.0 was published on 2026-12-28 at 23:58 UTC, tag 4ff9eb9d. The page has eight highlights and the known issues. The public setup matched the tested installer and the full package embedded in it matched the separate package. Raw-game run 20261228T235713Z-smoke passed. See TASK-12 and docs/release.md.
<!-- SECTION:NOTES:END -->
