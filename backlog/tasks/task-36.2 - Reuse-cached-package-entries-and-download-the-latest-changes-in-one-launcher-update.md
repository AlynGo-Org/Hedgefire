---
id: TASK-36.2
title: >-
  Reuse cached package entries and download the latest changes in one launcher
  update
status: Done
assignee: []
created_date: '2026-12-30T20:33:15Z'
updated_date: '2026-12-30T20:47:28Z'
labels:
  - launcher
  - network
dependencies: []
parent_task_id: TASK-36
priority: high
type: chore
ordinal: 105000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
TASK-33 needs a direct update after one or more skipped versions. Keep Velopack responsible for validation, installation and restart. Avoid silently substituting an incomplete chain of patches.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 From the first test version reach the third using only the latest feed, unchanged cached entries and verified HTTP byte ranges. Confirm the final package hash. Test corrupt data, cancellation and full-download behavior.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Build the direct path for the production feed. Keep ordinary test feeds compatible. Measure requests and bytes on a local endpoint. Test the launcher core and headless UI and document old-client limits.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Actual Velopack UpdateManager with a test locator and a loopback HTTP endpoint, using archived 0.0.1-e2e as the base and only 0.0.3-e2e in the feed. A single update action made 11 requests (feed, index, 9 exact ranges), 3,315,704 bytes compared to 55,469,235 bytes for the full file. No intermediate or full download. Rebuilt SHA-256 matches. A server ignoring ranges brought up the size prompt. Declining made zero full downloads, accepting made one and matched the full digest again. Headless Avalonia rendering confirmed the prompt names the rounded size and cancelling works. This tests downloads, not a release install.

Repeated the HTTP trial with timeout handling. Exactly 3,315,704 bytes with normal ranges, 74,668 bytes when refusing full fallback and 55,543,903 including the full package after acceptance. 48 focused core tests and the Avalonia dialog test passed. The full fallback is opt-in by default. No user volume or clipboard changes.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Direct cached downloads work over the current release format. Interruption and mismatches leave the cached base intact. The UI offers an explicit fallback.
<!-- SECTION:FINAL_SUMMARY:END -->
