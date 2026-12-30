# Hedgefire: identity, launcher and releases (design)

Status: draft for the owner's approval, 2026-11-14. Decisions marked **(owner)** were taken by the
project owner in conversation on 2026-11-14; decisions marked **(call)** are the designer's and may
be overridden. Everything else is left to the builder (section 15).

## 1. Intent

The owner wants to share this mod with friends as a product with its own identity, installed and
kept current by its own launcher. The long-term goal is to change the game's look and gameplay as
far as the engine allows, so the setup must make shipping frequent changes cheap and safe.

- The product is **Company of Heroes: Hedgefire**, made by **AlynGame**, the games branch of **AlynGo Ltd.**
  (<https://alyngo.com>). **(owner)**
- The owner's former personal handle, used until now as the mod's brand and identifier prefix, is
  retired and must disappear from everything: art, data, file names, identifiers, scripts, docs,
  releases and the published Git history. **(owner)**

## 2. Decisions

| Topic | Decision |
| --- | --- |
| Audience | Friends only, free **(owner)**. EULA section 4(iii) in the game's `Readme_English.txt` forbids commercial exploitation of the game or its parts, so the mod is never sold. |
| Base game | Every player runs Tales of Valor 2.602 (non-Steam), `RelicCOH.exe` FileVersion `2.602.0.199` **(owner)**. Steam builds are not supported. |
| Update hosting | GitHub Releases in a public repository of the `AlynGo-Org` organization **(owner)**. |
| Update policy | Optional: the launcher announces an update and the player chooses; Play stays available with the installed version **(owner)**. |
| Launcher stack | C# on .NET 10, Avalonia UI, Velopack for install and self-update **(owner)**. |
| Launcher layout | Artwork fills the window; a bottom bar holds version, status, Update, settings and Play (mockup in section 10.7) **(owner)**. |
| Launcher pictures | Four, one of them drawn at each start **(owner, 2026-12-26)**: one for each army, never the one of the start before. |
| Name | Company of Heroes: Hedgefire **(owner)**. The edition and identifier are `Hedgefire`. New data names use the prefix `hedgefire_`. |
| Visual theme | Cinematic war-film poster realism in daylight: large, realistic soldier portraits (American, British, German) over sunlit Normandy battlefields, natural colours with a warm grade, after the owner's earlier art **(owner)**. A first dusk set was rejected at the art checkpoint as too dark (2026-11-14). |
| Credits | Developer AlynGame; copyright line `© 2026 AlynGo Ltd. · alyngo.com` **(owner, wording call)**. |
| Intro | AlynGame logo, then the Hedgefire title, about 10 s with sound **(call, delegated by the owner)**. |
| GitHub layout | `AlynGo-Org/Hedgefire` private (source), `AlynGo-Org/Hedgefire-Releases` public (release files only) **(owner)**. |
| Git history | The current history is saved as a local backup bundle; `main` restarts from the cleaned tree, so the retired handle never goes online **(owner)**. |
| Commit identity | Commits are authored and committed as `AlynGame <noreply@alyngo.com>`; releases are uploaded with the owner's own GitHub account, whose login shows on the public release page **(owner)**. |
| Display title | Company of Heroes on the first line and Hedgefire on the second across the title artwork **(owner)**. |
| UI language | English, like the game; all strings in resources so a translation can be added later **(call)**. |
| First version | `1.0.0` **(call)**. |

## 3. Goals, non-goals, anti-goals

Goals:

1. A friend with the base game runs one `Setup.exe`, points the launcher at the game folder once,
   and presses Play.
2. When AlynGame publishes a release, every launcher sees it at its next start (or on a manual
   check) and offers it. Accepting downloads only what changed, installs it, and restarts the
   launcher.
3. Before every Play the mod files in the game folder are checked against the installed release
   and repaired if they differ, so friends who are on the same version always have identical files
   (required for LAN play).
4. Hedgefire identity everywhere players look: launcher, desktop shortcut, loading screens, main
   menu, icons, intro, mod name.
5. One command in `Hedgefire/Source` builds a release; publishing it needs the owner's go-ahead.

Non-goals: Steam builds; distributing the base game or any original game file; matchmaking; other
operating systems; code signing (friends accept the SmartScreen prompt once); a Persian UI for now.
LAN tunnelling was one until 2026-12-25, when the owner approved playing over RustDesk
([rustdesk-play.md](rustdesk-play.md)).

Anti-goals (failure even if everything else works):

- The launcher writes anything outside the mod's own files in the game folder (original
  executables, archives, stock descriptors, Blitzkrieg, Improved).
