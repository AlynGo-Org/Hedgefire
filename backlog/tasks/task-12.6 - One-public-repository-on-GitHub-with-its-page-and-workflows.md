---
id: TASK-12.6
title: One public repository on GitHub with its page and workflows
status: In Progress
assignee: []
created_date: '2026-12-27T10:27:35Z'
updated_date: '2026-12-28T22:49:47Z'
labels:
  - release
  - documents
dependencies: []
documentation:
  - Hedgefire/Source/docs/plans/2026-12-27-one-repository-and-setup.md
parent_task_id: TASK-12
priority: high
type: feature
ordinal: 39000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Tasks 18 and 19.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 AlynGo-Org/Hedgefire is public and holds source, page and releases; the old address leads to it
- [ ] #2 Every push is built and tested, a tag makes a draft that was installed on a fresh Windows
- [x] #3 Nothing private is in the public history, and a hook keeps it so
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [ ] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [ ] #3 The matching page under Hedgefire/Source/docs and the line in CHANGELOG.md are part of the same commit
- [ ] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Prepare the public page, privacy gate and Windows workflows locally. Hold all changes to public repositories while a serious runtime failure is unresolved.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Full outgoing object scan passed, including historic blobs, commit and tag records. Installed the pre-push check. The IP check excludes only raw TGA pixel bytes and keeps the metadata. Both workflow files passed actionlint. Local simulation of the sparse CI checkout passed all 14 script suites after fixing the missing temporary directory. No repository was renamed, pushed or deleted.

Repositories renamed after checking both backups and remote identities. Main and the original source tags transferred with exact leases, rules 30724438 and 30724444 protect the new main and version tags. The legacy 1.0.0 launcher found 1.0.1 via the old address. Windows CI 52350954578 compared short and long temporary folder names. Resolve the fixture roots. The six affected local test suites passed, then repeat on GitHub.

CI 52351325143 and 52351723021 passed on main. The maps-1 tag points at the earlier commit with the short-name fixture failure. The archive itself matches its SHA-256. Manual build 52351753603 reproduced the digest, installed Hedgefire and showed version 1.1.0 and all eight highlights. RustDesk ran its own uninstaller and terminated the calling process with status 1. Check both the program file and the Windows service on the disposable runner before accepting removal. Local tests reject either remaining component.

Hosted rehearsal 52354232971 rebuilt the tested payload but could not confirm the optional client had removed both its program and service in 90 seconds. Added a standalone check on a fresh Windows host to identify the remaining component without staging the game again.
<!-- SECTION:NOTES:END -->
