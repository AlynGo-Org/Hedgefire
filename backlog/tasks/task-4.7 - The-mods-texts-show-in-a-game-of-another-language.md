---
id: TASK-4.7
title: The mod's texts show in a game of another language
status: Ready
assignee:
  - '@claude'
created_date: '2026-12-27T00:56:10Z'
labels:
  - release
dependencies: []
documentation:
  - _Modding/docs/release.md
parent_task_id: TASK-4
priority: low
type: enhancement
ordinal: 31000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
The module names the mod's text folder for English alone. In a game installed in another language the mod's own names and descriptions would be missing (read in the module file, not tried). Blitzkrieg has nine languages; ours are English, and English is better than none.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Every language of the module falls back to the mod's English texts
- [ ] #2 Seen in the running game under another language
<!-- AC:END -->
