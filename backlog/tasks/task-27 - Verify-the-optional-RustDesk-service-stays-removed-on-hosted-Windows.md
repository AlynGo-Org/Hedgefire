---
id: TASK-27
title: Verify the optional RustDesk service stays removed on hosted Windows
status: Done
assignee: []
created_date: '2026-12-28T23:25:25Z'
updated_date: '2026-12-29T00:00:46Z'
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
- [x] #1 Wait for a running service before starting the official uninstaller and require sustained absence of both components.
- [x] #2 Exercise the exact original tag artifact without moving the tag, rebuilding the installer or skipping any proof.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 Its own case was seen failing before the change and passing after it, in the game where the game can show it (docs/runtime-testing.md)
- [x] #2 Looked at in the running game, or in the picture it makes, and not only in the code
- [x] #3 The matching page under _Modding/docs and the line in docs/changes.md are part of the same commit
- [x] #4 Computer players use it too, where it is something a player can use (docs/ai-usage.md)
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Compare throws for an absent service, one that never starts and a service that comes back. Keep the failed results. Recheck the archived Windows package on a second disposable host.

Two new tests failed first (missing startup check and false success on brief service absence). All 62 release tests then passed. Wait for 16 consecutive running observations a second apart, then eight consecutive observations three seconds apart after uninstall. Recheck archived tag 4ff9eb9d, release-files 18094294320 and release-notes 18096521652. A separate disposable host must install, verify the original payload, capture the launcher, run the optional check and remove Hedgefire before a draft can be made.

Hosted runs 52408422758 and 52408442156 confirmed the service running for 15 seconds and the file and service then absent for 21 seconds. The latter installed the original tag artifact, showed 1.1.0 in the captured launcher, verified the payload and removed Hedgefire. The draft job compared all four hashes. No client or service was installed on the development machine. The release page notes the earlier immediate removal problem. No computer player behavior applies.
<!-- SECTION:NOTES:END -->
