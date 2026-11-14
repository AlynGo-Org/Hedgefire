# Hedgefire Build Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: use `running-a-plan` (the user's rule; never
> `superpowers:subagent-driven-development` or `superpowers:executing-plans`). Steps use checkbox
> (`- [ ]`) syntax for tracking.

**Goal:** Ship the mod as Hedgefire (AlynGame, AlynGo Ltd.) with new art and intro, installed and
kept current on friends' PCs by a self-updating Avalonia launcher fed from GitHub Releases.

**Architecture:** Rename the mod and purge the retired handle, regenerate the data and prove it in
game; produce the art set and intro on the house servers; build a launcher (a UI-free Core library
plus an Avalonia app) whose Velopack package carries the mod payload and syncs it into the game
folder by manifest; a release script packs it and, when the owner agrees, uploads it.

**Tech Stack:** Python 3.14 and Node 24 (kit scripts); CoH 2.602 data (RGD, RGT, SCAR); C# on
.NET 10, Avalonia, CommunityToolkit.Mvvm, Velopack and `vpk`, Serilog, xUnit, Avalonia.Headless
with Skia; portable ffmpeg and resvg; the house image and video servers.

**Spec:** `docs/hedgefire-design.md` (approved by the owner on 2026-11-14).

## Execution protocol

The run stops only at these points (global rules section 9):

| Checkpoint | After | Owner decides |
| --- | --- | --- |
| CP1 | Task 5 | which art drafts become finals |
| CP2 | Task 6 | final art, from in-game screenshots of the menu and a loading screen |
| CP3 | Task 15 | the intro video and the launcher's rendered states |
| CP4 | Task 18, step 3 | the first push of the source and the first release upload (gated) |

Already authorised on 2026-11-14 and not checkpoints: creating the two `AlynGo-Org`
repositories, re-rooting `main` after a verified bundle backup, the registry and desktop-shortcut
cleanup. Never done without a fresh go-ahead: deleting untracked runtime reports, any further
push or upload, starting WorldBuilder or any window other than the harness's game. Rulings made
during the run go to the **Rulings** list at the end of this file.

## Global Constraints

- Base game `RelicCOH.exe` FileVersion `2.602.0.199`; launch `RelicCOH.exe -mod Hedgefire -dev`.
- Mod id `Hedgefire`; data prefix `hedgefire_`; UI name `Hedgefire`; developer `AlynGame`;
  copyright `© 2026 AlynGo Ltd. · alyngo.com`.
- Velopack package id `AlynGame.Hedgefire`, title `Hedgefire`, authors `AlynGo Ltd.`, main
  executable `Hedgefire.exe`, channel `win`.
- Repositories `AlynGo-Org/Hedgefire` (private) and `AlynGo-Org/Hedgefire-Releases` (public).
- Git: single `main`; repo-local identity `AlynGame <noreply@alyngo.com>`.
- Forbidden terms exist only in `.secrets/identity-terms.txt`; never print a term, only its index.
- Launcher paths: settings `%AppData%\AlynGame\Hedgefire\`, logs
  `%LocalAppData%\AlynGame\Hedgefire\logs\`, payload `<app dir>\payload\`.
- The launcher writes in the game folder only under `Hedgefire\` and the five `Hedgefire*.module`
  files; never in developer mode.
- Window 1100×620 logical pixels, borderless, fixed size; all UI strings in `Strings.resx`
  (English).
- Every package version is the latest stable one confirmed from NuGet or the vendor's docs on the
  day it is added.
- AGENTS.md: originals intact; project text English; gameplay changes pass a harness case; the
  harness may start the game windowed without input.

## Review Focus

1. A game folder path with spaces and non-ASCII letters must sync and launch correctly
   (Task 10 test `Sync_WorksUnderPathWithSpacesAndPersianLetters`, Task 12 test
   `BuildArguments_QuotesNothingAndKeepsOrder`).
2. A target file locked by another process during sync must fail cleanly, leave the old file
   intact and no temporary file behind (Task 10 test `Apply_LockedTarget_FailsWithoutPartialFile`).
3. A temporary file left by an interrupted run must be removed on the next run and never count as
   valid (Task 10 test `Plan_RemovesStaleTemporaryFiles`).
4. A wrong folder pick (a subfolder, the dev mod folder, a Steam build) must explain what is wrong
   (Task 9 tests `Validate_Subfolder_IsNotFoundWithHint`, `Validate_WrongVersion_ReportsFoundVersion`).
5. Play while an update is offered must start the installed version without downloading, and no
   update may apply while the game runs (Task 14 tests `Play_WithUpdateOffered_LaunchesInstalled`,
   `Update_WhileGameRunning_IsRefused`).

---

## Phase 1: identity guard and rename

### Task 1: Git identity, forbidden terms and the identity check

**Files:**
- Modify: `.gitignore` (add `/.secrets/`, `/launcher/**/bin/`, `/launcher/**/obj/`,
  `/launcher/artifacts/`, `/releases/`)
- Create: `.secrets/README.md` (describes `identity-terms.txt`: one term per line, `#` comments,
  purpose, used by `scripts/check-identity.py`; no values)
- Create: `.secrets/identity-terms.txt` (the terms of design section 7)
- Create: `scripts/check-identity.py`
- Test: `scripts/test-check-identity.py`

**Interfaces:**
- Produces: `load_terms(path: Path) -> list[str]`; `patterns(terms) -> list[tuple[int, bytes]]`
  (each term lower-cased as ASCII and as UTF-16LE, tagged with its index);
  `scan_bytes(data: bytes, pats) -> set[int]`; `scan_tree(root: Path, files) -> list[Finding]`
  with `Finding(where: str, path: str, term: int)` and `where` in `content|path|git`;
  `scan_git(repo: Path, pats) -> list[Finding]` (author, committer and message of every commit and
  tag reachable from `main`). CLI: `python scripts/check-identity.py [--tracked] [--git]
  [--deployed] [--dir PATH ...]`, prints `where path term#N`, exit 1 on any finding.