- An interrupted update or sync leaves a half-written file in place.
- A release ships unfinished content (the river crossing map) or test-only files.
- The retired handle, the Windows account name, a home path or the owner's e-mail appears in a
  tracked file, a release, a launcher binary or the published history.
- The launcher needs administrator rights for normal use or takes focus while tests run.

## 4. Constraints and facts

- The mod is loose files (as of 2026-11-14; a release holds archives since 2026-12-27, [release.md](release.md#the-archives)): 478 files, about 220 MB (RGT textures 110 MB, TGA 41 MB, RGD 47 MB, one
  23 MB map). It runs with `RelicCOH.exe -mod <Name> -dev`; Blitzkrieg ships a .NET launcher that
  uses `-mod Blitzkrieg -dev -nomovies` (precedent, `docs/blitzkrieg-architecture.md`).
- The game has no install registry key on the development PC (the install is not a retail one), so
  discovery cannot rely on the registry.
- `Start-Mod.cmd` (`scripts/launch-mod.py` with `scripts/branding.py`) rotates loading and menu
  artwork by copying one of three variants per surface into 25 alias paths before each launch, with
  no immediate repeat. Friends have no Python, so the launcher must do this itself.
- Intro movies (measured 2026-11-14): `Engine/Movies/*Intro.lua` each name a movie and an optional
  sound event (`ThqIntro`, `RelicIntro`, `NvidiaIntro`, `DivxIntro`, and `OptionalIntro`, which
  points to a 16 KB `optional.avi` with no sound). The movies are AVI files whose video FourCC is
  `DXGM`; `relic_intro.divx` also carries an embedded audio stream. The module lists movie folders
  in `[movies:common]` sections.
- ffmpeg is not installed. The .NET 10 SDK, Node, Python 3.14 and the GitHub CLI are.
- `Hedgefire/Source` keeps a single `main` branch (owner decision of 2026-11-07).
- AGENTS.md rules apply: originals stay intact, project text is English, every gameplay change
  passes an in-game harness case, and the harness may start the game windowed without input.

## 5. Architecture

```text
Hedgefire/Source (private repo AlynGo-Org/Hedgefire)
├─ mod/Hedgefire/ + Hedgefire*.module   mod source (renamed from the old mod name)
├─ launcher/                                  C# solution (section 10)
├─ scripts/release.py                         builds and (gated) publishes a release
└─ config/release.json                        what a release excludes, version rules

release.py ──► payload/ (mod files exactly as they sit in the game folder) + payload-manifest.json
           ──► dotnet publish launcher ──► vpk pack (full + delta) ──► vpk upload github
                                                                          │
AlynGo-Org/Hedgefire-Releases (public) ◄─────────────────────────────────┘
        │  Setup.exe, *-full.nupkg, *-delta.nupkg, releases.win.json
        ▼
Friend's PC: %LocalAppData%\AlynGame.Hedgefire (launcher + payload, Velopack-managed)
        │  sync by manifest on Play
        ▼
Game folder: Hedgefire\, the five Hedgefire*.module files and RelicCOH.exe (the player's file kept as RelicCOH.exe.original) ──► RelicCOH.exe -mod Hedgefire -dev
```

The mod payload travels inside the launcher's Velopack package, so the launcher version and the mod
version are one number, Velopack's deltas carry only changed files, and a single release command
covers both.

## 6. Identity and art

- **AlynGame mark.** An independent angular A/G emblem and custom AlynGame lettering in the
  game's weathered bone palette. The AlynGo mark serves as a reference for the open frame and
  A silhouette. The emblem and lettering combine into one lockup for the loading art and intro.
- **Game title and emblem.** The two-line title uses original lettering inspired by wartime
  field signs. The Windows icon shows a helmet over a hedgerow in a brass-trimmed badge. On
  the main menu the title lockup replaces the
  game's title logo **(owner)**: the mod overrides the seven stock logo textures
  (`branding.TITLE_LOGOS`, the four main-menu logos and two pause-menu ones) at their original
  sizes, so `scripts/patch-frontend.js` and its widget checks stay unchanged.
- **Art set.** The current masters and generation records live under `design/hedgefire/`.
  The loading and menu scenes derive from the approved campaign-map illustrations.

  | Asset | Use | Sizes |
  | --- | --- | --- |
  | Loading screens a, b, c | rotation, as today | 1067×600 and 1024×768 RGT, 2134×1200 TGA |
  | Main-menu backgrounds a, b, c | rotation, as today | 1067×600 and 1024×768 RGT |
  | Launcher backgrounds american, british, wehrmacht, panzer-elite | full window, one at each start | at least 2× the window size |
  | Company of Heroes and Hedgefire title | menu title, loading, launcher, intro end card | transparent PNG; menu title textures at the original sizes |
  | Helmet and hedgerow app icon | launcher, `Setup.exe`, shortcuts | ICO 16–256 px |

  The engine reserves the bottom of loading screens for its label, progress bar and legal text,
  and the menu keeps its widgets; the existing layout rules in `docs/branding-runtime-fix.md` and
  the export pipeline (`scripts/export-branding.py`) apply, except that the title layer now shows
  the two-line title.
- **Media metadata.** The house image server writes the calling machine's name into each PNG
  (a text chunk) and its JSON sidecar (`caller`). Importing a generated image into the project
  strips the PNG's ancillary text chunks and drops that field; video files are remuxed without
  metadata. The identity check (section 7) catches anything missed.
- The elite mortar's unit icons are gameplay art, not branding: they stay, under renamed files.

## 7. Rename and purge

- **Terms.** The forbidden terms live only in `.secrets/identity-terms.txt` (git-ignored,
  documented in `.secrets/README.md` without the values): the retired handle, the Windows account
  name, the owner's real name and its variants, the personal domain, the owner's e-mail
  addresses, the personal GitHub login, and the names of the owner's machines. A check script
  reads them and searches, case-insensitively and as bytes (so metadata inside PNG and AVI files
  counts): tracked file contents and paths, the author, committer and message of every commit and
  tag on `main`, the deployed mod, the release payload and the published launcher files. It runs
  in `manage.py check` and as a release precondition, and fails on any match. The owner's GitHub
  login on the public release page is the one accepted exception, because it is not in any file.
- **Renames.** The mod becomes `Hedgefire`: `Hedgefire.module` and the companions
  `HedgefireDLC1..3.module`, `HedgefireOps.module` (with `Parent = Hedgefire`); `Name`, `UIName`,
  `Description` (`Hedgefire by AlynGame. © 2026 AlynGo Ltd. · alyngo.com`), `ModFolder`,
  `LocFolder`, the UCS file, `mod/Hedgefire/`. Every data identifier
  with the old prefix takes `hedgefire_` (abilities, upgrades, slot items, entities, squads,
  weapons, SCAR files and functions, the texture folder used by the patched menu screen, the river
  map and its files, harness files). Scripts, configs, tests, docs and reports follow. The UCS
  file name is free: Blitzkrieg and Improved name theirs unlike their modules
  (`Blitzkrieg_SP.English.ucs`, `BacktoBasics.English.ucs`).
- **The unfinished river map** exists only in the deployed mod folder (WorldBuilder saves there),
  not in `mod/` or Git, and its files and internal references carry the old name. Renaming
  binary map files by hand is unsafe, so its files are moved to `local/backups/river-map/`
  (git-ignored) and the map's build plan records that, when map work resumes, the map is opened
  from there in WorldBuilder and saved as `8p_hedgefire_river_crossing`, which rewrites every file
  under the new name. It is excluded from releases until finished.
- **Deployment.** `manage.py deploy` moves the old deployed folder and descriptors into its backup
  (never deletes them) and installs `Hedgefire`. The desktop shortcut is replaced.
- **Removed from the tree:** the retired branding masters, prompts, review pages and the old mod
  icon. They survive only in the local history bundle.
- **Regression gate.** After the rename every runtime harness case passes again, the start-up
  check passes, and the unit, data and toolchain checks are green. The renamed module is
  engine-visible, so this is a gameplay change in the sense of AGENTS.md.
- **History.** After the purge commit: `git bundle create` of all refs to a backup file outside
  the tracked tree (git-ignored `local/backups/`), verify the bundle, then make `main` an orphan branch
  holding the clean tree, and prune the old objects from `.git`. Authorised by the owner on
  2026-11-14.
- **Outside the repository:** the WorldBuilder recent-file entries under
  `HKCU\SOFTWARE\THQ\Company of Heroes\World Builder` that hold the old map path are exported to
  the backup folder, then updated to the new path. Untracked runtime reports under
  `local/runs/` contain old screenshots; they are local only and are left for the owner to
  delete (bulk deletion needs the owner's go-ahead).

## 8. Intro

- Content (owner's choice of scenario, 2026-12-30): 15 s of the siege of a Norman town in six shots,
  from the AlynGame mark over black smoke and embers to the men and tanks that enter the church square
  under Company of Heroes above Hedgefire, in the colours of the menu, loading and launcher pictures.
  The shots are stills the owner approved, animated with sound by Happy Wan on Higgsfield, under a score
  of their own; the brands are composited from their PNGs. Shot list and how it was made: `docs/intro.md`.
- Precedent: neither Blitzkrieg nor Improved ships a movie folder (Blitzkrieg skips the stock
  intros with `-nomovies`). The stock modules list `WW2\Movies` before `Engine\Movies`, which
  suggests the first listed folder wins for a file both contain; that is what the probe below
  must confirm.
- Integration: the module lists its own `Hedgefire\Movies` folder before the
  stock movie folders; it overrides `OptionalIntro.lua` with the AlynGame intro and the four stock
  intro descriptors with a silent one-frame clip, which mirrors Blitzkrieg's choice to skip the
  stock intros. The intro is encoded as 1280×720 AVI, MPEG-4 ASP video with FourCC `DXGM`, audio
  embedded, with a portable ffmpeg added under `local/tools/` (git-ignored, checksum-verified).
- An in-game probe must show, through screenshots taken during start-up, that the AlynGame intro
  plays and the stock intros do not, and the start-up check must stay crash-free.
- Fallback if the engine refuses the override or the codec: launch with `-nomovies` (no stock
  intros) and keep the intro as a standalone video file; the owner is told.
- The engine plays the intro sound from its sound banks, as it does for the stock intros. The
  encoder settings, sound files and playback probes are in `docs/intro.md`.

## 9. Release content

A release contains exactly the files `manage.py deploy` installs for the mod (the mod folder and
its five descriptors), minus the exclusions in `config/release.json`. Since 2026-12-27 they lie in archives,
as Blitzkrieg's do ([release.md](release.md#the-archives)). Initial exclusions: the
river crossing map and its files (unfinished: 15 of 47 build steps open). Test-only files never
reach the mod folder (the harness writes its files only for a run). Features in `1.0.0`: sniper
population, elite mortar section, range and sight, garrison repair, camera zoom, the Hedgefire
art set and intro. Since 2026-12-01 the payload also carries Hedgefire's engine module,
`Hedgefire\HedgefireMod.dll`, which the five descriptors name in `DllName`
([`base-reinforcement.md`](base-reinforcement.md)); the stock `WW2Mod.dll` is never shipped or changed.
Since 2026-12-25 it carries `Hedgefire\HedgefireNet.dll` too, the link layer for playing over RustDesk
([`rustdesk-play.md`](rustdesk-play.md)).

## 10. Launcher

### 10.1 Install and self-update

- Velopack package id `AlynGame.Hedgefire`, title `Company of Heroes - Hedgefire`, authors `AlynGo Ltd.`, main
  executable `Hedgefire.exe`, the Hedgefire icon; per-user `Setup.exe` installs to
  `%LocalAppData%\AlynGame.Hedgefire` without elevation and creates Desktop and Start-menu
  shortcuts with that display title.
- Update source: the public releases repository. Many players in one region share an IP address
  behind carrier NAT, and GitHub's unauthenticated API allows 60 requests per hour per IP, so the
  launcher should read the feed from the plain download URL
  (`https://github.com/AlynGo-Org/Hedgefire-Releases/releases/latest/download/`) through
  Velopack's HTTP source rather than the GitHub API, if Velopack's documentation and a local test
  confirm that works with full and delta packages. Otherwise use the GitHub source.
- The launcher checks at start and on a manual "Check for updates". With an update available the
  bottom bar shows `Update 1.1.0 available` and an Update button; Play keeps working with the
  installed version. Update downloads with progress, applies, restarts the launcher, and syncs.
- Offline: everything except the update check works; the bar says the check failed.
- Removal: while Windows removes the launcher it puts the player's own `RelicCOH.exe` back, from the copy kept beside it (owner, 2026-12-27; `Core/Payload/ExecutableRestorer.cs`,
  from Velopack's uninstall hook, without a window). Only where Hedgefire's build (2.604.0.199) still stands in its place and the kept file is an accepted game build; a running game,
  a protected folder or a missing one stops nothing, and the log says what was found. The mod's own files stay.
- The settings and data folders go with the package's name (`Core/LauncherPaths.cs`), so that a test package never touches the player's.
- What's new: the release builder puts `release-notes.md` into the package; the launcher shows the
  installed version's notes, and the update's notes (from the feed) when one is offered.

### 10.2 Payload and sync

- The package holds `payload/` (mod files laid out as in the game folder) and
  `payload-manifest.json`: release version, required game version, and for each file its relative
  path, size and SHA-256. The manifest also lists the generated artwork alias paths, which are
  rewritten on every Play and are neither verified nor deleted.
- Sync runs before Play and after an update, only while the game is not running:
  1. Compare every manifest file with the game folder: size, then hash (a hash cache keyed by size
     and last-write time keeps repeat checks fast).
  2. Copy missing or different files through a temporary file in the same folder, then replace
     atomically. The progress follows the bytes written, also inside a file, for one archive is most
     of a release.
  3. Delete files inside `Hedgefire\` that are neither in the manifest nor generated aliases, and the
     folders that leaves empty.
  4. Never touch any other path. In the game root only the five descriptors and `RelicCOH.exe`,
     which carries Hedgefire's patch, are written. Before Hedgefire's build first replaces
     `RelicCOH.exe`, the player's file is kept as `RelicCOH.exe.original`: only an accepted game
     build (10.3) is kept, any other executable is left alone and the sync stops with its version,
     and a kept file is never written again.
- A marker file in `Hedgefire\` records that the launcher owns the folder. If the folder exists
  without the marker (first install over a hand-copied mod), the launcher asks once before taking
  it over.
- If the game folder is not writable, the launcher explains why and offers to retry elevated
  (relaunch itself with `runas` for the sync only).

### 10.3 Game discovery and validation

Use the saved folder; else check plausible locations (retail registry keys if present, common
install paths); else ask with a folder picker. Valid means `RelicCOH.exe` present, the game's own
build with FileVersion `2.602.0.199`, or `2.603.0.199` (the same build after the owner's
disconnect-timeout patch, `../_DisconnectTimeout`; AGENTS.md), and `RelicCoH.module` and
`WW2\Archives\WW2Data.sga` present. The build is read from `RelicCOH.exe.original` when that file
exists (the player's file, kept before Hedgefire's build, version 2.604.0.199, replaced
`RelicCOH.exe`), otherwise from `RelicCOH.exe`. A wrong version shows the version found and the official one, 2.602.0.199. Settings live in `%AppData%\AlynGame\Hedgefire\settings.json`
(outside the Velopack install folder, which updates replace).

### 10.4 Development PC

If the game folder contains `Hedgefire\Source\.git`, the launcher runs in developer mode: it never writes
to the game folder, shows `Developer install`, reports whether the deployed files match its own
payload manifest (`matches 1.0.0` or `differs: N files`). There Play has the kit prepare the mod
without a window (`python scripts\launch-mod.py --prepare-only`: a staged artwork update, the
artwork rotation and its check), shows the last line of its report as the error if it fails, and
otherwise starts `RelicCOH.exe -mod Hedgefire -dev` itself.
`manage.py deploy` stays the only writer on that PC. There the desktop shortcut opens a launcher
built from the kit's source (`scripts/create-desktop-shortcut.ps1`, owner's decision of 2026-11-27:
the game starts through the launcher); it carries no payload and cannot update itself.

Decided by the owner on 2026-12-07 and built the same day: Play starts the game itself, with no
console window, on the development PC too. Until then it ran `Start-Mod.cmd`, whose window the
owner saw before the game.

### 10.5 Artwork rotation and Play

- Port of the current rotation: independent choice of loading and menu variant, never the
  immediately previous one, all nine combinations reachable; copies the chosen variant files to
  the alias paths listed in the catalog and verifies their hashes; state kept with the settings.
- Play: refuse while `RelicCOH.exe` runs; otherwise sync (on the development PC, the kit's
  preparation, 10.4), rotate, start `RelicCOH.exe -mod Hedgefire -dev` (plus `-nomovies` only in
  the intro fallback) with the game folder as working directory, then close the launcher.
  `RelicCOH.exe` carries Hedgefire's patch ([game-options.md](game-options.md#the-executable)); the
  payload writes it after keeping the player's file (10.2), the manifest names it, and the launcher
  refuses a manifest that would write any other file in the game root besides the descriptors.

### 10.6 Errors and logs

Every failure becomes a visible state with a plain message and a retry or "Open log folder"
action; nothing is swallowed. Logs go to `%LocalAppData%\AlynGame\Hedgefire\logs`.

### 10.7 UI

One fixed-size, borderless window with its own title bar (drag, minimise, close), for example
1100×620:

```text
┌──────────────────────────────────────────────────────┐
│ HEDGEFIRE                                      _  x  │
│                                                      │
│              (Hedgefire artwork, whole window)       │
│                                                      │
│  What's new in 1.1.0                                 │
│  • ...                                               │
├──────────────────────────────────────────────────────┤
│ v1.1.0 · Update 1.2.0 available [Update]  ⚙ [ PLAY ] │
└──────────────────────────────────────────────────────┘
```

- States: checking, up to date, update available, downloading (progress), installing, syncing
  (progress), ready, game running, game not found, wrong game version, developer install,
  offline, error.
- What's new: the card grows with its notes down to the bottom bar, keeping the same 28 px as
  above it, and its list scrolls beyond that; eight one-line notes fit without scrolling. How long
  a note may be: `docs/release.md`, step 2.
- Settings view: game folder (change, open), check for updates, about (Hedgefire version,
  AlynGame, `© 2026 AlynGo Ltd. · alyngo.com`, the credits, the log folder).
- Credits view, since 2026-12-27, opened from the settings: the mod's own `Credits.txt`
  ([release.md](release.md#the-names)), and a link that opens the licences.
- Friends view, since 2026-12-25, opened by the button beside the gear: who plays over the internet
  tonight, whether each one's RustDesk tunnel is open, and the button that opens the closed ones
  ([rustdesk-play.md](rustdesk-play.md#the-launchers-friends-panel)). The friends live in
  `settings.json`; the launcher's parts change that file one at a time (`SettingsStore.Update`), so none
  writes over another's.
- Fonts are open-licensed and bundled with their licence files. Text keeps its contrast over the
  artwork through a dark scrim. Enter starts Play; keyboard focus is visible.

### 10.8 Solution layout and quality

`launcher/` holds `src/Hedgefire.Launcher` (Avalonia app, MVVM), `src/Hedgefire.Launcher.Core`
(discovery, validation, manifest, sync, rotation, update and process services; no UI dependency),
`tests/Hedgefire.Launcher.Core.Tests` (temporary-folder fixtures) and
`tests/Hedgefire.Launcher.UiTests` (Avalonia headless with Skia: each state rendered to a PNG for
review and snapshot checks, so no window or focus is needed). Nullable enabled, analyzers and
formatting enforced, per `~/.claude/docs/tooling/tooling-baseline.md`.

## 11. Release pipeline

`python scripts/release.py <version> --notes <file>`:

1. Preconditions: clean `main`; identity check clean; `manage.py check` ok; version greater than
   the last published one; notes present.
2. Build `payload/` from the deploy file set minus exclusions, pack its mod folder into archives, and write
   `payload-manifest.json`.
3. Launcher tests, `dotnet publish` (self-contained win-x64), payload and notes copied in.
4. `vpk download github` (previous release, for the delta), then `vpk pack`.
5. Local end-to-end check (section 13).
6. Gated: `vpk upload github --publish` to `AlynGo-Org/Hedgefire-Releases`, tag `v<version>`;
   tag and push the source commit to `AlynGo-Org/Hedgefire`. The token comes from `gh auth token`
   at run time into an environment variable; it is never written to disk or logs.

## 12. GitHub

- `AlynGo-Org/Hedgefire` (private): the `Hedgefire/Source` repository after the purge. The repository's
  local Git configuration sets `user.name = AlynGame` and `user.email = noreply@alyngo.com`
  before the orphan commit, so no commit on `main` carries a personal identity.
- `AlynGo-Org/Hedgefire-Releases` (public): a README (what Hedgefire is, that the base game must
  already be installed, how to install from the latest release, the SmartScreen note), releases
  only. The owner is an admin of `AlynGo-Org`; creating both repositories was approved on
  2026-11-14. Each push and each release upload still asks the owner first.

## 13. Verification

- Identity check clean across tracked files, paths, commit and tag metadata, the deployed mod,
  the payload, the launcher binaries and media metadata.
- Main menu: an in-game screenshot shows the Hedgefire wordmark where the title logo was, with
  every menu widget still in place.
- Rename: every runtime case, the start-up check, unit tests, data checks and the toolchain check
  pass on the renamed mod.
- Intro probe in game, as in section 8.
- Launcher core tests: discovery, validation (right, wrong, missing), manifest diff, sync (copy,
  replace, delete extras, atomic temp files, locked or read-only files), ownership marker,
  developer mode, rotation (no repeat, nine combinations), running-game guard.
- Launcher UI tests: every state rendered headless to PNG and reviewed.
- End to end, locally and without a window: pack two test versions under a test package id into a
  local feed, install the first silently, sync a fake game folder (a copy of `RelicCOH.exe` plus
  stub descriptors in a temporary directory), publish the second to the feed, then check that the
  update is found, applied as a delta, synced, and the folder matches the new manifest. Uninstall
  the test package afterwards.
- After the first upload: the feed and `Setup.exe` download over HTTPS from the public URL.
- LAN is still unverified; the first friends' session is its test, and the launcher's version
  display lets players compare before joining.

## 14. Owner checkpoints

1. Art drafts (launcher background, one loading screen, one menu background, the wordmark, the
   icon), before final art is made.
2. Final art set and the launcher's rendered states.
3. The intro video.
4. The first push of the cleaned source and the first release upload (both gated).

## 15. Left to the builder

Exact window size, colours, fonts and spacing within the theme; MVVM and package choices (latest
stable versions confirmed from current documentation); how release notes are rendered; test
frameworks; file names inside `launcher/`; the order of the work, as long as the rename's
regression gate passes before art and launcher work build on the new names.
