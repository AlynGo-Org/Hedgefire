# Releasing Hedgefire

A release is one Velopack package that carries both the launcher and the mod: the launcher in
`current\`, the mod files in `current\payload\` with `payload-manifest.json`. Players install it
once with `Setup.exe` and the launcher keeps both up to date from the public releases repository
(`config/release.json`: `releases_repo`, `feed`). Design: `docs/hedgefire-design.md`, sections 10
and 11. That repository holds only releases and its README, whose source is
`docs/releases-repo/README.md`. Notes for each release are in `release-notes/`.

## Making a release

1. Deploy and check the kit: `python .\scripts\manage.py deploy`, then every runtime case that the
   changes touch (`docs/runtime-testing.md`).
2. Write the notes as Markdown bullets in `release-notes/<version>.md`. The launcher shows each
   `- ` line under "What's new" (at most eight). Keep each line to about 40 characters, one line in
   the card: eight such lines show without scrolling, while longer ones wrap and push the last
   notes out of sight until the player scrolls.
3. Commit everything on `main`.
4. Build and pack:

   ```powershell
   python .\scripts\release.py 1.1.0 --notes .\release-notes\1.1.0.md
   ```

   `release.py` refuses to start unless the tree is clean and on `main`, the identity check over
   tracked files and history is clean, `manage.py check` passes, the notes have content, and the
   version is greater than the newest release in the feed. It then:
   1. downloads the newest release into `local/releases/feed/`, so that `vpk` can make a delta;
   2. runs the launcher's tests;
   3. publishes the launcher self-contained for win-x64 into `local/releases/<version>/publish/`, with the licences of
      everything it is built with (`licenses/third-party.txt`, `scripts/licences.py`; a package under a licence nobody has looked at stops the release);
   4. adds the payload: the files `manage.py deploy` installs, minus `config/release.json`'s
      `exclude` globs: the mod folder with `Hedgefire\HedgefireMod.dll` and `Hedgefire\HedgefireNet.dll`
      (the link layer, [rustdesk-play.md](rustdesk-play.md)), the module descriptors and
      Hedgefire's build of the game's executable, `RelicCOH.exe`, which the launcher writes in the
      game root after keeping the player's file as `RelicCOH.exe.original`, and starts on Play
      ([game-options.md](game-options.md#the-executable), [hedgefire-design.md](hedgefire-design.md#102-payload-and-sync)).
      The unfinished river map is excluded until it is done. The identity check looks through the payload while it is still text;
      then the mod folder is packed into [archives](#the-archives);
   5. writes `payload-manifest.json` (its `executable` names `RelicCOH.exe`, the one file the
      launcher writes in the game root besides the descriptors), `launcher-config.json` (`feed`,
      `skip_movies: false`) and `release-notes.md`;
   6. runs the identity check over the published folder;
   7. packs it with `vpk pack` (package id `AlynGame.Hedgefire`, channel `win`) into
      `local/releases/feed/`.

   `local/releases/` is git-ignored.
5. Publish, **only with the owner's go-ahead for this release**:

   ```powershell
   python .\scripts\release.py 1.1.0 --notes .\release-notes\1.1.0.md --publish
   ```

   `--publish` uploads with `vpk upload github --publish` and tags the release `v<version>`. The
   GitHub token comes from `gh auth token` (check first that `gh auth status` shows the owner's
   account) and reaches `vpk` only through its `VPK_TOKEN` environment variable. It is never put on
   a command line, in a file or in a log.
6. Tag the source commit `v<version>` and push it to the private source repository. This is a push,
   so it also needs the owner's go-ahead.
7. Check the published release from the public URL: the feed (`releases.win.json`) and
   `Setup.exe` download over HTTPS, and the identity check over the downloaded files is clean.

## The archives

Since 2026-12-27 a release holds the mod as Blitzkrieg holds its own (the owner's decision): attributes, art, sounds and the rest in archives by kind, one archive for each map, and a few loose files
over them. The development copy stays loose, for a changed file must be playable at once. `scripts/archives.py` packs the payload folder; what goes where is `archives` in `config/release.json`:

| In the package | Holds | Blitzkrieg's counterpart |
| --- | --- | --- |
| `Hedgefire\Archives\HFAttrib.sga` | everything under `DataAttrib` | `BKAttrib` |
| `HFArt.sga`, `HFSound.sga` | `Data\art`, `Data\sound` | `BKArt`, `BKSound` |
| `HFData.sga` | the rest of `Data`: scripts, the computer's plans, the task bar, the camera | `BKData` |
| `Maps\<map>.sga` | the files of one Stonewall map; two maps never share one | `Maps\<map>.sga` |
| loose | the texts, the films, the libraries, `Ops`, the pictures the launcher chooses from and, once it has, those it chose | `Data`, `DataAttrib`, `Locale` |

- **Kept alike.** Both forms come from one source: the payload is what `manage.py deploy` installs. Every archive is read back by the kit's own reader (`scripts/sga.py`) and must hold every file of its kind byte for byte
  and no other, or there is no release. A file that no kind takes stops it too. The module file's archives are named behind their loose folder, which has the first word, as in `Blitzkrieg.module`.
- **Made by the game's `Archive.exe`**, compressed like Blitzkrieg's: 9,020 files, 887 MB, become 9 archives, 506 MB, in a minute; the whole payload is 47 files, 588 MB. The tool ends with -3 or an access violation, without a word, at a path of more than 259 characters (that, and not
  the number of files, is what stopped it in 2026-11), so it is shown the folders through junctions in a short place. For a player it is a gain: loose, the longest name is 158 characters under the mod's folder, and a long user name in front of it in the
  launcher's own folder is enough to pass the same limit.
- **The same files make the same archive**, bit for bit: every file goes in with one fixed time, 2026-01-01. So an update carries only the archives that changed: on the test releases of 2026-12-27 the whole package is
  608 MB and its installer 616 MB, and the update to a release with one changed script is 242 KB. From 1.0.1 it is the whole package. The time must lie after the stock files' own, the last of which is of 2011-04:
  an older one leaves houses their stock health ([crashes](runtime-testing.md#overrides-of-buildings-with-panel-data-2026-11-09-to-2026-11-12)).
- **From 1.0.1**, a release of loose files, the launcher's sync removes the old files and the folders they leave empty, and writes the archives.
- **In the game**: a release runs in a game folder of its own, in which there is nothing but the stock game and it ([the packed form](runtime-testing.md#the-packed-form)).

## The names

`mod/Hedgefire/Credits.txt` names everyone whose work is in the mod: Relic, the Blitzkrieg team as its own page lists it (`Blitzkrieg_license.rtf`, without its translators, map makers, installer and forum, whose work is not here),
the makers of the four Stonewall maps, and the fonts and packages of the launcher. It is the only copy: the mod folder carries it, and the launcher holds the same file and shows it (Settings, Credits). Groups stand between
empty lines, each under its heading. A copy of somebody's work that comes into the mod brings their name into this file with it.

## Other languages

The mod's texts are English. A game installed in another language shows them rather than "No Range" (the module file's `[locale:...]` sections, each with `Hedgefire\Locale\English` first, as Blitzkrieg does for the
languages it lacks; `manage.py check` looks at every one). The launcher builds its overlay of the game's English texts, with the mod's title, only where there are English ones; in another language the game's own titles
stay. Between 2026-11-22 and 2026-12-27 it needed that file and could not have started such a game; no release has that defect. Seen in a game folder whose English files bear German names
(`release_game.py --language German`, case `mod_texts`).

## Releases

| Version | Published (UTC) | Source tag | Checks after upload |
| --- | --- | --- | --- |
| 1.0.0 | 2026-11-14 20:04 | `v1.0.0` (`07ff62f`) | The feed, `Setup.exe` and the full package were downloaded from `releases/latest/download/` (HTTP 200) and matched the packed files byte for byte; the identity check over them was clean; the public `Setup.exe` was installed silently, `--headless check` against the live feed reported 1.0.0 with no update offered, and it uninstalled cleanly. |
| 1.0.1 | 2026-11-21 21:46 | `v1.0.1` (`ce6ade9`) | `Setup.exe` and the 4.8 MB delta from `releases/latest/download/` (HTTP 200) matched the packed files byte for byte. The public `releases.win.json` lists the same two 1.0.1 entries as the local feed, which also keeps 1.0.0. The identity check over the downloads was clean. The installed 1.0.0 launcher's `--headless check` against the live feed offered 1.0.1. |

## Against Blitzkrieg, before the next release (2026-12-27)

The owner decided on 2026-12-07 that Hedgefire is laid out exactly like Blitzkrieg, and to talk the release over after the work then in hand. What was left
between the two on the morning of 2026-12-27, measured on the installed Blitzkrieg 5.3.6, the mod's source at `02306036` and the published 1.0.1. The decisions, and what was built on them, stand below the table.

| Matter | Blitzkrieg | Hedgefire at `02306036` | For a player who has 1.0.1 |
| --- | --- | --- | --- |
| Files in the game folder | 104 archives, 2557 MB, one a map; over them 47 loose files of hot fixes and texts | 9,050 loose files, 915 MB | 1.0.1 was 464 files, 135 MB. The launcher removes and adds by itself, whatever the form |
| Download | a new installer or patch by hand | the launcher's own update | the next is about 0.5 GB instead of 5 MB: the payload packs to 527 MB, of which Blitzkrieg's art and sounds are 433, the four maps 24, the rest 70 |
| Installer | Inno Setup, into the game folder, the launcher too | per user, without administrator's rights; the payload lies there once more | nothing to do; Blitzkrieg's way would mean a new installation and no updates by itself |
| The game's own binaries | none shipped: it starts the untouched `RelicCOH.exe` and `WW2Mod.dll` | the package holds two whole files of the game with changes, `RelicCOH.exe` (2,819 bytes changed) and `HedgefireMod.dll` (5,814 changed, 471 KB appended). 1.0.1 held neither | their `RelicCOH.exe` is replaced for the first time, the original kept beside it. Removing the launcher does not put it back: it has no hook for that |
| Version in the module file | its own, 5.3.6 | always 0.1 | nothing: the game reads it and compares something else ([below](#who-may-join-whom)) |
| Languages | nine | English; in a game of another language the module names no folder with the mod's texts (read, not tried) | nothing changes with an English game |
| Names of the makers | a page with everyone who made a model, a skin, a sound or a map | none anywhere | - |

**Decided by the owner on 2026-12-27:** no release is meant now, only the preparations. Then: archives, as Blitzkrieg has them; the two binaries stay whole files in the package, and removing
the launcher puts the player's own `RelicCOH.exe` back. Without a decision, as defects: two releases that join each other, the texts in a game of another language, a page with the
makers' names. All of it was built the same day (backlog TASK-4.4 to TASK-4.8): [who may join whom](#who-may-join-whom), [the archives](#the-archives), [the names](#the-names), [other languages](#other-languages), and the
player's own executable ([hedgefire-design.md](hedgefire-design.md#101-install-and-self-update)). What stays open is the leave of other people, below, and the owner's word for a release.

**Other people's work.** Not a matter while nothing is published (the owner, 2026-12-27); it comes back with a public release. 1.0.1 held none. The next release would be the first with it:

- **Blitzkrieg's:** 4,279 files, 546 MB, 60 % of the mod (`reports/blitzkrieg-art.json`): vehicles, soldiers, weapons, sounds, icons. Nothing the team says about reuse was found: its installer's text only disclaims a warranty,
  ModDB refuses automated reading, and forum.bkmod.net shows nothing but an invitation to its Discord.
- **Four Stonewall maps** ([stonewall.md](stonewall.md#the-maps)), as their topics say it, none with a word on reuse: Urban Battle, "I made this map" (dogger321, 2007-10-06); Dawnville, signed Robin "Chi3f" Dahl (chief, 2010-04-06),
  loosely after a map of another game; The Castle War, whose opener does not claim to have made it (Wolves-69, 2008-10-26); Central Island, author unknown.

## Who may join whom

A host compares with its guest, in this order (`RelicCOH.exe` 2.602, 0x476820): the password, `-dev`, the mod's name, its "version", a number for the executable, the engine module's name and fingerprint, and a "data" fingerprint. Read in
the disassembly on 2026-12-27, they are not what they are called: the version and the executable's number are both the build number written into the executable (602; 604 in Hedgefire's), and the data fingerprint is that of the file
`SimEngine.dll`. `ModVersion` of the module file goes nowhere. What tells one release from another is the module's fingerprint alone, which the module works out itself (0x10357430, 0x10353CD0): every attribute of the game, and, only with
`-archiveOnly` on the command line, every script under `Data\scar` and `Data\scenarios`. Neither Blitzkrieg nor Hedgefire starts so. So two releases with other attributes never joined; two that differ in scripts or in the engine module alone
did (the same fingerprint in the runs `20261226T161328Z` and `20261226T215732Z`, with another module and other scripts between them), and could fall out of step in the middle of a match.

Since version 16 of the engine module (2026-12-27, `scripts/templates/own-release.asm`) the fingerprint holds the scripts always, of the scenarios those of the mod's own maps alone, so that friends may have different maps of
their own, and a stamp of the module's own build. A game of another release is not in the guest's list at all ("0 games listed, 1 filtered" below it): a friend who does not see the game has another release. Two copies in the
network test (`--lan plain --other-release`, the guest with one script more): before, the guest joined (`20261227T010027Z`); after, it does not (`20261227T011159Z`), and two equal copies play as ever (`20261227T011418Z`). The
fingerprint takes the game a tenth of a second at its start. The development copy and a release made of the same source have the same one (`d3274794` in the menus of both, 2026-12-27).

## Testing the pipeline

`python -m unittest test-release` (from `scripts`) checks the script with every command faked.

`python .\tests\scripts\release_e2e.py` checks the whole update path on this PC, without a window.
It takes about a quarter of an hour and needs a clean, committed tree. The test packs three test releases
(`0.0.1-e2e` to `0.0.3-e2e`, package id `AlynGame.Hedgefire.E2E`) into a local feed and serves
only the newest release's files over a local HTTP server, as GitHub's `releases/latest/download/`
does. It then:

- installs the first release silently;
- drives the installed launcher headless through a sync into a fake game folder that holds the published 1.0.1, a
  release of loose files, as its launcher left it: afterwards the folder holds the new release and nothing else;
- updates with a delta, and checks the sync;
- updates from two versions behind, which must fall back to the full package;
- uninstalls, after which the game's own executable is back.

The result goes to `local/releases/e2e-<stamp>/result.json`, in a folder of about 9 GB; delete it afterwards. The first run,
`e2e-20261114T191717Z`, passed all 21 checks, the one of the archives, `e2e-20261227T023638Z`, all 24, in 14 minutes. With the intermediate delta missing (404), Velopack fetched the newest full
package.

These options exist for that test: `--feed-dir DIR` packs into a local feed folder instead of
downloading from GitHub, `--feed-url URL` writes that feed into the packed `launcher-config.json`,
and `--package-id ID` packs under another id.