- [x] **Step 1:** Set the identity: `git config user.name AlynGame` and
  `git config user.email noreply@alyngo.com` in `_Modding`.
- [x] **Step 2: Write the failing tests** in `test-check-identity.py` (temporary directories, a
  terms file with two made-up terms): `test_finds_term_case_insensitively`,
  `test_finds_term_in_utf16le_text`, `test_finds_term_in_png_text_chunk` (Pillow `PngInfo`),
  `test_finds_term_in_file_name`, `test_finds_term_in_commit_author_and_message` (temporary Git
  repository), `test_output_never_contains_the_term`, `test_missing_terms_file_is_an_error`.
- [x] **Step 3:** Run `python -m unittest test-check-identity` from `scripts`; expect failures
  (module missing).
- [x] **Step 4:** Implement `scripts/check-identity.py` (reads whole files as bytes, lower-cases
  them, searches every pattern; skips nothing inside the scanned roots).
- [x] **Step 5:** Run the tests; expect all to pass.
- [x] **Step 6:** Run `python scripts/check-identity.py --tracked --deployed`; expect exit 1 and
  record only the finding count (the purge in Tasks 2, 3 and 7 brings it to zero).
- [x] **Step 7:** Commit `.gitignore`, the script and its test.

### Task 2: Rename the mod and its data identifiers

**Files:** `workspace/ValorCustom/` → `workspace/Hedgefire/`; `workspace/ValorCustom*.module` →
`workspace/Hedgefire*.module`; every file whose name holds the old prefix; `scripts/*.py`,
`scripts/*.js`, `scripts/lib/*.js`, `scripts/templates/*`, `config/*.json`, `tests/runtime/**`.

Name mapping (case variants included):

| Old | New |
| --- | --- |
| `ValorCustom` (folder, module, `Name`, paths, profile folder) | `Hedgefire` |
| `Valor Custom` (`UIName`) | `Hedgefire` |
| `ValorCustomDLC1..3`, `ValorCustomOps` | `HedgefireDLC1..3`, `HedgefireOps` |
| `SpeechManagerValorCustom.cache` | `SpeechManagerHedgefire.cache` |
| `ValorCustom.ucs` | `Hedgefire.ucs` |
| old handle prefix `<old>_` in data, SCAR, harness and file names | `hedgefire_` |
| texture folder `art/ui/textures/<old>/` | `art/ui/textures/hedgefire/` |
| `unit_<old>_elite_mortar*` | `unit_hedgefire_elite_mortar*` |
| harness `<old>_launch.lua`, `<old>_runtime` | `hedgefire_launch.lua`, `hedgefire_runtime` |
| branding catalog `"brand"` | `"Hedgefire"` (and `branding.load_catalog` checks it) |
| `Description` | `Hedgefire by AlynGame. © 2026 AlynGo Ltd. · alyngo.com` |

