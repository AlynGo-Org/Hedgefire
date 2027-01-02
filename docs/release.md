# Releasing Hedgefire

The one installer is `Hedgefire-Setup.exe`. Velopack installs the launcher under the player's account. The payload and its manifest live in `current/payload`.
The launcher looks for Tales of Valor 2.602.0.199, asks when it needs a choice or write access, installs the mod and keeps the original game executable.
RustDesk is optional. Its pinned upstream installer runs only on request from Friends. Declining an update leaves Play available.
The development checkout is protected from takeover and removal. A folder under `local/play` is reserved for playing the released build.

The launcher checks the saved folder, Windows records, shortcuts and common installation folders.
Its last search on fixed drives is limited to four levels and 20 seconds. Folders marked
`release-game.json` are excluded from discovery. The installed 1.1.0 launcher library found
the development game as 2.602.0.199 without a saved folder and identified the checkout correctly.
For the development launcher's second Play button, the version and folder come from
`local/play/release-game.json`. Keep that copy separate from the source deployment.

### Base game and physical network check for 1.2.0

The English retail upgrade path through 2.501, 2.502, 2.600, 2.601 and 2.602 produced a signed
2.602.0.199 executable. Its hash differed from the earlier test installation. The regular launcher applied
the patch and a second sync found 132 current files. That edition asked for its original disc at startup.
The installer does not supply game media or change the game's activation requirements. A successful sync
alone cannot prove play. The launcher uses the retained `RelicCOH.exe.original` when it is present.

On 2027-01-02 both PCs used the same candidate installer and each PC's own working game files. On the second
PC an isolated local copy preserved the player's live game and the signed retail original. On Montherme,
two players and a Normal computer completed the weapon delivery case (P000014). Each game reported
11 successful checks and identical results through 54.375 game seconds. Both players bought rifles, each
got only their own delivery cue, and both machines reported one weapon handed to the computer and none
on the ground. Both processes exited normally without a synchronization error. Both RustDesk links came up
and the game chose direct LAN. This short test leaves a full game with the group and a remote-only route
to be checked separately.

An offline start or a declined update keeps the installed game available. An unsuccessful update
requires a retry by the player. The Friends page offers the included RustDesk installer on request.
Share the RustDesk configuration privately, then import it in RustDesk. Removing Hedgefire leaves
an independently installed RustDesk client under the player's control.

## Optional support panel

The coffee button appears in builds supplied with an approved receiving address. The development
build reads the ignored file `local/support/address.txt` at build time. Other builds can supply
the path of a private text file via the MSBuild property `HedgefireSupportAddressFile`. The file
contains only the public receiving address, which is readable in the distributed application.
An independent checkout or hosted build without that file has no button.
Never supply a private key or a seed phrase.

The GitHub release build reads the repository secret `HEDGEFIRE_SUPPORT_ADDRESS` only during
the packaging step. It writes the approved public address to the same temporary input location,
checks the launcher assembly and removes the file. The local draft check also compares the
installed launcher against the local input before making the release public.

The panel displays USDT on BNB Smart Chain (BEP-20). QRCoder generates the address-only QR locally
from the same text that the button copies on request. The launcher does not open a wallet, send
funds or contact a service. On 2026-12-31 the rendered test panel and the QR generated from the
installed development build's embedded resource were decoded independently. Both matched their inputs.
A missing resource, a malformed address or the zero address leaves the button hidden. The format
check does not verify ownership. `SupportTests` uses an example value and a simulated clipboard.

## Updating after missed releases

The public feed describes the latest version. A player can go straight to it in one update. The installed launcher
still checks automatically and a declined download leaves Play available. Free disk space is checked against the
full package because the launcher assembles it locally even when the network transfer is small.

- The hosted build writes `<full package>.parts.json` beside each current full package. `scripts/update_index.py` records
  the ZIP headers and directory, the compressed length and SHA-256 of each file, and the full package hash. It checks the
  full file against the feed. Keep this asset in the draft and public downloads. Earlier launchers ignore it.
