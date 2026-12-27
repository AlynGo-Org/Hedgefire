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
   1. downloads the newest release into `releases/feed/`, so that `vpk` can make a delta;
   2. runs the launcher's tests;
   3. publishes the launcher self-contained for win-x64 into `releases/<version>/publish/`;
   4. adds the payload: the files `manage.py deploy` installs, minus `config/release.json`'s
      `exclude` globs: the mod folder with `Hedgefire\HedgefireMod.dll` and `Hedgefire\HedgefireNet.dll`
      (the link layer, [rustdesk-play.md](rustdesk-play.md)), the module descriptors and
      Hedgefire's build of the game's executable, `RelicCOH.exe`, which the launcher writes in the
      game root after keeping the player's file as `RelicCOH.exe.original`, and starts on Play
      ([game-options.md](game-options.md#the-executable), [hedgefire-design.md](hedgefire-design.md#102-payload-and-sync)).
      The unfinished river map is excluded until it is done;
   5. writes `payload-manifest.json` (its `executable` names `RelicCOH.exe`, the one file the
      launcher writes in the game root besides the descriptors), `launcher-config.json` (`feed`,
      `skip_movies: false`) and `release-notes.md`;
   6. runs the identity check over the published folder;
   7. packs it with `vpk pack` (package id `AlynGame.Hedgefire`, channel `win`) into
      `releases/feed/`.

   `releases/` is git-ignored.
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

## Releases

| Version | Published (UTC) | Source tag | Checks after upload |
| --- | --- | --- | --- |
| 1.0.0 | 2026-11-14 20:04 | `v1.0.0` (`07ff62f`) | The feed, `Setup.exe` and the full package were downloaded from `releases/latest/download/` (HTTP 200) and matched the packed files byte for byte; the identity check over them was clean; the public `Setup.exe` was installed silently, `--headless check` against the live feed reported 1.0.0 with no update offered, and it uninstalled cleanly. |
| 1.0.1 | 2026-11-21 21:46 | `v1.0.1` (`ce6ade9`) | `Setup.exe` and the 4.8 MB delta from `releases/latest/download/` (HTTP 200) matched the packed files byte for byte. The public `releases.win.json` lists the same two 1.0.1 entries as the local feed, which also keeps 1.0.0. The identity check over the downloads was clean. The installed 1.0.0 launcher's `--headless check` against the live feed offered 1.0.1. |

## Against Blitzkrieg, before the next release (2026-12-27)

The owner decided on 2026-12-07 that Hedgefire is laid out exactly like Blitzkrieg, and to talk the release over after the work then in hand. What is left
between the two, measured on the installed Blitzkrieg 5.3.6, the mod's source at `02306036` and the published 1.0.1. The decisions stand below the table.

| Matter | Blitzkrieg | Hedgefire today | For a player who has 1.0.1 |
| --- | --- | --- | --- |
| Files in the game folder | 104 archives, 2557 MB, one a map; over them 47 loose files of hot fixes and texts | 9,050 loose files, 915 MB | 1.0.1 was 464 files, 135 MB. The launcher removes and adds by itself, whatever the form |
| Download | a new installer or patch by hand | the launcher's own update | the next is about 0.5 GB instead of 5 MB: the payload packs to 527 MB, of which Blitzkrieg's art and sounds are 433, the four maps 24, the rest 70 |
| Installer | Inno Setup, into the game folder, the launcher too | per user, without administrator's rights; the payload lies there once more | nothing to do; Blitzkrieg's way would mean a new installation and no updates by itself |
| The game's own binaries | none shipped: it starts the untouched `RelicCOH.exe` and `WW2Mod.dll` | the package holds two whole files of the game with changes, `RelicCOH.exe` (2,819 bytes changed) and `HedgefireMod.dll` (5,814 changed, 471 KB appended). 1.0.1 held neither | his `RelicCOH.exe` is replaced for the first time, the original kept beside it. Removing the launcher does not put it back: it has no hook for that |
| Version in the module file | its own, 5.3.6 | always 0.1 | nothing: the game reads it and compares something else ([below](#who-may-join-whom)) |
| Languages | nine | English; in a game of another language the module names no folder with the mod's texts (read, not tried) | nothing changes with an English game |
| Names of the makers | a page with everyone who made a model, a skin, a sound or a map | none anywhere | - |

**Decided by the owner on 2026-12-27:** no release is meant now, only the preparations. Then: archives, as Blitzkrieg has them; the two binaries stay whole files in the package, and removing
the launcher puts the player's own `RelicCOH.exe` back. Without a decision, as defects: two releases that join each other, the texts in a game of another language, a page with the
makers' names. The work: backlog TASK-4.4 to TASK-4.8.

**Other people's work.** Not a matter while nothing is published (the owner, 2026-12-27); it comes back with a public release. 1.0.1 held none. The next release would be the first with it:

- **Blitzkrieg's:** 4,279 files, 546 MB, 60 % of the mod (`reports/blitzkrieg-art.json`): vehicles, soldiers, weapons, sounds, icons. Nothing the team says about reuse was found: its installer's text only disclaims a warranty,
  ModDB refuses automated reading, and forum.bkmod.net shows nothing but an invitation to its Discord.
- **Four Stonewall maps** ([stonewall.md](stonewall.md#the-maps)), as their topics say it, none with a word on reuse: Urban Battle, "I made this map" (dogger321, 2007-10-06); Dawnville, signed Robin "Chi3f" Dahl (chief, 2010-04-06),
  loosely after a map of another game; The Castle War, whose opener does not say that he made it (Wolves-69, 2008-10-26); Central Island, author unknown.

## Who may join whom

A host compares with his guest, in this order (`RelicCOH.exe` 2.602, 0x476820): the password, `-dev`, the mod's name, its "version", a number for the executable, the engine module's name and fingerprint, and a "data" fingerprint. Read in
the disassembly on 2026-12-27, they are not what they are called: the version and the executable's number are both the build number written into the executable (602; 604 in Hedgefire's), and the data fingerprint is that of the file
`SimEngine.dll`. `ModVersion` of the module file goes nowhere. What tells one release from another is the module's fingerprint alone, which the module works out itself (0x10357430, 0x10353CD0): every attribute of the game, and, only with
`-archiveOnly` on the command line, every script under `Data\scar` and `Data\scenarios`. Neither Blitzkrieg nor Hedgefire starts so. So two releases with other attributes never joined; two that differ in scripts or in the engine module alone
did (the same fingerprint in the runs `20261226T161328Z` and `20261226T215732Z`, with another module and other scripts between them), and could fall out of step in the middle of a match.

Since version 16 of the engine module (2026-12-27, `scripts/templates/own-release.asm`) the fingerprint holds the scripts always, of the scenarios those of the mod's own maps alone, so that friends may have different maps of
their own, and a stamp of the module's own build. A game of another release is not in the guest's list at all ("0 games listed, 1 filtered" below it): a friend who does not see the game has another release. Two copies in the
network test (`--lan plain --other-release`, the guest with one script more): before, he joined (`20261227T010027Z`); after, he does not (`20261227T011159Z`), and two equal copies play as ever (`20261227T011418Z`). The
fingerprint takes the game a tenth of a second at its start. The development copy and a release made of the same source have the same one.

## Testing the pipeline

`python -m unittest test-release` (from `scripts`) checks the script with every command faked.

`python .\scripts\test-release-e2e.py` checks the whole update path on this PC, without a window.
It takes about ten minutes and needs a clean, committed tree. The test packs three test releases
(`0.0.1-e2e` to `0.0.3-e2e`, package id `AlynGame.Hedgefire.E2E`) into a local feed and serves
only the newest release's files over a local HTTP server, as GitHub's `releases/latest/download/`
does. It then:

- installs the first release silently;
- drives the installed launcher headless through a sync into a fake game folder;
- updates with a delta, and checks the sync;
- updates from two versions behind, which must fall back to the full package;
- uninstalls.

The result goes to `releases/e2e-<stamp>/result.json`. The first run, `e2e-20261114T191717Z`,
passed all 21 checks. With the intermediate delta missing (404), Velopack fetched the newest full
package.

These options exist for that test: `--feed-dir DIR` packs into a local feed folder instead of
downloading from GitHub, `--feed-url URL` writes that feed into the packed `launcher-config.json`,
and `--package-id ID` packs under another id.
