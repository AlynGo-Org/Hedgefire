# One folder, one repository, one setup (design)

Status: **draft for the owner's approval, 2026-12-27**, after a review by a reader who did not write it. Card TASK-12. Once it is built, what stays true moves into
[release.md](../release.md), [hedgefire-design.md](../hedgefire-design.md) and the README, and this page goes.

## 1. Intent

Friends of the owner play Hedgefire together. They should get it without knowing anything about mods: download one file, run it, press Play, and never
think about versions again. Today the parts for that exist (a launcher, a one-file setup, updates from GitHub, a release script), but the setup finds a game
only through the uninstall list and five hard-coded folders, installs into it at the first Play, and offers updates instead of taking them; and nobody has tried the mod on a raw game.

The project behind it has grown untidy: 80 GB, 76 of them stale, two Git repositories beside each other, folders whose names say nothing. The owner's
main aim is order: one folder, one repository, a standard structure, and a fixed way from finished work to a release.

**Goals**

1. In the game folder there is one folder of ours, `Hedgefire`, with everything in it. Only what the engine or a tool must have in the root lies there.
2. One Git repository, on disk and on GitHub: `AlynGo-Org/Hedgefire`, public, with a standard layout, its page and its releases.
3. A friend with the raw game 2.602 and nothing else gets from the download to Play with one file and at most one question (the game folder, if it is not found).
4. The launcher takes updates by itself at every start.
5. A release is built by GitHub from a tag, out of exactly the files that were tested, and its setup has met a raw game before anyone can download it.
6. One written way to number versions, list changes and release, which every session follows.

**Not goals:** changes to units, rules or maps of the mod, and mending its bugs (cards for other sessions); Steam's edition; code signing; other languages of the launcher; a version
number inside the game's menu (a card of its own).

**Would be a failure even if everything works:** a program file of the game published whole; the repository on the development PC deleted by a launcher; personal data in the public history; a
release that was not run on a raw game; something installed on a friend's PC that they did not agree to; friends who cannot see the owner's game after the evening's update.

## 2. The owner's decisions (2026-12-27)

| Matter | Decision |
| --- | --- |
| GitHub | One repository, public, in `AlynGo-Org`. Nothing in it is encrypted, and the mod needs no code to open |
| Other people's work | It is in the public package, with the makers' names (`Credits.txt`) |
| Maps | All of Blitzkrieg's maps are in the package |
| Requirements | Friends have the raw game and no mod: all that is needed is in the setup |
| Updates | The launcher checks at every start and installs what it finds. Replaces the optional update of 2026-11-14 |
| Release | The hold of 2026-11-22 is lifted. After the release tests pass, push and publish without asking again |
| Stale data | Goes: run pictures, deploy copies, build outputs, left-over tools, and what else is useless, at the agent's discretion |

## 3. Facts this stands on (measured 2026-12-27)

- **The game's executable on the development PC differs from the signed one:** its THQ signature does not match its content, while `WW2Mod.dll` and the others are valid. A friend's may be another variant. Our build
  changes 2,819 bytes of it in 114 places (18 of them behind the last section, where the old signature lay and nothing needs comparing), and of `WW2Mod.dll` 5,829 bytes in 117 places plus 471 KB behind its end: together about
  220 KB packed, against 16 MB for the two whole files. The build 2.603, which friends may have from the owner, differs from the stock file only where ours writes anyway, so both give the same result.
- **Windows knows where the game is**, though it has no uninstall entry: the game list of the Game Bar (`HKCU\System\GameConfigStore`), the firewall's rules, the compatibility settings and
  the shell's name cache each hold the full path of `RelicCOH.exe` on this PC.
- **Not a raw game so far:** the module file names 70 community maps in `WW2\Maps`, which this PC has since 2026-10-30, and `release_game.py` copies them into its "stock" folder. An archive that is named and
  absent is no obstacle (`6p_Villers-Bocage` is one today).
- **Blitzkrieg's maps:** 42 in 39 archives, 551 MB. Most have the same ground as the community versions the owner plays. Every blueprint they place exists in the stock game or Hedgefire but one, a bunker
  on Lyon, which has been played without it since November. Eight carry another mod's name in their `.info` and would not be listed. Of the ten community maps played with friends since November, `6p_trun_conversion` alone is not among them.
