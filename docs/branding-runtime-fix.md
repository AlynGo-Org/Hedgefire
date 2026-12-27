# Front-end art integration

How Hedgefire's loading screens, main-menu backgrounds and title reach the game's own front end,
and what the installation's front end looks like. The art itself and its masters:
`design/hedgefire/README.md`; the identity behind it: `docs/hedgefire-design.md`.

## What the front end uses

Read-only inspection of the original UI resources established that this installation draws its
main menu with the screen `FE_mm_01` and the `FEMovie` product backgrounds, not only the legacy
`bkg_mainmenu` textures.

- **Loading screens.** The application loading screen uses the `bkg_app_loading*` and
  `bkg_application_loading_screen*` textures; maps without their own loading art use
  `Data/scenarios/default_loadscreen.tga`. The engine draws a white "LOADING..." label, its
  progress bar and the legal text over the lower part (from about 73 % of the height). Layout
  revision 6 sets Company of Heroes above the Hedgefire edition and the AlynGame signature.
  The exporter checks their bounds for the 4:3 crop and darkens the lower map under the live text.
- **Main menu.** `patch-frontend.js` parses the original screen, gives the empty `bg_new` label a
  full-screen background (`art/ui/textures/hedgefire/menu`), makes the six original portrait
  textures transparent, and checks that nothing else changed: all 77 widgets, their names,
  positions and click areas stay as they were (`reports/frontend-structure-verification.json`).
  The three FEMovie product backgrounds receive the selected menu art too.
- **Title.** The menu's title widgets stay, but the seven stock logo textures they and the pause
  menus draw (`branding.TITLE_LOGOS`) are overridden at their original sizes with the Hedgefire
  title lockup. Text fields that use a single line display `Company of Heroes: Hedgefire`.
  `Branding/title-strings.json` replaces the English title, Operations tips and unlock
  messages that used the original expansion name. It also keeps the disc prompt clear about
  which disc is required. The unlock strings still identify the base game's expansion license
  requirement.

## English text

The game's localizer rejects UCS files whose ID ranges overlap. For English, `Hedgefire.module`
therefore points to a generated locale folder in place of the original engine locale folder.
The kit's deploy command and the launcher build that file from the installed English UCS,
replacing the listed rows and preserving the other text and line endings. The file stays under
the player's `Hedgefire/Locale/EnglishBase/`. The source workspace and release payload carry the
replacement list. The base installation keeps its own locale file for normal play.

Approximate layout of the live main menu at 16:9, from a simulation of the screen file made for
the earlier art (useful when composing new menu art): the title spans about x 11-56 % and
y 0-34 % of the screen; the online bar (Play!, player, Friends) the top right from x 49 %; the
Campaign panel, when open, the left half from y 31 %; the navigation (Operations, Multiplayer,
Skirmish, Options, Tutorial, Exit) the lower right, x 68-100 % and y 56-93 %.

## Rotation and deployment

The catalog (`mod/Hedgefire/Branding/catalog.json`) holds three loading and three menu
variants; `Start-Mod.cmd` on the development PC, and the launcher on friends' PCs, pick one of
each per launch without an immediate repeat and copy it to the 25 alias paths. The exporter changes
source only and records a pending update; the next preparation verifies the staged catalog,
refuses to proceed while the game runs, and deploys before choosing artwork. Original archives and
descriptors are never edited.

## Checks

- `tests/scripts/test_branding.py`: every selection, checksums, repeat prevention, the running-game
  guard, the catalog's brand and layout revision, and the seven title-logo overrides.
- `scripts/run-runtime-test.py branding_strings`: native resolution of all 14 replacements and
  one inherited campaign name.
- The exporter's pixel round trips (15 variant textures, 7 logos).
- In game: `python scripts/run-runtime-test.py --frontend-screens 22,30,50` captures the loading
  screen and the main menu if it opens without a prompt. Inspect the captures to verify the
  art and text positions.
- Revision 4 was checked in the deployed game on 2026-11-21 (`20261121T215303Z-frontend`).
  Loading C showed the title and studio credit above the native progress and legal overlays
  at 28 and 33 seconds. Menu B showed its background, the Hedgefire title, and the campaign
  and navigation panels at 50 seconds. All six exported scenes were inspected at both
  aspect ratios. The in-game check sampled one variant per surface at the current window size.
- Revision 5 was checked on 2026-11-22. Runs `20261121T222120Z-frontend` and
  `20261121T222251Z-frontend` played the new intro and showed the new marks over loading B, with
  the progress and legal overlays below them. The disc prompt covered the main menu in the
  available captures. Texture exports and checks cover the title aliases used there and in the
  pause and tutorial menus.
- Run `20261121T222639Z-branding_strings` passed 15 checks in Skirmish. The game resolved all
  14 English replacements and the inherited campaign name.
- Revision 6 was checked on 2026-11-22 in run `20261121T224151Z-frontend`. The same two-line
  title appeared in the intro, on loading A, and in the main menu with background B. The disc
  prompt displayed the full name. The loading copy and progress bar remained clear of both
  title lines and the studio signature. Run `20261121T224059Z-branding_strings` passed all 15
  localization checks with the full title.
