---
id: TASK-27
title: Verify the optional RustDesk service stays removed on hosted Windows
status: In Progress
assignee: []
created_date: '2026-12-28T23:25:25Z'
updated_date: '2026-12-28T23:27:21Z'
labels:
  - release
  - tooling
dependencies: []
documentation:
  - Hedgefire/Source/docs/release.md
priority: high
type: bug
ordinal: 54000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
On hosted Windows, starting the client uninstaller immediately after registration sometimes left both the file and service. On run 52404332775 attempt 2, the service disappeared then returned within 15 seconds. The client is optional and its own uninstaller runs only as a check on a disposable machine.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Wait for a running service before starting the official uninstaller and require sustained absence of both components.
- [ ] #2 Exercise the exact original tag artifact without moving the tag, rebuilding the installer or skipping any proof.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [ ] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [ ] #3 The matching page under _Modding/docs and the line in docs/changes.md are part of the same commit
- [ ] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Compare throws for an absent service, one that never starts and a service that comes back. Keep the failed results. Recheck the archived Windows package on a second disposable host.

Two new tests failed first (missing startup check and false success on brief service absence). All 62 release tests then passed. Wait for 16 consecutive running observations a second apart, then eight consecutive observations three seconds apart after uninstall. Recheck archived tag 4ff9eb9d, release-files 18094294320 and release-notes 18096521652. A separate disposable host must install, verify the original payload, capture the launcher, run the optional check and remove Hedgefire before a draft can be made.
<!-- SECTION:NOTES:END -->
