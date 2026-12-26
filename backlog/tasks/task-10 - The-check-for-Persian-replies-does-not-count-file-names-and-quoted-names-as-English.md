---
id: TASK-10
title: >-
  The check for Persian replies does not count file names and quoted names as
  English
status: Blocked
assignee: []
created_date: '2026-12-26T10:19:54Z'
updated_date: '2026-12-26T10:21:01Z'
labels:
  - tooling
dependencies: []
priority: low
type: chore
ordinal: 23000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The hook that stops an answer written in English (`~/.claude/hooks/persian-reply-check.py`) counts Latin letters, and a Persian report with many names of units, files or buttons is stopped too. The mending is ready.

**Why it is blocked.** The hook lies outside this project, in the owner's own settings, and needs their word.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The owner has agreed to the change of the hook
- [ ] #2 A Persian report full of names passes, and an English answer is still stopped
<!-- AC:END -->
