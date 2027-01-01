---
id: TASK-28.17
title: Include the approved launcher support panel in the published build
status: In Progress
assignee: []
created_date: '2027-01-01T13:42:18Z'
updated_date: '2027-01-01T13:45:38Z'
labels:
  - launcher
  - release
dependencies: []
parent_task_id: TASK-28
priority: high
type: chore
ordinal: 114000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Check that the previously approved optional support panel is included in the hosted distribution without writing the receiving address to Git or logs. Verify against the private local input.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Hosted build has the approved input and an independent inspection verifies the public launcher resource.
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 The card records the result, evidence and any remaining limitations.
<!-- DOD:END -->

## Implementation Plan

<!-- SECTION:PLAN:BEGIN -->
Check local and hosted build definitions and available secret names, implement protected build plumbing if missing, test locally with synthetic input and compare the final embedded value privately.
<!-- SECTION:PLAN:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
The hosted release step had no support input. The public receiving address is already approved for display. Configure only the designated project on GitHub through a build secret supplied via stdin, no address in Git or logs. Prove matching embedded content before allowing the draft to go public. No financial operation.

Both new tests failed before implementation (local/120-support-red.log). The approved repository now has the named packaging secret, confirmed through the CLI. No address value in tracked files. The hosted pack step validates the input, removes it on exit and checks the assembly. The installed draft will also be compared with the local input. All 72 release and shortcut tests passed in six files. Final draft inspection pending.
<!-- SECTION:NOTES:END -->