- **What a release needs and Git does not hold:** 25 files of the Stonewall maps (116 MB), and those maps. 45 texts of the mod lie in Git with other line ends than on this disk.
- **The archive format** (SGA 4) is understood: both checksums were computed anew and match, so archives can be written without the game's `Archive.exe`, also on GitHub's machines.
- **A friend's PC lacks nothing else.** Our libraries need Windows 10 and what the game itself needs. Play over the internet needs RustDesk 1.5.5 (26 MB, AGPL-3.0), pointed at the same server as the owner's.
- **Only equal releases see each other** ([release.md](../release.md#who-may-join-whom)), the owner is the host, and the development PC starts the development copy.
- **The launcher 1.0.0 installed on this PC** knows a development install by `_Modding\.git` only, and deletes whatever it does not know inside `Hedgefire\` after one confirmation.
- **Velopack** gives a removal 30 seconds and no window, and starts the old version again when an update cannot be applied.
- GitHub leads the old address of a renamed repository to the new one, `releases/latest/download/` included (tried with a repository that moved). It takes files up to 2 GB; ours will be about 1.2.
- The whole pre-release set is about 250 runs, eleven hours.
- No text in the whole history holds a friend's name, a RustDesk ID or a private address.

## 4. Approaches

| Question | Chosen | Not chosen, and why |
| --- | --- | --- |
| Setup | The existing Velopack setup; the launcher it opens finds the game and installs into it at once | *Inno Setup into the game folder*, as Blitzkrieg does: administrator rights, and an updater to write anew. *A small setup that downloads the rest*: the owner wants everything in the file |
| The game's two binaries | Only our bytes, put into the player's own files on their PC | *The whole files* (decided earlier the same day): would publish the game's own programs, and one that is not the original at that |
| Where the source lies | `Hedgefire\Source`, beside the installed mod | *The mod folder as the repository itself*: sources and installed copies mixed in one list. *Outside the game folder*: cleaner, but not what the owner asked |
| Who builds a release | GitHub, from a tag, compared with what was tested | *This PC*: every small fix would send 2.4 GB up the home line |
| Where the maps lie | In a release of their own of the same repository (`maps-1`), their hash in our settings | *In Git*: 680 MB for good, and a maker's wish to be taken out would mean rewriting history. *Git LFS*: 10 GB a month |
| History | Kept, without the game's programs | *A new start*: loses the reasons behind six weeks of work |
| Evenings with friends | The development PC keeps a second game folder with the release, and the launcher there has two buttons | *Playing only right after a release*; *changing the two copies by hand* |

## 5. The folders

```text
Company Of Heroes - Tales Of Valor\
├─ Hedgefire\                    everything of ours
│  ├─ Data, DataAttrib, Locale, Movies, Branding, Ops, Archives, *.dll, Credits.txt     the installed mod, as on a friend's PC
│  └─ Source\                    the repository (was _Modding)
│     ├─ README.md  CHANGELOG.md  LICENSE.md  AGENTS.md  .github\
│     ├─ mod\                    what is installed (was workspace\)
│     ├─ launcher\  net\         the launcher and the link layer
│     ├─ scripts\  config\       the tools that build, check, test and release
│     ├─ tests\                  runtime cases, probes, the scripts' own tests
│     ├─ design\  docs\  reports\  patches\  backlog\
│     └─ local\                  this PC only, never tracked: tools, reference, downloads, backups, releases, runs, play
├─ Hedgefire*.module, RelicCOH.exe, RelicCOH.exe.original                               the engine wants them here
└─ AGENTS.md, backlog.config.yml                                                        where sessions start: a pointer and the board's settings
```

- **Names.** `workspace` becomes `mod`; `reports/runtime` becomes `local/runs`; `tools`, `reference`, `downloads`, `backups` and `releases` move into `local`. `scripts/test-*.py` become `tests/scripts/test_*.py`, which
  Python's own test discovery finds. The 98 probes move out of the cases into `tests/runtime/probes`; the runner looks in both. `docs/` gets an index. The finished plans leave the tree and stay in the history.
- **One place for places.** The kit, the game, the source and `local` are named in one small module for Python and one for JavaScript, instead of anew in 45 scripts.
- **Every file of `mod` is stored exactly as it is on disk** (`-text`), so that a checkout anywhere gives the same bytes.
- **`AGENTS.md`** with the project's rules is tracked in the repository. The one in the game folder says where it is and holds what concerns only the owner's sessions.
- **`_DisconnectTimeout`** has done its work: the executable's build does the same since 2026-12-07. Its history is kept as a bundle; the folder goes.

**What is deleted** (76 GB): pictures and films of past test runs, except those an open card names and a few chosen for the public page (results and logs stay); 371 deploy copies and 31 snapshots of the source, whose 5,322
in-between versions that Git lacks are kept in one packed file; build outputs; the local copies of releases 1.0.0 and 1.0.1; downloaded packages of installed tools; the trial code of two finished spikes; draft art whose finals are
tracked; 22 stray `xvidff` files; `.playwright-cli`; the game's own logs of test runs in the profile (967 MB, in a synchronised folder). **What stays:** the river map, the bundle of the history before 2026-11-14, the copies of the
original descriptors, the maps' sources, Blitzkrieg and Improved as installed, everything in `WW2`. From now on `scripts/clean.py` does this by rule: pictures older than a week, copies beyond the last five, the game's logs of a run once they are copied.

**The order,** because a wrong step could cost the repository or publish what must not be published:

1. a verified bundle of the whole history;
2. three paths leave the unpushed commits: `workspace/RelicCOH.exe`, its former name `workspace/HedgefireCOH.exe`, `workspace/Hedgefire/HedgefireMod.dll`. Before anything changes on GitHub, because the address this clone pushes to is the one that
   becomes public. The commits already pushed do not hold them and stay as they are;
3. the launcher 1.0.0 is uninstalled;
4. the folder is renamed on the same drive, and the development launcher is built anew.

The new launcher knows a development install by `Hedgefire\Source\.git`, and on any PC it deletes nothing in a mod folder that has a `.git` within two levels.

## 6. What the setup contains

- **The mod in archives,** as built on 2026-12-27, written by our own packer in place of `Archive.exe`.
- **43 maps** in `Hedgefire\Archives\Maps`: Blitzkrieg's 42 and `6p_trun_conversion`. The eight with another mod's name are packed anew with the name the rest have, and "BK EXPERIMENT" and "BK MOD TIP" leave
  their titles. They stand before `WW2\Maps` in the module file, so that two players never have two versions of one map. Their makers go into `Credits.txt`, from Blitzkrieg's own list. With the Stonewall maps' 25 files they lie in the release
  `maps-1`, marked as a pre-release so that it is never "the latest"; a script fetches them where they are missing and compares their hash.
- **Two patches** instead of the two binaries: for each changed place its position, the checksums of what may stand there (the stock file's, for the executable also the build 2.603's) and our bytes, then what is appended.
  `build-executable.py` and `build-engine-dll.py` write them; `manage.py deploy` and the launcher apply them, from one description and with the same test data. Every place is checked before anything is written. A file that does
  not fit is left alone, and the player reads which file it is, which version was found and what to do: also when a hand-made copy of Hedgefire has left its own executable there without the game's. The whole files are in
  neither Git nor a release.
- **RustDesk's official installer** (its hash fixed in `config/release.json`), its licence and the address of its source. The Friends page offers it when RustDesk is missing; it runs only when the player presses the button and
  agrees in Windows' own question. The owner's server is not named in anything public: RustDesk exports its server settings as a line of text, the owner sends that line to a new friend, and the friend imports it. The page says so.

The download is about 1.2 GB. On the friend's PC it takes 2.4 GB on the system drive (the launcher keeps what it repairs and updates from) and 1.2 GB in the game folder.

## 7. The setup and the launcher, as a friend sees them

```text
Hedgefire-Setup.exe   →  Hedgefire's picture and a bar, no questions, no administrator rights
the launcher opens    →  Looking for your game…            Found D:\Games\Company of Heroes
                      →  Installing Hedgefire… 43 %
                      →  Ready to play                     [ PLAY ]
```

- **Finding the game:** the folder used last; Windows' own records (section 3) and the uninstall entries; shortcuts on the desktop and in the Start menu that lead to `RelicCOH.exe`; the known folder names on every fixed drive; at last a
  walk through the drives, four levels deep, without Windows' own folders and for at most 20 seconds. Each candidate is checked as today (version, files). If none is right, the launcher says so and asks for the folder.
- **Installing** begins as soon as the game is found, and again after an update. Before it, the free room is checked and named if it is too little. A `Hedgefire` folder that somebody made by hand is
  replaced only after the question that exists today. Before every Play the files are compared, as today.
- **A protected game folder** (Program Files): Windows asks once. With that consent the launcher gives this account the right to write in the game folder, so that later updates and the removal need no further question.
- **Updating:** at every start the launcher looks, downloads with a bar, installs, starts anew and brings the game folder up to date. **Not now** leaves it for this time, and Play works with the installed version; so it does without
  internet or after a failed download. An update that could not be installed is not tried again by itself: the launcher remembers it, says so and offers a button, so that it can never go in circles.
- **Removing** it in Windows takes away all it put into the game folder and gives the player's own `RelicCOH.exe` back. The same happens to the old folder when the player chooses another one. Saved games and the profile stay.
- The game is started so that Windows does not scale its picture, as on the owner's PC.
- **On the development PC** the launcher has two buttons: Play for the development copy, and **Play 1.1.0** for the release in `local\play`, a game folder of its own made of hard links, where the lists of maps and games are those the friends have.

## 8. GitHub

**One repository.** The public `Hedgefire-Releases` is renamed `Hedgefire` and receives the source; the private repository of that name is renamed out of the way first and deleted at the very end, when the release is
verified and its history lies in the bundle. The old address leads on to the new one, so launchers that are installed find the update; this is tried with the real 1.0.0. The `main` of the public repository, which holds only a README, is
replaced by ours, and the tags `v1.0.0` and `v1.0.1` point to their real sources.

**Its page:** a README for players first (picture, download button, what is needed, three steps, questions, names), then for developers; description, topics, website; issues with a form for a bug and one for a wish; no wiki, projects or
discussions; `main` and the `v*` tags protected against deletion and rewriting. `LICENSE.md` says what is ours, that the rest belongs to its makers, that nothing may be sold, and how to have something taken out.

**On every push** (`ci.yml`): the launcher is built and tested, the scripts' tests that need no game run, every script and settings file is parsed. Only the needed folders are fetched.

**On a tag `v*`** (`release.yml`), with no secret but GitHub's own token:

1. fetch the maps' release, build the launcher and the payload from the tag, and compare the payload's digest with the one recorded when it was tested; a difference ends it;
2. pack the setup, the full package and the difference to the last release; put them into a draft;
3. on a second, fresh Windows: run the setup as a friend does, start the launcher, take a picture, check every file, install RustDesk's package, remove everything.

GitHub has no game, so the last step is taken here: `release.py publish` downloads the draft's setup, installs it, lets its launcher install into a raw game folder, starts the game from there, and only then publishes and
compares what the public address gives. The workflow can also be run by hand for a rehearsal.

**Nothing private goes out.** A `pre-push` hook runs the identity check over what is about to be pushed, now also for private network addresses and for the friends' names and RustDesk IDs in this PC's launcher settings, which are read
and never written anywhere. Before the first public push it goes over the whole history.

## 9. Versions, changes, releases

- **Numbers:** `MAJOR.MINOR.PATCH`. PATCH: only mended bugs. MINOR: something new or changed in play. MAJOR: a new generation of the mod, the owner's word. The next is **1.1.0**. The launcher and the mod share the number, and friends always
  need the same one to meet in a match.
- **`CHANGELOG.md`** is the one list of changes and takes the place of `docs/changes.md` and `release-notes/`. Finished work adds its line under *Unreleased*: Added, Changed or Fixed. *Highlights*, at most eight short lines, are what the launcher and the
  release page show.
- **`python scripts/release.py`** has four steps: `status` (what is waiting, and which number it makes), `prepare` (number, date, payload, and a raw game folder into which the launcher itself installs), `test` (the release set in that folder, which can be
  interrupted and goes on), `publish` (records the digest, commits, tags, pushes, follows GitHub's work, takes the last step above, renews `local\play`).
- **A bug in the released version** while `main` has unfinished work: a branch `hotfix/1.1.1` from the tag, released from there and merged back.
- **The rule for every session** (`AGENTS.md`): work that is finished is written into the changelog in the same commit. When a round is done and the owner says it is ready, `release.py` is run from the first step to the last without further questions; that word
  covers the push, the tag and the publication. A failure that is serious stops it: the game crashes or does not start, a match falls out of step, a map does not load, an update or a removal fails. Others become cards and are named in the notes.

## 10. How it is proved

1. After the move: every script's `--check`, all unit tests, `manage.py check`, three runtime cases, the board, the development launcher.
2. The patches: both binaries come out bit for bit as today's builds, in Python and in C#, from the stock file and from 2.603; damaged and foreign files are refused.
3. The packer: the packed mod holds every file byte for byte and runs in the game; a checkout made elsewhere gives the same digest.
4. **On a raw game folder** (no `WW2\Maps`, no Blitzkrieg) into which the launcher has installed: 20 starts, a skirmish with each army, Stonewall, a match between two copies, a campaign mission, and each of the 43 maps loaded once.
5. The launcher: tests for each source of the game's folder, first install, a protected folder, update with *Not now*, an update that cannot be installed, removal, another folder chosen, too little room; the states looked at as pictures; the
   end-to-end update test with a small payload.
6. The whole release set on the packed mod (the eleven hours; its scenes stand on a community map, so its folder has `WW2\Maps`), then the workflow's rehearsal, the release, the public download.

## 11. What this approval covers

Deleting what section 5 lists; moving the kit; uninstalling the launcher 1.0.0 here; taking the three paths out of the 238 unpushed commits; making the source public; renaming the two repositories and replacing the `main` of the public one; pushing;
publishing `maps-1`, and 1.1.0 after the tests; deleting the old private repository at the end.

## 12. Left to the builder

The form of the patch files; the launcher's words and layout within its present look; the order of the changelog's sections; which pictures go on the page; how the workflow's jobs hand files on; which scripts CI can run without the game. Copies of the
stock game's own data that the mod carries under its folders stay as they are; whether some are needless is a card for another session.