- [x] **Step 1:** `python scripts/manage.py snapshot`.
- [x] **Step 2:** Move every file of the unfinished river map from the deployed
  `..\ValorCustom\Data\scenarios\mp\` to `backups/river-map/` (move, not delete), and add a
  "Resuming after the rename" note to `docs/plans/2026-11-09-river-map-build.md`: open the map
  from there in WorldBuilder and save it as `8p_hedgefire_river_crossing`. Update the map's name
  in `scripts/river_map.py`, `scripts/test-river-map.py` and `design/maps/` per the mapping.
- [x] **Step 3:** `git mv` the workspace folder, the five descriptors and every file named with
  the old prefix; edit descriptor contents per the mapping (companions get `Parent = Hedgefire`).
- [x] **Step 4:** Replace every text occurrence per the mapping in scripts, configs, templates and
  harness files (`git grep -i` for both old names afterwards returns nothing outside `docs/`,
  `design/`, `reports/` and the old branding masters, which Tasks 3 and 7 handle).
- [x] **Step 5:** Regenerate the data with each feature builder in write mode, then run each in
  check mode (commands in each feature's doc: garrison repair, elite mortar and its icon export,
  sniper population, range and sight, camera zoom, frontend patch).
- [x] **Step 6:** `python scripts/manage.py deploy`; expect the old deployed folder and
  descriptors moved into the deployment backup and `Hedgefire` installed; then
  `python scripts/manage.py check` → ok.
- [x] **Step 7:** Unit and data checks: `python -m unittest discover -s scripts -p "test-*.py"`,
  `node scripts/verify-toolchain.js` (5268/5268), `node scripts/verify-elite-mortar.js`.
- [x] **Step 8:** In game: `garrison_repair` (46), `garrison_repair_house` (30),
  `garrison_repair_armies` with `--race axis` (52), `--race axis_panzer_elite` (54),
  `--race allies_commonwealth` (18), `ui_garrison_repair` (14), `smoke`, and the 20-start check
  of `docs/runtime-testing.md`; every count equals revision 11's and no start crashes.
- [x] **Step 9:** Commit ("Rename the mod to Hedgefire and its identifiers to hedgefire_").

### Task 3: Rename in docs, reports and around the PC

**Files:** `README.md`, `docs/**`, `reports/*.json`, `scripts/create-desktop-shortcut.ps1`,
`design/elite-mortar-icon-v3/generation.json`, `design/elite-mortar-v2/**`; memory notes outside
the repository.

- [x] **Step 1:** Update every doc for the new names; regenerate tracked reports by re-running
  their scripts, and edit by hand only a report no script produces. Absolute paths in reports
  become kit-relative.
- [x] **Step 2:** Scrub generation records under `design/elite-mortar-*` of the old handle and of
  machine names (keep prompt, model, seed, size).
- [x] **Step 3:** `create-desktop-shortcut.ps1` creates `Hedgefire (Dev).lnk` with
  `RelicCOH.exe`'s own icon until Task 6 provides the Hedgefire icon; run it, then delete the old
  desktop shortcut.
- [x] **Step 4:** Export `HKCU\SOFTWARE\THQ\Company of Heroes\World Builder` to
  `backups/registry/world-builder.reg`, then delete the recent-file values that hold the old map
  path.
- [x] **Step 5:** Update the memory notes to the new names without spelling the retired handle.
- [x] **Step 6:** `python scripts/check-identity.py --tracked --deployed`; the remaining findings
  are only the retired branding masters and their exports (Task 7). Commit.

## Phase 2: art

### Task 4: Art import, rasterising and icon tooling

**Files:**
- Create: `scripts/import-art.py`, `scripts/test-import-art.py`, `scripts/export-app-icon.py`,
  `design/hedgefire/README.md`
- Modify: `README.md` (tools list: resvg)

**Interfaces:**
- Produces: `import_image(source: Path, destination: Path) -> dict` writes the PNG with no
  ancillary text chunks and `<destination>.json` holding only `prompt`, `model`, `seed`,
  `aspect_ratio`, `quality`, `width`, `height`; `make_ico(png: Path, ico: Path)` with sizes 16,
  24, 32, 48, 64, 128, 256.

- [x] **Step 1:** Tests `test_strips_text_chunks`, `test_sidecar_keeps_only_allowed_keys`,
  `test_ico_has_all_sizes`; run, expect failures.
- [x] **Step 2:** Implement both scripts with Pillow from `tools/art-venv`.
- [x] **Step 3:** Tests pass.
- [x] **Step 4:** Install portable resvg under `tools/resvg/` from its official release, checking
  the published checksum; render `alyngo-mark-1.svg` (downloaded from alyngo.com) to a 2048 px PNG
  under `design/hedgefire/alyngame/`.
- [x] **Step 5:** Commit.

### Task 5: Art drafts (ends at CP1)

- [x] **Step 1:** `image_service_status`; if offline, stop and tell the owner.
- [x] **Step 2:** Read both prompt guides; write native prompts (theme of design section 2;
  surfaces that would carry writing are blank; the only text is "HEDGEFIRE" where asked).
- [x] **Step 3:** At standard quality, two candidates each: launcher background (16:9), loading
  screen (16:9, empty lower band), menu background (16:9, calm left side for the widgets),
  Hedgefire wordmark (flux3-klein), Hedgefire emblem (qwen-image-2.1, transparent).
- [x] **Step 4:** Check each at full resolution (hands, stray text, counts); redo defective ones.
- [x] **Step 5:** Import with `import-art.py` into `design/hedgefire/drafts/`; build one contact
  sheet; **CP1:** show it and ask the owner to pick (AskUserQuestion, Persian).

### Task 6: Final art, exports and the in-game menu (ends at CP2)

**Files:**
- Create: `design/hedgefire/{loading,menu,launcher,wordmark,emblem,alyngame}/…` masters,
  `workspace/Hedgefire/Data/art/ui/textures/hedgefire/title.rgt`
- Modify: `scripts/export-branding.py`, `scripts/branding.py`, `scripts/test-branding.py`,
  `scripts/patch-frontend.js`, `workspace/Hedgefire/Branding/catalog.json`

**Interfaces:**
- Produces: catalog `brand: "Hedgefire"` with variants a, b, c for `loading` and `menu` (same
  targets as today); `patch-frontend.js` replaces the title-logo layer's texture with
  `art/ui/textures/hedgefire/title` at the original size and position, and its report states
  `titleLogo: "hedgefire"`; launcher assets `background.jpg`, `wordmark.png`, `hedgefire.ico`.

- [x] **Step 1:** Generate finals at high quality with `effort="high"`: loading a, b, c; menu
  a, b, c; launcher background; wordmark and emblem in the picked direction. Compose the AlynGame
  mark frame (resvg mark plus the `AlynGame` wordmark in Satoshi Black, on `#04080c`).
- [x] **Step 2:** Import every final with `import-art.py`; build the ICO with `export-app-icon.py`;
  point `create-desktop-shortcut.ps1` at `design/hedgefire/icon/hedgefire.ico` and re-run it.
- [x] **Step 3:** Update `test-branding.py` for the new catalog and title layer
  (`test_catalog_brand_is_hedgefire`, `test_title_layer_uses_hedgefire_texture`); run, expect
  failures; update the exporters and the frontend patch; run, expect passes.
- [x] **Step 4:** Export, `manage.py deploy`, `manage.py check`.
- [x] **Step 5:** In-game screenshots of the main menu and a loading screen. If the harness
  cannot show the front end, add a `--frontend-screens SECONDS,...` mode to
  `run-runtime-test.py` (start windowed without the launch scenario, capture at those seconds,
  close the game it started) with a test in `test-run-runtime-test.py`.
- [x] **Step 6:** Review the screenshots as QA, engineer and designer (widgets in place, text
  legible, safe areas respected); fix and repeat.
- [x] **Step 7:** Commit; **CP2:** show the in-game screenshots and the launcher art.

### Task 7: Remove the retired art and close the identity check

- [x] **Step 1:** `git rm` the retired branding masters, prompts, review pages, old mod icon and
  their exports, and `scripts/export-mod-icon.py` (superseded by `export-app-icon.py`); rewrite
  the README's art sections for Hedgefire.
- [x] **Step 2:** Add `check_identity` to `manage.py check` (tracked files and deployed mod).
- [x] **Step 3:** `python scripts/check-identity.py --tracked --deployed` → exit 0;
  `manage.py check` → ok; `python -m unittest discover -s scripts -p "test-*.py"` → ok.
- [x] **Step 4:** Commit.

### Task 8: Re-root `main`

- [x] **Step 1:** `git bundle create backups/history/pre-hedgefire-2026-11-14.bundle --all`;
  `git bundle verify` → ok.
- [x] **Step 2:** `git checkout --orphan hedgefire-root`, `git commit -m "Hedgefire: initial
  import"` (identity AlynGame), `git branch -D main`, `git branch -m main`.
- [x] **Step 3:** `git reflog expire --expire=now --all`, `git gc --prune=now`.
- [x] **Step 4:** `git log --oneline` shows one commit; `python scripts/check-identity.py
  --tracked --git --deployed` → exit 0.

## Phase 3: launcher core

### Task 9: Solution, toolchain and game validation

**Files:**
- Create: `launcher/Hedgefire.Launcher.slnx`, `launcher/Directory.Build.props` (net10.0,
  nullable, warnings as errors, analyzers), `launcher/.editorconfig`,
  `launcher/.config/dotnet-tools.json` (pinned `vpk`), projects `src/Hedgefire.Launcher.Core`,
  `src/Hedgefire.Launcher`, `tests/Hedgefire.Launcher.Core.Tests`,
  `tests/Hedgefire.Launcher.UiTests`
- Create: `src/Hedgefire.Launcher.Core/Game/GameValidator.cs`, `GameLocator.cs`, `DevInstall.cs`
- Test: `tests/Hedgefire.Launcher.Core.Tests/Game/GameValidatorTests.cs`, `GameLocatorTests.cs`

**Interfaces:**
- Produces: `enum GameValidationStatus { Valid, NotFound, WrongVersion, MissingFiles }`;
  `record GameValidation(GameValidationStatus Status, string Root, Version? FoundVersion,
  IReadOnlyList<string> Missing, string? Hint)`; `static GameValidation
  GameValidator.Validate(string root)` with `RequiredVersion = 2.602.0.199` and required files
  `RelicCOH.exe`, `RelicCoH.module`, `WW2\Archives\WW2Data.sga`; `static IReadOnlyList<string>
  GameLocator.Candidates(string? saved)`; `static bool DevInstall.IsDevInstall(string root)`
  (`_Modding\.git` exists).

- [x] **Step 1:** Scaffold; `dotnet build` and `dotnet format --verify-no-changes` pass.
- [x] **Step 2: Failing tests** (fixtures copy the real `RelicCOH.exe` into a temporary folder
  for the version resource): `Validate_RealLayout_IsValid`,
  `Validate_WrongVersion_ReportsFoundVersion` (a copy of another exe renamed `RelicCOH.exe`),
  `Validate_MissingArchive_ListsIt`, `Validate_Subfolder_IsNotFoundWithHint` (hint names the
  parent when it is valid), `DevInstall_DetectsKit`, `Candidates_PutsSavedFirstAndDropsDuplicates`.
- [x] **Step 3:** Run `dotnet test launcher/Hedgefire.Launcher.slnx`; expect failures.
- [x] **Step 4:** Implement.
- [x] **Step 5:** Tests pass. Commit.

### Task 10: Manifest and sync

**Files:**
- Create: `src/Hedgefire.Launcher.Core/Payload/PayloadManifest.cs`, `ManifestReader.cs`,
  `HashCache.cs`, `SyncPlanner.cs`, `SyncExecutor.cs`, `OwnershipMarker.cs`
- Test: `tests/Hedgefire.Launcher.Core.Tests/Payload/*Tests.cs`

**Interfaces:**
- Produces: `record PayloadFile(string Path, long Size, string Sha256)`;
  `record PayloadManifest(string Version, string GameVersion, string ModFolder,
  IReadOnlyList<string> Descriptors, IReadOnlyList<PayloadFile> Files,
  IReadOnlyList<string> Generated)` (JSON snake_case, paths relative to the game root with `/`);
  `static PayloadManifest ManifestReader.Read(string path)`; `class HashCache(string file)` with
  `string? Get(string fullPath, long size, DateTime writeUtc)`, `void Put(...)`, `void Save()`;
  `record SyncPlan(IReadOnlyList<PayloadFile> Copy, IReadOnlyList<string> Delete, int UpToDate)`;
  `static SyncPlan SyncPlanner.Plan(PayloadManifest m, string gameRoot, HashCache cache)`;
  `static void SyncExecutor.Apply(SyncPlan plan, string payloadRoot, string gameRoot,
  IProgress<SyncProgress>? progress, CancellationToken ct)`; `record SyncProgress(int Done,
  int Total, string Path)`; `OwnershipMarker.FileName = "launcher-owned.json"`,
  `bool IsOwned(string gameRoot)`, `void Claim(string gameRoot, string version)`; temporary
  suffix `.hedgefire-tmp`.

- [x] **Step 1: Failing tests:** `Plan_MissingAndChangedFilesAreCopied`,
  `Plan_ExtraFileInModFolderIsDeleted`, `Plan_GeneratedAliasesAreNeitherCopiedNorDeleted`,
  `Plan_NeverTouchesFilesOutsideModFolderAndDescriptors`, `Plan_RemovesStaleTemporaryFiles`,
  `Plan_UsesCacheWhenSizeAndTimeMatch`, `Apply_ReplacesAtomically`,
  `Apply_LockedTarget_FailsWithoutPartialFile` (target opened with `FileShare.None`),
  `Sync_WorksUnderPathWithSpacesAndPersianLetters`, `Manifest_RejectsPathEscapingTheGameRoot`
  (`..`, absolute, drive-qualified), `Ownership_ClaimThenIsOwned`.
- [x] **Step 2:** Run; expect failures. **Step 3:** Implement. **Step 4:** Run; pass. Commit.

### Task 11: Artwork rotation and settings

**Files:**
- Create: `src/Hedgefire.Launcher.Core/Artwork/ArtworkCatalog.cs`, `ArtworkRotation.cs`,
  `src/Hedgefire.Launcher.Core/Settings/SettingsStore.cs`
- Test: `tests/Hedgefire.Launcher.Core.Tests/Artwork/*`, `Settings/*`

**Interfaces:**
- Produces: `record ArtworkSelection(char Loading, char Menu)`; `static ArtworkSelection
  ArtworkRotation.Choose(ArtworkSelection? previous, Random rng)`; `static IReadOnlyList<string>
  ArtworkRotation.Apply(string modRoot, ArtworkSelection selection)` (reads
  `Branding/catalog.json`, the same schema and allowed folders as `scripts/branding.py`, verifies
  each source hash, copies atomically, returns the alias paths); `record LauncherSettings(string?
  GameRoot, ArtworkSelection? LastArtwork)`; `class SettingsStore(string directory)` with
  `LauncherSettings Load()` and `void Save(LauncherSettings)`.

- [x] **Step 1: Failing tests:** `Choose_NeverRepeatsPreviousPerSurface`,
  `Choose_ReachesAllNineCombinations`, `Apply_WritesEveryCatalogTarget`,
  `Apply_RejectsTamperedVariant`, `Apply_RejectsTargetOutsideAllowedFolders`,
  `Settings_RoundTrip`, `Settings_CorruptFile_IsKeptAsBackupAndDefaultsReturned`.
- [x] **Step 2:** Run; fail. **Step 3:** Implement. **Step 4:** Pass. Commit.

### Task 12: Process, updates, config and headless mode

**Files:**
- Create: `src/Hedgefire.Launcher.Core/Game/GameProcess.cs`,
  `src/Hedgefire.Launcher.Core/Updates/IUpdateService.cs`, `VelopackUpdateService.cs`,
  `LauncherConfig.cs`, `src/Hedgefire.Launcher/Program.cs`, `Headless/HeadlessRunner.cs`
- Test: `tests/Hedgefire.Launcher.Core.Tests/Game/GameProcessTests.cs`,
  `Updates/LauncherConfigTests.cs`, `Headless/HeadlessArgsTests.cs`

**Interfaces:**
- Produces: `static IReadOnlyList<string> GameProcess.BuildArguments(bool skipMovies)` →
  `-mod`, `Hedgefire`, `-dev` (+ `-nomovies`); `static bool GameProcess.IsRunning()`;
  `static Process GameProcess.Start(string gameRoot, bool skipMovies)` (working directory = game
  root, `ArgumentList`, no shell); `record UpdateOffer(string Version, string? Notes, object
  Handle)`; `interface IUpdateService { string? CurrentVersion { get; }
  Task<UpdateOffer?> CheckAsync(CancellationToken ct); Task DownloadAsync(UpdateOffer o,
  IProgress<int> p, CancellationToken ct); void ApplyAndRestart(UpdateOffer o); }`;
  `record LauncherConfig(string Feed, bool SkipMovies)` read from `launcher-config.json` beside
  the executable; headless `Hedgefire.exe --headless (sync|check|update) --game-root DIR --result
  FILE` writing a JSON result, exit 0 success, 2 needs action, 1 error.

- [x] **Step 1: Failing tests:** `BuildArguments_QuotesNothingAndKeepsOrder`,
  `Config_ReadsFeedAndSkipMovies`, `Config_MissingFile_IsAnError`,
  `HeadlessArgs_ParsesEachCommand`, `HeadlessArgs_RejectsUnknownCommand`.
- [x] **Step 2:** Run; fail. **Step 3:** Implement; `Program.Main` calls
  `VelopackApp.Build().Run()` first; Serilog writes to the logs folder. **Step 4:** Pass. Commit.

## Phase 4: launcher UI

### Task 13: Window, states and rendering tests

**Files:**
- Create: `src/Hedgefire.Launcher/App.axaml`, `Views/MainWindow.axaml(.cs)`,
  `Views/SettingsView.axaml(.cs)`, `ViewModels/MainViewModel.cs`, `ViewModels/States.cs`,
  `Resources/Strings.resx`, `Assets/` (art from Task 6, fonts with licences)
- Test: `tests/Hedgefire.Launcher.UiTests/StateRenderTests.cs`

**Interfaces:**
- Produces: `enum UpdateStatus { Checking, UpToDate, Available, Downloading, Installing, Failed }`;
  `enum GameStatus { Locating, Ready, NotFound, WrongVersion, DeveloperInstall, Syncing, Running,
  Error }`; `MainViewModel` properties `UpdateState`, `GameState`, `StatusText`, `Progress`
  (`double?`), `InstalledVersion`, `OfferedVersion`, `WhatsNewTitle`, `WhatsNewLines`; commands
  `Play`, `Update`, `CheckUpdates`, `OpenSettings`, `CloseSettings`, `ChangeGameFolder`,
  `OpenGameFolder`, `OpenLogs`.

- [x] **Step 1: Failing tests** (Avalonia headless with Skia, one render per state to
  `launcher/artifacts/ui/<state>.png`): `Ready_ShowsEnabledPlayAndNoUpdateButton`,
  `UpdateAvailable_ShowsUpdateButtonAndKeepsPlayEnabled`, `Downloading_ShowsProgress`,
  `NotFound_ShowsChooseFolderAction`, `WrongVersion_ShowsFoundAndRequiredVersions`,
  `DeveloperInstall_ShowsMatchState`, `Error_ShowsMessageAndOpenLogs`,
  `Settings_ShowsFolderVersionAndCopyright`, `Enter_TriggersPlayWhenReady`.
- [x] **Step 2:** Run; fail. **Step 3:** Implement the window (custom title bar, artwork, scrim,
  What's new card, bottom bar, settings overlay). **Step 4:** Pass.
- [x] **Step 5:** Open every PNG; review as QA, engineer and designer (contrast, spacing,
  clipping, focus ring, empty notes); fix and re-render. Commit.

### Task 14: Startup, Play and Update flows

**Files:**
- Create: `src/Hedgefire.Launcher/Services/LauncherFlow.cs`
- Test: `tests/Hedgefire.Launcher.Core.Tests/Flow/LauncherFlowTests.cs` (fakes for update,
  process and file system)

**Interfaces:**
- Consumes: Tasks 9 to 12. Produces: `LauncherFlow.StartAsync()`, `PlayAsync()`,
  `UpdateAsync()`, `ChangeGameFolder(string)`.

- [x] **Step 1: Failing tests:** `Start_NoSavedFolder_LocatesOrAsks`,
  `Start_DevInstall_NeverWritesAndReportsMatch`, `Play_DevInstall_RunsStartModCmd`,
  `Start_Offline_StaysPlayable`,
  `Play_SyncsRotatesStartsThenCloses`, `Play_GameRunning_IsRefused`,
  `Play_WithUpdateOffered_LaunchesInstalled`, `Update_WhileGameRunning_IsRefused`,
  `Play_FolderNotWritable_OffersElevatedRetry`, `Play_UnownedModFolder_AsksBeforeTakeover`.
- [x] **Step 2:** Run; fail. **Step 3:** Implement and bind to `MainViewModel`. **Step 4:** Pass.
  Commit.

## Phase 5: intro

### Task 15: Intro video and in-game playback (ends at CP3)

**Files:**
- Create: `scripts/build-intro.py`, `scripts/test-build-intro.py`,
  `workspace/Hedgefire/Movies/alyngame_intro.avi`, `blank.avi`, and the five `*Intro.lua`
  overrides; `design/hedgefire/intro/`
- Modify: `workspace/Hedgefire.module` (`[movies:common]` = `Hedgefire\Movies`, stock folders
  shift down), `scripts/launch-mod.py` (no `-nomovies`), `scripts/run-runtime-test.py`
  (`--startup-screens`)

- [x] **Step 1:** Install portable ffmpeg in `tools/ffmpeg/` from an official build with its
  published checksum; `ffprobe` the stock `relic_intro.divx` and record its video and audio
  parameters.
- [x] **Step 2:** Invoke the `ai-video-engine` skill; produce about 10 s from the AlynGame mark
  frame and the Hedgefire title frame (smoke, embers, gradient glint, title, sound sting); check
  every second of it.
- [x] **Step 3:** Tests `test_encodes_dxgm_fourcc_at_1280x720`, `test_strips_metadata`,
  `test_writes_five_lua_overrides`; fail; implement `build-intro.py`; pass.
- [x] **Step 4:** Build, deploy, and run the start-up probe without `-nomovies`, capturing at
  1, 3, 6 and 9 s; the AlynGame intro shows, no stock intro shows; then the 20-start check.
- [x] **Step 5:** If the engine refuses the override or the codec, rule the fallback of design
  section 8 (`SkipMovies = true`, intro kept as a file) and record it.
- [x] **Step 6:** Commit; **CP3:** show the intro and the launcher renders (contact sheet in
  `launcher/artifacts/ui/`).

## Phase 6: release pipeline

### Task 16: Release script

**Files:**
- Create: `config/release.json`, `scripts/release.py`, `scripts/test-release.py`,
  `docs/release.md`

**Interfaces:**
- Produces: `config/release.json` keys `package_id`, `title`, `authors`, `releases_repo`,
  `feed`, `game_version`, `exclude` (globs; starts with the river map's files);
  `build_payload(out: Path) -> list[Path]`; `build_manifest(payload: Path, version: str) -> dict`
  (the Task 10 schema); CLI `python scripts/release.py VERSION --notes FILE [--feed-dir DIR]
  [--package-id ID] [--publish]`.

- [x] **Step 1: Failing tests:** `test_payload_equals_deploy_set_minus_exclusions`,
  `test_manifest_hashes_and_sizes_match_files`, `test_generated_aliases_listed`,
  `test_refuses_dirty_tree`, `test_refuses_identity_findings`,
  `test_refuses_failed_manage_check`, `test_requires_notes_file`,
  `test_refuses_version_not_greater_than_last`, `test_publish_requires_flag`.
- [x] **Step 2:** Run; fail. **Step 3:** Implement: payload and manifest, `dotnet test`,
  `dotnet publish -c Release -r win-x64 --self-contained`, copy payload, notes and
  `launcher-config.json`, `vpk download github` (unless `--feed-dir`), `vpk pack`, identity check
  over the packed output, and only with `--publish` the upload with the token from
  `gh auth token` passed through the environment. **Step 4:** Pass. Commit with `docs/release.md`.

### Task 17: Local end-to-end update test

**Files:**
- Create: `scripts/test-release-e2e.py` (not in the fast suite; documented in
  `docs/release.md`)

- [x] **Step 1:** Pack `0.0.1-e2e` and `0.0.2-e2e` under package id `AlynGame.Hedgefire.E2E`
  into a local feed; serve only the newest release's assets over a local HTTP server, the way
  `releases/latest/download/` behaves.
- [x] **Step 2:** Install 0.0.1 silently; `--headless sync` into a fake game folder (copied
  `RelicCOH.exe`, stub descriptors and archive) → manifest matches.
- [x] **Step 3:** Publish 0.0.2; `--headless update` → applied as a delta; `--headless sync` →
  matches 0.0.2. A client two versions behind falls back to the full package.
- [x] **Step 4:** Uninstall the E2E package; no shortcut or folder left. Rule the feed choice
  (download URL or GitHub source) from the result and set `feed` in `config/release.json`.
- [x] **Step 5:** Commit.

## Phase 7: GitHub and the first release

### Task 18: Repositories, first push and 1.0.0 (CP4)

- [x] **Step 1:** `gh auth status` shows the owner's account active; create
  `AlynGo-Org/Hedgefire` (private) and `AlynGo-Org/Hedgefire-Releases` (public, README per design
  section 12, committed as AlynGame).
- [x] **Step 2:** Write `release-notes/1.0.0.md` (features of design section 9).
- [x] **Step 3: CP4:** ask the owner to approve the push of `main` and the upload of 1.0.0.
- [x] **Step 4:** `git push -u origin main`; `python scripts/release.py 1.0.0 --notes
  release-notes/1.0.0.md --publish`; tag `v1.0.0` and push the tag.
- [x] **Step 5:** Verify: the feed and `Setup.exe` download over HTTPS from the public URL;
  identity check over the downloaded assets → clean.
- [x] **Step 6:** Update `README.md`, `docs/release.md` and the memory notes; final report.

## Rulings

- 2026-11-14, planning: the design's checkpoint 2 (final art and the launcher's rendered states)
  is split. Final art is approved at CP2, before it is exported into the game and before `main`
  is re-rooted; the launcher's rendered states are shown at CP3 together with the intro.
- Task 2: `manage.py deploy` refuses to retire files outside the new mod folder, so the old
  deployment (folder, five descriptors, `deployment.json`) was moved to
  `backups/before-rename-20261114T101311Z` and Hedgefire deployed fresh. Nothing was deleted.
- Task 2: the feature builders refuse to overwrite outputs they do not recognise. The 69 renamed
  outputs were proved pure renames of the last commit (git R100), then removed and rebuilt; the
  elite mortar's UCS range was cleared (the guard's "absent" case) because its strings changed on
  purpose.
- Task 2: unit names lose the brand prefix ("Elite Mortar Section", "Heavy Mortar"); SCAR
  globals take `Hedgefire_`, data files `hedgefire_`; module descriptors stay ASCII ("(c)"), as the
  2006 engine reads them as ANSI.
- Tasks 1 and 4: Python test modules run by name (`unittest discover` skips hyphenated files);
  Pillow tests (`test-export-app-icon`) run with `tools/art-venv`; PNG text chunks are stripped
  without Pillow; sanitised sidecars also keep `negative_prompt`, `transparent` and the date.
- Task 4: resvg 0.49.0, the newest release at least two weeks old, rather than 0.50.0 (three days).
- Task 5: drafts are working material and git-ignored (`design/hedgefire/drafts/`); finals are
  tracked. A generated height map was swept into the rename commit by mistake, then untracked and
  ignored; the Task 8 re-root keeps it out of the published history.
- Task 3: no desktop shortcut with the old name existed; WorldBuilder's `NewMPMap` now points to
  the new folder and its four stale recent-file values were removed after exporting the key.
- Task 6: the menu title is the seven stock logo textures overridden at their sizes, not a
  `patch-frontend.js` change; the emblem stays readable at 16 px, so the icon needs no simpler
  master; the AlynGame mark frame moves to Task 15, which uses it.
- CP2: the owner rejected the dusk set as too dark and asked for daylight, more realism and the
  feel of the earlier art; the daylight poster set was approved. Loading screens place the wordmark
  per variant over open sky and darken only the band under the engine's text.
- Task 6: the front-end check cannot show the main menu (the installed game opens its disc prompt
  and the Relic Online login, which need input), so the owner checks the menu by hand; the loading
  screen was checked in game (run `20261114T114945Z-frontend`).
- Task 9: the tests use xUnit v3 3.2.2 rather than a newer major, because Avalonia.Headless.XUnit
  12.1.6 is built against `xunit.v3.extensibility.core` 3.2.2. A repo-local `launcher/nuget.config`
  (nuget.org only, source mapping `*`) is needed because central package management fails with
  NU1507 on a machine that has a second package source.
- Task 9: the tool manifest is `launcher/dotnet-tools.json` and the C# style rules live in the
  kit's single root `.editorconfig`, not in `launcher/.config/` and `launcher/.editorconfig`
  (`dotnet tool restore` finds either place). `GameValidation.Hint` is named `SuggestedRoot`, as it
  holds a folder rather than text. CA1707 is off for test names, which are underscored scenarios;
  constants and static read-only fields are PascalCase, private fields `_camelCase`.
- Task 10: a failed write raises `SyncWriteException`, an `IOException` that names the relative
  path and says whether access was denied, because a locked target throws
  `UnauthorizedAccessException` rather than `IOException` and Task 14's elevated retry must tell
  the cases apart.
- Task 12: `HeadlessArgs`, `HeadlessRunner` and `LauncherPaths` live in Core so tests call them
  directly; `Program` only wires them. `IUpdateService` also has `IsInstalled` and `ApplyAndExit`
  (a headless update exits instead of restarting). `GameProcess.Start` takes the `ProcessStartInfo`
  built by `CreateStartInfo` or `CreateDevKitStartInfo` and disposes the handle, as the launcher
  closes right after; the tests check the start information without starting a process. The
  argument and runner tests share `Headless/HeadlessTests.cs`.
- Task 12: `payload-manifest.json` sits inside `payload\`; the hash cache is
  `%LocalAppData%\AlynGame\Hedgefire\hash-cache.json`. The runner creates the update service only
  for `check` and `update`, so a sync needs no `launcher-config.json` (the elevated retry runs a
  headless sync) and a broken config is reported in the result file. A headless sync refuses an
  unowned, non-empty mod folder with `needs_action`; the takeover question belongs to the window
  (Task 14).
- Task 13: `UpdateStatus`, `GameStatus`, an immutable `LauncherState` and `ILauncherActions` live
  in Core (`Flow/`), not in the app's `ViewModels/States.cs`, because Task 14's flow is UI-free and
  tested in Core.Tests. The flow publishes whole `LauncherState` snapshots and holds no text; the
  view model derives every string from `Strings.resx`, so the plan's view-model properties are
  read-only projections of `State`. Folder picking stays in the window (`IFolderPicker`), and the
  flow receives the chosen path.
- Task 13: one primary button runs Play, or "Choose folder" when the game is missing or the wrong
  version, or "Try again" after an error; Enter presses it and does nothing while the settings
  panel is open, and Escape closes the panel. Play is disabled while an update downloads or
  installs, and the status then reads "Updating Hedgefire…". A build that is not installed shows
  "Development build" and no update state. The What's new card is 380 px wide so the artwork's
  pointing hand stays visible.
- Task 13: the window art comes from `scripts/export-launcher-assets.py` (with its test); the icon
  is linked from `design/hedgefire/icon/`. Display text uses Bebas Neue 2.000 (OFL, bundled, source
  and hashes in `Assets/Fonts/README.md`) and body text Inter from `Avalonia.Fonts.Inter`; both
  licences are copied to `licenses\` in the output. `Strings.resx` compiles through MSBuild's
  strongly typed resource generation, with no `Designer.cs` checked in. Avalonia 12 names are
  used: `WindowDecorations` and `Bitmap.Save` with encoder options. Beyond the nine planned tests,
  the UI suite covers empty notes, the running game, the development build, Enter with settings
  open and the Tab focus ring, and renders the eight remaining states for review (22 tests).
- Task 14: `LauncherFlow` lives in Core (`Flow/LauncherFlow.cs`), not in the app's `Services/`:
  it has no UI dependency and its tests are in Core.Tests. Everything outside its own files goes
  through `LauncherPorts`: processes, the player's questions, the elevated sync, artwork rotation,
  game discovery and closing the launcher. The planned "fakes for update, process and file system"
  are those ports and temporary folders. `ChangeGameFolder(string)` is
  `ChangeGameFolderAsync(string)` on `ILauncherActions`; picking a subfolder of the game uses the
  game folder. Core logs through Serilog's `ILogger`.
- Task 14: the elevated retry runs `Hedgefire.exe --headless sync` with `runas`, and a new
  `--take-over` flag carries the player's takeover answer to it. The ownership marker is rewritten
  only when the sync changed something or the folder was not owned, so an up-to-date install in a
  protected folder starts without elevation. A failed artwork rotation does not stop Play: it is
  logged and the game shows the art it showed last, so in a write-protected game folder the art
  does not rotate.
- Task 14: in a developer install, "differs: N" counts release files that are missing or
  different. Extra deployed files do not count, because a release excludes the river map's files.
  A failed update check or download catches every exception type, because Velopack documents
  none; it is logged and the window offers a retry, and Play never depends on the update service.
  A game that exits makes Play available again (checked every 3 s). After an update restarts the
  launcher, the new payload syncs on the next Play. A locked or unreadable settings file means
  defaults, not a crash.
- Task 15: ffmpeg is the gyan.dev 9.0.2 essentials build (published 2026-09-19), checked against
  its published SHA-256. The scenes are made with LTX-2.5 at 30 fps rather than the default
  MiniMax H3, because the stock intros run at 29.97 fps and H3 makes only 24. Neither model draws
  a brand: the server animates the two scenes, and `build-intro.py` overlays the AlynGame lockup
  and the wordmark from their PNGs. The title scene is a golden-hour hedgerow rather than dusk,
  following the owner's CP2 rejection of dark art.
- Task 15: the parts meet in a hard cut, because a dip to black broke up in the engine's player.
  The title lands at the cut, since the impact in the generated sound is at the scene's start.
  The encoding is the one in-game probes found clean (`docs/intro.md`): 4 Mbit/s two-pass, a
  keyframe every half second and at the cut, no B-frames and no scene-change keyframes; the plan's
  test list gained `test_keeps_the_stock_intros_bitrate_and_keyframes`,
  `test_blank_is_one_silent_frame`, `test_loudest_moment_finds_the_boom` and
  `test_compose_puts_the_mark_then_the_title`. The probe captured every 0.5 s from 22 to 36 s
  rather than at 1, 3, 6 and 9 s, because the window cannot be captured before 22 to 42 s.
  `launch-mod.py` already started without `-nomovies`, and the harness option is the existing
  `--frontend-screens ... --movies`, not a new `--startup-screens`.
- Task 15: video clips come in through `import-art.py`, which remuxes them without metadata and
  drops `caller`, `file` and `references` from their sidecars. The Satoshi font is not kept,
  because its licence forbids redistribution; the composed lockup PNG is the master.
- CP3 (2026-11-14): the owner approved the intro and the launcher's states. A normal start
  showed the intro without sound, because the engine plays an intro's sound from its sound banks
  (`audio = "IntroMovies/relic"`), not from the AVI. The intro now ships a bank sound the same way:
  a copy of the stock `relic.bsc` naming `IntroMovies\alyngame` (extracted from `Engine.sga` into
  the git-ignored `reference/` on demand), and an `fssm`-wrapped MP3. The design's "audio
  embedded" is superseded; the owner heard the sound in game.
- Task 16: the payload is `manage.deployment_files()`, made to take its roots as arguments, minus
  the exclusions, so the deploy set is defined in one place. `config/release.json` also holds
  `main_exe`, `channel` and `icon`. A `--feed-url` option writes the feed into the packed
  `launcher-config.json`, because the local end-to-end test needs the installed launcher to read
  the local feed. The version check reads `releases.win.json` after `vpk download github`, so the
  checks that need no network run first. The identity check scans the unpacked published folder,
  because the packed package is compressed and a byte scan would miss its contents. Two tests
  were added to the plan's list: `test_refuses_a_branch_other_than_main` and
  `test_release_writes_the_launcher_files`.
- Task 17: the feed stays the plain download URL
  (`https://github.com/AlynGo-Org/Hedgefire-Releases/releases/latest/download/`) through Velopack's
  HTTP source, not the GitHub API source. The end-to-end run `e2e-20261114T191717Z` passed all 21
  checks with only the newest release's files served, the way that URL serves them: the delta
  applied, and from two versions behind Velopack fell back to the full package after the
  intermediate delta returned 404. The local server does not reproduce GitHub's redirect to its
  file host, which Velopack's HTTP client follows; that part is checked after the first upload
  (Task 18, step 5). The headless update uses `WaitExitThenApplyUpdates` silently and without a
  restart, so no test opens a window. Three test releases replace the plan's two, because the
  fallback from two versions behind needs a third.
- Task 18: the releases repository's README was pushed before the upload, because an empty
  repository cannot hold a release tag; its source is `docs/releases-repo/README.md`. The 1.0.0
  dry run first went into `releases/dryrun-1.0.0`, so the real feed folder stayed empty for the
  publish run. That dry run found a real defect: relative `--notes` and `--feed-dir` paths did
  not reach `vpk`. It was fixed with a test (`07ff62f`), which is also the commit tagged
  `v1.0.0`. CP4 (2026-11-14): the owner approved the source push, the README push and the
  upload. Release 1.0.0 was published at 20:04 UTC. The step-5 checks, and a silent install
  with a `--headless check` against the live feed, are recorded in `docs/release.md`.
