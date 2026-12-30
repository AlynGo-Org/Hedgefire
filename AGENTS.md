# Hedgefire: the rules for every session

A mod for the installed Company of Heroes: Tales of Valor 2.602. How to work on it: [docs/development.md](docs/development.md). Every page: [docs/README.md](docs/README.md). A date behind a rule is the day the owner decided it.

## What it is built on

- The base is the original game, not another mod. The game's own programs, archives and descriptors, and every other mod installed beside it, stay as they are. One exception: `RelicCOH.exe` is Hedgefire's build of the game's program, and the
  untouched file lies beside it as `RelicCOH.exe.original`; never "repair" it (2026-11-21, 2026-12-07). The mod runs on its own copy of the engine module, `Hedgefire\HedgefireMod.dll` (2026-11-30).
- **The two programs leave this PC only as patches** (`mod/patches/`): our bytes, put into the player's own files by the launcher. The whole files are in no commit and no release (2026-12-27).
- Data and art of Blitzkrieg may be copied in, and every copy stands alone: blueprints, art, models, sounds and strings are copied, every reference points to the copy, and the mod runs where Blitzkrieg is not installed (2026-11-07). Checklist and
  precedents: `docs/blitzkrieg-architecture.md`; read it before designing a feature. Whose work it is stands in `mod/Hedgefire/Credits.txt`.
- Features are built as the stock game builds them: attribute data for units, abilities and upgrades, SCAR where it is the game's own way or data cannot express it. Scripts are few and orderly (2026-11-09).
- Friends have the raw game and no other mod. Whatever the mod needs is in its setup, and a release is tried on a raw game (2026-12-27).

## Order

- One folder of ours lies in the game folder, `Hedgefire`; this repository is `Hedgefire\Source` in it. In the game's root there is of ours only what the engine or a tool must have there: `Hedgefire*.module`, `RelicCOH.exe` with its original, `AGENTS.md`,
  `backlog.config.yml` (2026-12-27).
- Every file in its folder (`docs/development.md`). What belongs to this PC only goes into `local/`, and `scripts/clean.py` keeps that small. No second repository, no copies beside the original, no left-overs.
- Project files, identifiers, tool output and texts of the game are English.
- The repository is public. No name, address, account or machine of the owner or of a friend is written into a file or a commit; the `pre-push` hook looks for them.

## Proof

- Every change of play passes a case in the game before it is called working (`scripts/run-runtime-test.py`, `docs/runtime-testing.md`); write the case if there is none, see it fail, then pass. Parsing files proves nothing about the engine.
- Between releases a change runs its own case and the checks of the builds it touched. The whole set belongs to the release (2026-12-16).
- The tests may start the game in a window at any time, without mouse, keyboard or clipboard; never while the owner's own game runs, and they never close it (2026-11-09). Anything else that starts the game or takes the focus needs the owner's word.
- Campaign, Skirmish and network play are proved apart.

## The board

Record each task before starting it, including work the agent identifies, test preparation, recovery, and follow-ups (owner, 2026-12-30). Use an existing card when it covers the work. Record separate outcomes as child cards. Keep progress, verification and blockers on the corresponding card.

Every open task is a card (`docs/board.md`). Read the board first, go on with the card in *In Progress*; a request becomes cards before the work; what was found and decided goes onto the card; *Done* needs a proof for each criterion. Critical first, then bugs,
then the rest; a batch is approved by its numbers. Cards are changed with the `backlog` command or its MCP server and committed with their work.

## Changes and releases (2026-12-27)

- **Finished work writes its line into `CHANGELOG.md` under *Unreleased* in the same commit**, and updates its page in `docs/`.
- **Numbers:** PATCH for mended bugs alone, MINOR for anything new or changed in play, MAJOR on the owner's word.
- **When a round of work is done and the owner says it is ready, it is released**, from the first step of `scripts/release.py` to the last, without further questions: `status`, `prepare`, `test`, `publish` (`docs/release.md`). That word covers the push, the tag
  and the publication. A serious failure stops it: the game crashes or does not start, a match falls out of step, a map does not load, an update or a removal fails. Other failures become cards and are named in the notes.
- A bug in the released version, while `main` holds unfinished work, is mended on `hotfix/<number>` from the release's tag, released from there and merged back.
- `main` is the only lasting branch. Nothing is pushed or published outside a release without the owner's word.
