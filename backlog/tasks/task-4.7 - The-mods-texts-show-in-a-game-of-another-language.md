---
id: TASK-4.7
title: The mod's texts show in a game of another language
status: Done
assignee:
  - '@claude'
created_date: '2026-12-27T00:56:10Z'
updated_date: '2026-12-27T02:52:06Z'
labels:
  - release
dependencies: []
documentation:
  - Hedgefire/Source/docs/release.md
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
- [x] #1 Every language of the module falls back to the mod's English texts
- [x] #2 Seen in the running game under another language
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
**Built, 2026-12-27.** All eleven other languages of the module file name `Hedgefire\Locale\English` first, as Blitzkrieg does for Japanese and Korean; `manage.py check` looks at every one. Found on the way: the launcher could not have started such a game at all, for it looked for the English texts the game then has not (since 2026-11-22, in no release); test written first, failed, now passes.

**In the game,** in a folder whose English files bear German names (`release_game.py --language German`), case `mod_texts`: before, "$19020000 No Range" (`20261227T021800Z`, failed); after, the mod's first and last text and the game's own (`T021916Z`, passed). The lobby with Hedgefire's options in the same game: `T022019Z-lobby`.
<!-- SECTION:NOTES:END -->
