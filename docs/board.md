# The board

Every open task of this project is a card on one board, so that the owner sees at any time what is being done and what waits (asked by the owner on
2026-12-26). It is kept with [Backlog.md](https://backlog.md) by the global rule (`~/.claude/global-rules.md`, section 9, "Local project progress with
Backlog.md"); this page says only what is particular to Hedgefire.

**To see it:** `Hedgefire\Source\Open-Board.cmd` starts the board's server if it is not running and opens <http://127.0.0.1:6421/>. The address answers on this PC
only, until the PC is shut down. (6420 is the board of another project of the owner's.)

## Where it lies

| What | Where |
| --- | --- |
| The cards, tracked by the kit's Git | `Hedgefire/Source/backlog/` |
| The settings: columns, priorities, labels, the definition of done, the port | `backlog.config.yml` in the game folder, where every session starts and the `backlog` MCP server looks. It is not in Git; the table below is enough to write it again with `backlog init "Hedgefire" --defaults --no-git --agent-instructions none --auto-open-browser false --web-port 6421 --backlog-dir "Hedgefire/Source/backlog" --config-location root` |
| What opens it | `Hedgefire/Source/Open-Board.cmd`, `Hedgefire/Source/scripts/open-board.ps1` |

| Setting | Value |
| --- | --- |
| Columns | `Clarifying` (a question to the owner is open), `Ready`, `In Progress`, `Blocked` (the reason stands on the card), `Done`; a new card starts in `Clarifying` |
| Priorities | `Critical`, `High`, `Medium`, `Low` |
| Types | `bug`, `enhancement`, `feature`, `spike`, `docs`, `chore` |
| Labels | the part of the mod: `stonewall`, `lobby`, `sound`, `computer-players`, `headquarters`, `art`, `launcher`, `units`, `maps`, `network`, `engine`, `tooling`, `documents`, `release` |
| Definition of done | its case seen failing before and passing after; looked at in the running game; the page and the line in [changes.md](../CHANGELOG.md) in the same commit; computer players use it too |

Columns, priorities and types are those of the owner's other board, so that both read alike.

## How it is used here

1. **At the start of a session** read the board (`backlog task list --plain`), before the roadmap and before asking what is next. Go on with the card in
   `In Progress`.
2. **Record each task before starting work** (owner, 2026-12-30). This covers owner requests, work the agent identifies, setup, recovery, testing and
   follow-ups. Check for an existing card first. Give each separate outcome a card describing the reason and the acceptance criteria. Use a parent
   card for a batch. When the owner requests clarification before filing, settle the open questions first. A request to record future work stays
   outside the current implementation.
3. **The order:** `Critical` first, then every bug by priority, then the rest by priority. A batch is approved by its numbers (`AskUserQuestion`); inside
   an approved batch nothing is asked. The owner lifted the earlier hold on 2026-12-27. The release rule in [AGENTS.md](../AGENTS.md) applies after the tests.
4. **While a card is in hand** it is in `In Progress` with its plan. Record decisions, measurements, run IDs and remaining checks in the notes.
   Record interruptions and the last verified step. Mark a blocked task with its dependency or reason and keep independent work moving.
5. **Done** means every acceptance criterion was checked with what proved it. What could not be done leaves the card open or becomes a card of its own
   with the reason. A finished card stays on the board until a clean-up.
6. Cards are changed with the CLI or the MCP server only, never by editing the files. Texts are English, without personal data; "the owner" is the owner.
7. The cards are committed with the work they describe.

The design pages keep the designs, [changes.md](../CHANGELOG.md) what is built, [roadmap.md](roadmap.md) the history of the requests before the board; an open
point lives on the board alone.