- The launcher on the published GitHub feed can use Velopack's normal delta for the next consecutive patch.
  For a version gap or a major or minor change it requests the latest package directly. `IndexedWebSource`
  assembles it from the cached full package and exact HTTP ranges from the latest one. A matching compressed entry
  can be reused even under a different name. The client never extracts any paths from the index. It checks the result
  against the feed before handing the package to Velopack for normal validation, installation and restart.
- A missing cache, incompatible index, corrupt result or a host ignoring Range can require a full download.
  The window asks first and states the size. Cancel keeps the current game and offer. A headless invocation has
  no interactive consent for the full fallback on this feed. Folder and ordinary test feeds keep the native updater.
- The unit of reuse is a file in the release package. If a map archive or a large art archive changes, a direct
  update may need that entire compressed archive. There is no fixed 10 MB limit. A launcher already distributed
  without this code must first use its original updater to get a version containing it.

On 2026-12-30 a local HTTP server offered only the archived `0.0.3-e2e` release to the launcher's update service with
the `0.0.1-e2e` package cached. One check and download used 3,315,704 bytes of response bodies (feed, index and nine
ranges) for a 55,469,235-byte package. Its SHA-256 matched the original. A server ignoring ranges exercised cancellation
and an approved full download. The existing 1.1.0 full package yielded a 119,310-byte index for 375 entries. These
are local download checks. Installation and a live host still need the normal release proof.

## Making a release

On hosted Windows the temporary folder can use a short DOS name. Resolve the temporary
directory before comparing cleanup or packaging paths. A short name and its long spelling
refer to the same folder but compare as different path strings.

From `Hedgefire/Source` use the following commands in order.

1. `python scripts/release.py status` reads [the changelog](../CHANGELOG.md) and the results for the current payload. Fixes alone increment the patch number. New features
   and changes increment the minor number. The launcher and the game share one number. The release notes use one to eight highlights.
2. `python scripts/release.py prepare` needs a clean `main` or the matching `hotfix/<version>`, a successful deployment check and a clean identity scan. It tests and publishes the
   Windows launcher locally, builds a candidate, verifies the files and has the real launcher install into a fresh copy under `local/releases/<version>/raw`.
   Keep the previous candidate elsewhere when rebuilding. Existing test results stay available by digest.
