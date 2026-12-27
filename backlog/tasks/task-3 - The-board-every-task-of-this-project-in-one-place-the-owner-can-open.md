---
id: TASK-3
title: 'The board: every task of this project in one place the owner can open'
status: Done
assignee:
  - '@claude'
created_date: '2026-12-26T10:19:03Z'
updated_date: '2026-12-26T18:23:04Z'
labels:
  - tooling
  - documents
dependencies: []
priority: high
type: chore
ordinal: 12000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The owner asks to have the global rule about Backlog.md read and followed from now on: every open task on a board they can open, to see what is being done and what waits. It has to be written down in this project, so that other sessions keep to it.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The board holds every open task of the project, today's requests and the older open points
- [x] #2 Its address opens in the browser, and one file in the kit opens it again after a restart of the PC
- [x] #3 AGENTS.md and a page under Hedgefire/Source/docs say how the board is used here
- [x] #4 The owner has the address
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Checked on 2026-12-26: the board lists TASK-1 to TASK-10 with their children, the open points of the roadmap among them; http://127.0.0.1:6421/ answers; Hedgefire/Source/Open-Board.cmd starts the server and opens it; AGENTS.md and docs/board.md hold the rules; the owner was given the address in the report of that day.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
The board runs at http://127.0.0.1:6421/, Hedgefire/Source/Open-Board.cmd opens it, and AGENTS.md and docs/board.md bind every session to it.
<!-- SECTION:FINAL_SUMMARY:END -->