3. `python scripts/release.py test` runs the outstanding tests. See [the tests](#the-tests) below.
4. `python scripts/release.py publish` checks the payload again and requires the complete test evidence. The GitHub repository must have been migrated and verified before the first tag.
   A crash, failed start, unplayable map, network desynchronization, or failed upgrade or removal stops the release. Investigate every other failure, link the card and state the
   limitation in the release notes. Do not mark an unrun test as passed.

The low-level `VERSION --notes FILE` and `VERSION --payload-only` forms build artifacts for local experiments. They cannot upload anything.
The setup, full package and any delta must each fit below 2 GiB. Keep game executables and the engine DLL out of Git and out of the setup. The only program changes
in the payload are the two JSON patches in `patches/`. The launcher verifies the inputs and expected outputs and refuses a foreign build.

## The tests

The explicit commands are in [release-set.json](../tests/runtime/release-set.json). The 86 entries in [maps.json](../config/maps.json) add one load test apiece.
Use `--only "map_loads --map 6p_gazala_rr"` for a single case or repeat the option. The default is one game at a time. `--slots 2` and `--slots 3` give each its own
game, profile and ports. Network tests run alone. The stock game folders omit WW2/Maps and WW2/Data. Only tests explicitly marked `community_maps` use the additional files.
Never start a second copy alongside a player's game.

Each completed case is saved atomically to `tests.json`. A regular failure gets one retry. The twenty-start check records the whole first batch, including any crash.
For LAN runs the publication check reads both attempts' full reports. An interrupted match, crash reporter or a failed sync check
on either peer blocks publication even if the second run completes. Keep the original reports and both logs when diagnosing a device reset.
Resume with the same command or request `--retry-failed` to repeat failed cases. A different digest invalidates the results. Only a documented comparison of the changed files
and original logs can justify retaining an unaffected pass. An entry for the [campaign check](runtime-testing.md#campaign-check) in `campaign.json` in the same folder needs its real `run_id`,
`payload_digest` and `passed` result. A menu screenshot is insufficient.

An identified map warning stays a failed check in the results. After reviewing the log and picture, record the exact test line in `reviewed.json` under `issues`,
with the current `payload_digest` at the top level. Each entry needs the matching `run_id`, a tracked `card` and a short player-facing `note`. The two known cases
are missing scenery or models (TASK-13) and a slow AI opening on Tali-Ihantala (TASK-14). The tool verifies a clean exit, the map name and the successful base,
point and script checks before adding those notes to the draft. A crash or failure to load cannot use this route. The latest end-to-end report must also include
the update, fallback and removal checks and must be newer than the launcher sources.

For a nonfatal `ai_orders` failure inspect both completed runs and track each defect on the board.
The same review applies to the Tank Hunter AI call-in (TASK-18), two Wehrmacht Pak emplacements
(TASK-19), British AI purchases under combined restrictions (TASK-20), the US sniper's sight
(TASK-21), the timing of the computer ally on Urban Battle (TASK-22), the US AI defence list
(TASK-23), British rally orders (TASK-24), garrison sight (TASK-25) and rank-five sight (TASK-26).
Only the named assertions in those exact cases qualify.
The same ledger entry needs `first_id`, `first_failures` and `failures` in addition to the current
run ID, card numbers and public note. These lists must match the assertion lines in the saved game
logs exactly. Both games must finish normally with clean script and art checks. The results stay
failed. A timeout of the process, crash, incomplete run or network failure still stops publication.

The Stonewall end screen stops the simulation. The runner records whether it closed the test process
after the case's eight-second wait. Only this recorded stop with three successful ending checks can
explain exit code 1. The draft's Angoville skirmish requires exit code zero in the original game log,
including when its last assertion passed before a graphics failure.

The publisher downloads the draft and compares every file against GitHub's SHA-256 values.
The package checksums in the update feed must match too. After the skirmish it hashes the
local files again and requests the draft's current names and hashes from GitHub. Any change
stops publication. A separate public download then verifies the files that players receive.

### Results for 1.1.0

The [public installer](https://github.com/AlynGo-Org/Hedgefire/releases/download/v1.1.0/Hedgefire-Setup.exe) is 1,685,376,232 bytes.
Its SHA-256 is `235204ec11760304415a8556821fac5ad9b808ac4bf364335e1e0e734c2cb493`.
The 1,677,713,640-byte full package embedded in it is byte-for-byte identical to the separate full update.
The early local candidate has a different installer hash. Use the public file above for distribution.

The local candidate has digest `d5ee1f8436b9f4a2b3d8ecf30c2e72cab5ce44c8b12488ad34bbfc29a3954dbc`.
All 429 cases have results. 418 passed and 11 finished with the reviewed gameplay failures above.
142 results retain evidence from an earlier payload after comparing the affected files.
The test command reports the failures even when the status command says the next step is publication.
The game started 20 times and loaded all 86 maps. Four stock skirmishes, the opening engagement
in Villers-Bocage and the six network cases passed. The network cases used two copies on one PC.
Several simultaneous runs reported DXGI device removal. The affected cases were repeated
one at a time without this error. Keep their earlier logs when investigating parallel testing.

The [manual rehearsal](https://github.com/AlynGo-Org/Hedgefire/actions/runs/52402872309) and the
[tag checks](https://github.com/AlynGo-Org/Hedgefire/actions/runs/52404332806) passed.
The [tag build](https://github.com/AlynGo-Org/Hedgefire/actions/runs/52404332775) reproduced the payload. Its Windows exercise failed
three times during immediate removal of the optional RustDesk client. On the second attempt the service reappeared within 15 seconds.
The original tag, the release files and the notes were retained. TASK-27 strengthened the Windows checks.
The [standalone test](https://github.com/AlynGo-Org/Hedgefire/actions/runs/52408422758) and the
[archived installer test](https://github.com/AlynGo-Org/Hedgefire/actions/runs/52408442156) both passed.
The latter verified the original tag and artifact digests, captured the installed launcher, observed sustained service removal
and checked that Hedgefire uninstalled. A separate job compared all four hashes before it created the draft.

The installer test changed after the tag. The normal publisher requires HEAD at the tag, so publication resumed locally at the draft
step after checking both commits, the hosted runs, the release evidence, the source and the destination again.
The draft installed 130 files and made both patched programs from a raw game. Run `20261228T235713Z-smoke`
on Angoville lasted 86.3 seconds and exited with code 0. The draft hashes still matched after the game.
The 1.0.0 and 1.0.1 launchers each offered 1.1.0 through the former release address. Both feed addresses returned
the same file without authentication. The published installer responded to range requests through both the versioned and latest links.

The public download of the installer, full and delta packages and update feed matched all four draft SHA-256 values.
The installed launcher prepared `local/play` with 130 files and two locally patched programs. Its development
release selector identified that folder as 1.1.0. The private predecessor was removed only after verifying the
complete bundle, its original main and both tags, and checking the public release. The migration plan and
design remain in the source tag under `docs/plans`.

### Results for 1.1.1

A hotfix from the tag `v1.1.0` with one change of play: a computer's shop weapon is handed over on every machine of a network match
([the cause](weapon-production.md#8-the-ai), TASK-28.16). Everyone in a match needs it, for the scripts are part of the fingerprint.

The [public installer](https://github.com/AlynGo-Org/Hedgefire/releases/download/v1.1.1/Hedgefire-Setup.exe) is 1,685,375,877 bytes, SHA-256
`9f0d8f95e268306a5d6ca3da988dda6ba4afc7ca3ac025c35ba8a96ae9794a40`. The update from 1.1.0 is 491,100 bytes.

The payload has digest `d7d3c97017e84fc91db305290ef600b3f3cc886133e54c9a3cf945a8d529a1e0`. Compared file by file with the published 1.1.0, only
`scar/hedgefire_weapon_production.scar` in `HFData.sga` differs. So 397 passes and the 11 reviewed failures of 1.1.0 were kept, and the 21 cases which the
change can reach ran on the new payload and passed: the six of the network, the nine of the shops' weapons and six openings. The match that shows the fault is not in
the set of 1.1.0: two copies with a computer player (`--lan plain --weapon-delivery`) fell out of step on 1.1.0 (`20261231T191145Z`) and stayed equal on the packed
1.1.1 (`20261231T203432Z`). It belongs to the set of the next release. The installer test `e2e-20261231T220159Z` passed all 25 checks.

The [tag build](https://github.com/AlynGo-Org/Hedgefire/actions/runs/53052790709) reproduced the payload and passed at the first try, with the check of the optional client from TASK-27.
The draft was installed and played on Angoville (`20261231T232422Z-smoke`, exit code 0). The four public files matched the draft. The installed 1.1.0 launcher is offered 1.1.1.

The first `publish` stopped before the tag: a friend's name from the launcher's settings lies inside a plain word of the code. The push check now counts such a name as a word of its own
([development.md](development.md#the-everyday-work)).

### Checks for 1.2.0

The candidate built from `b117ed2b` has payload digest
`d8e7a685975acb37026ac5176dc83df266274ab85d6aae18c00e116ee5536aa7`.
The launcher synced 130 files and built both programs from the stock game. The two patches
produced the same programs as the development install. The intro matched the source film.

On separate raw games, the matching previous launchers installed the payloads of 1.1.0 and
1.1.1, both checked against their tags. In each upgrade the candidate copied seven files,
rebuilt two programs and kept 123 files. All 132 hashes matched. A damaged archive caused
one repair, and a second sync changed nothing. Removal restored the original executable
and left the test save in place. The independent small installer test
`e2e-20270101T134902Z` passed 25 checks, including a delta and a missing-delta fallback.

In `20270101T135636Z-campaign` the Tiger moved twice on command at Villers-Bocage.
Stop Vehicle Convoy was active, the convoy count went from 13 to 12, and the script
and AI logs were clean. This covers the opening engagement only.

### The digest

The payload digest covers the sorted lower-case path and SHA-256 of every installed file and launcher extra. The local verification reads every file again and rejects
missing, additional and changed files. `python scripts/content.py check` verifies the 111 separately stored inputs for the imported maps and Stonewall. A fresh checkout
uses `python scripts/content.py fetch` once the corresponding maps release is available.

## The archives

Since 2026-12-27 a release holds the mod as Blitzkrieg holds its own (the owner's decision): attributes, art, sounds and the rest in archives by kind, one archive for each map, and a few loose files
over them. The development copy stays loose, for a changed file must be playable at once. `scripts/archives.py` packs the payload folder; what goes where is `archives` in `config/release.json`:

| In the package | Holds | Blitzkrieg's counterpart |
| --- | --- | --- |
| `Hedgefire\Archives\HFAttrib.sga` | everything under `DataAttrib` | `BKAttrib` |
| `HFArt.sga`, `HFSound.sga` | `Data\art`, `Data\sound` | `BKArt`, `BKSound` |
| `HFData.sga` | the rest of `Data`: scripts, the computer's plans, the task bar, the camera | `BKData` |
| `Maps\<map>.sga` | one Stonewall or imported skirmish map | `Maps\<map>.sga` |
| loose | the texts, the films, the libraries, `Ops`, the pictures the launcher chooses from and, once it has, those it chose | `Data`, `DataAttrib`, `Locale` |

- **Kept alike.** Both forms come from one source: the payload is what `manage.py deploy` installs. Every archive is read back by the kit's own reader (`scripts/sga.py`) and must hold every file of its kind byte for byte
  and no other, or there is no release. A file that no kind takes stops it too. The module file's archives are named behind their loose folder, which has the first word, as in `Blitzkrieg.module`.
- **Built with [sga.py](../scripts/sga.py)**. Packing needs no game installation. Imported maps are kept as individual archives. Gazala RR originally lacked its overview files.
  Its four previews come from the supplied Gazala variant with identical terrain. The import checks the terrain before adding them. The Gazala scenario itself is unchanged.
  The [map import notes](map-making.md#maps-by-others) list the scenery substitutions on other maps.
- **The same files make the same archive**, bit for bit: every file goes in with one fixed time, 2026-01-01. So an update carries only the archives that changed: on the test releases of 2026-12-27 the whole package is
  608 MB and its installer 616 MB, and the update to a release with one changed script is 242 KB. From 1.0.1 it is the whole package. The time must lie after the stock files' own, the last of which is of 2011-04:
  an older one leaves houses their stock health ([crashes](runtime-testing.md#overrides-of-buildings-with-panel-data-2026-11-09-to-2026-11-12)).
- **From 1.0.1**, a release of loose files, the launcher's sync removes the old files and the folders they leave empty, and writes the archives.
- **In the game**: a release runs in a game folder of its own, in which there is nothing but the stock game and it ([the packed form](runtime-testing.md#the-packed-form)).

## The names

`mod/Hedgefire/Credits.txt` names everyone whose work is in the mod: Relic, the Blitzkrieg team as its own page lists it (`Blitzkrieg_license.rtf`, including the credits for maps),
the makers of the four Stonewall maps, and the fonts and packages of the launcher. It is the only copy: the mod folder carries it, and the launcher holds the same file and shows it (Settings, Credits). Groups stand between
empty lines, each under its heading. A copy of somebody's work that comes into the mod brings their name into this file with it.

The four community Stonewall descriptions also name their makers or the collection of origin. Central Island came from Britain Ops and its individual maker is unknown.
Attribution does not establish permission. A [draft request](permission-request.md) is available for the project owner. It has not been sent.

## Hosted build

- The manual [optional installer check](../.github/workflows/prerequisite.yml) runs the pinned
  setup alone on a clean Windows runner. Confirm both the executable and the service before
  testing removal. The regular rehearsal repeats this with the file inside Hedgefire.

- The [push checks](../.github/workflows/ci.yml) parse the scripts and configuration, run the game-independent tests and build and test the launcher.
- The [release workflow](../.github/workflows/release.yml) accepts a local payload digest for a manual rehearsal. A rehearsal cannot make a release. A tag must match the
  tested version and SHA-256 in `config/release.json`. Both build from a fresh checkout with the map files verified against `config/content.json`.
- A second disposable Windows runner installs the setup, checks every payload file, captures the launcher, exercises the optional prerequisite and uninstalls. Only the draft
  job has write access. Local identity terms stay off the runner. The outgoing objects and the downloaded installation are checked on the development PC.
- On the disposable runner, [RustDesk 1.5.5 for Windows](https://github.com/rustdesk/rustdesk/blob/1.5.5/src/platform/windows.rs#L1780-L1871)
  runs a cleanup script which can terminate its own caller. The check waits for a running service
  for 15 seconds before calling the uninstaller. After exit 0 or 1, it requires both the executable
  and the service to stay absent for 21 seconds. A single missing service can be transient.
  Any other exit status or either remaining component fails the rehearsal.
- Publication needs a public destination at the expected address. The local tool waits for the workflow, checks the draft files against their SHA-256 values, installs the setup,
  runs a stock-map skirmish and compares the files again. The release stays a draft on failure. After publication the tool downloads and compares the public files and prepares `local/play`.

The local draft installer uses the player's shortcut names even with `--installto`. Before running it,
`scripts/draft_shortcuts.py` saves the existing Desktop and Start Menu Programs links under
`draft-link-backup` beside the test installation. It verifies the link targets and restores the
original bytes immediately after setup, including on an exception or an interrupt. A newly created
link is removed only if it still targets the draft. An unrelated edit is preserved and stops publication.
If a hard shutdown leaves the backup behind, inspect it before another rehearsal. Entry 0 is the
Desktop, entry 1 the Programs folder. An `.absent` marker means there was no link at that location.

The same installer registers its own uninstaller in Windows Settings even for a custom path.
`scripts/draft_registration.py` saves the current user's Hedgefire entry and its value types in
`draft-registration-backup.json` beside the draft. It restores only a registration whose install
folder, icon and both uninstall commands point to that test install. With no original entry, it
removes only the new draft entry. Unrelated changes stop publication and leave the backup for
inspection. The backup is private and a previous backup blocks another run. Compare it with the
installed launcher before recovering from a hard shutdown.

The disposable hosted runner and the local E2E package use separate paths. E2E disables shortcuts.

The release rehearsal runs on GitHub. Keep the two original repository bundles under `local/backups/history`.
The former public download address redirects to the unified repository. Leave that address free for older launchers.

## Other languages

For an English install, use **Play** to start a match. The headless `sync` command verifies and installs
the payload. The separate pre-play call to `ArtworkRotation.Apply` prepares 25 artwork aliases and builds
`Hedgefire/Locale/EnglishBase/RelicCoH.English.ucs` from the player's English file. A direct executable
start between sync and preparation can display numeric “No Range” placeholders. On the fresh English
2.602.0.199 installation, the generated file matched the campaign test copy and the original disc prompt
displayed its English text after preparation. The original locale file remained unchanged.

The mod's texts are English. A game installed in another language shows them rather than "No Range" (the module file's `[locale:...]` sections, each with `Hedgefire\Locale\English` first, as Blitzkrieg does for the
languages it lacks; `manage.py check` looks at every one). The launcher builds its overlay of the game's English texts, with the mod's title, only where there are English ones; in another language the game's own titles
stay. Between 2026-11-22 and 2026-12-27 it needed that file and could not have started such a game; no release has that defect. Seen in a game folder whose English files bear German names
(`release_game.py --language German`, case `mod_texts`).

On the 1.2.0 candidate, `mod_texts` checks the first mod entry, Rapid Shots (19025358),
the final Stonewall rank description (19025370) and the game's own campaign label (1080).
Run `20270102T051226Z` resolved all four in the installed game.

## Releases

| Version | Published (UTC) | Source tag | Checks after upload |
| --- | --- | --- | --- |
| 1.0.0 | 2026-11-14 20:04 | `v1.0.0` (`07ff62f`) | The feed, `Setup.exe` and the full package were downloaded from `releases/latest/download/` (HTTP 200) and matched the packed files byte for byte; the identity check over them was clean; the public `Setup.exe` was installed silently, `--headless check` against the live feed reported 1.0.0 with no update offered, and it uninstalled cleanly. |
| 1.0.1 | 2026-11-21 21:46 | `v1.0.1` (`ce6ade9`) | `Setup.exe` and the 4.8 MB delta from `releases/latest/download/` (HTTP 200) matched the packed files byte for byte. The public `releases.win.json` lists the same two 1.0.1 entries as the local feed, which also keeps 1.0.0. The identity check over the downloads was clean. The installed 1.0.0 launcher's `--headless check` against the live feed offered 1.0.1. |
| 1.1.0 | 2026-12-28 23:58 | [`v1.1.0`](https://github.com/AlynGo-Org/Hedgefire/releases/tag/v1.1.0) (`4ff9eb9d`) | [All four downloads matched](#results-for-110). The raw game ran and both earlier launchers offered the update. |
| 1.1.1 | 2026-12-31 23:26 | [`v1.1.1`](https://github.com/AlynGo-Org/Hedgefire/releases/tag/v1.1.1) (`0568ff50`, branch `hotfix/1.1.1`) | [All four downloads matched](#results-for-111). The raw game ran and the 1.1.0 launcher offered the update. |

## Historical comparison before preparation (2026-12-27)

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

`python tests/scripts/run.py release` checks the release steps in temporary folders without publishing.

`python .\tests\scripts\release_e2e.py` checks the whole update path on this PC, without a window.
The small test payload uses the actual patch files and the test launcher has its own identity and settings. The test packs three test releases
(`0.0.1-e2e` to `0.0.3-e2e`, package id `AlynGame.Hedgefire.E2E`) into a local feed and serves
only the newest release's files over a local HTTP server, as GitHub's `releases/latest/download/`
does. It then:

- installs the first release silently;
- drives the installed launcher headless through a sync into a fake game folder that holds the published 1.0.1, a
  release of loose files, as its launcher left it: afterwards the folder holds the new release and nothing else;
- updates with a delta, and checks the sync;
- updates from two versions behind, which must fall back to the full package;
- uninstalls, after which the game's own executable is back.

The result goes to `local/releases/e2e-<stamp>/result.json`, with the files of the test feed. The small test run on 2026-12-27 passed all 25 checks. The first run,
`e2e-20261114T191717Z`, passed all 21 checks, the one of the archives, `e2e-20261227T023638Z`, all 24, in 14 minutes. With the intermediate delta missing (404), Velopack fetched the newest full
package.

These options exist for that test: `--feed-dir DIR` packs into a local feed folder instead of
downloading from GitHub, `--feed-url URL` writes that feed into the packed `launcher-config.json`,
and `--package-id ID` packs under another id.
