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
  progress bar and the legal text over the lower part (from about 73 % of the height), so the
  export darkens that band.
- **Main menu.** `patch-frontend.js` parses the original screen, gives the empty `bg_new` label a
  full-screen background (`art/ui/textures/hedgefire/menu`), makes the six original portrait
  textures transparent, and checks that nothing else changed: all 77 widgets, their names,
  positions and click areas stay as they were (`reports/frontend-structure-verification.json`).
  The three FEMovie product backgrounds receive the selected menu art too.
- **Title.** The menu's title widgets stay, but the seven stock logo textures they and the pause
  menus draw (`branding.TITLE_LOGOS`) are overridden at their original sizes with the Hedgefire
  wordmark.

Approximate layout of the live main menu at 16:9, from a simulation of the screen file made for
the earlier art (useful when composing new menu art): the title spans about x 11-56 % and
y 0-34 % of the screen; the online bar (Play!, player, Friends) the top right from x 49 %; the
Campaign panel, when open, the left half from y 31 %; the navigation (Operations, Multiplayer,
Skirmish, Options, Tutorial, Exit) the lower right, x 68-100 % and y 56-93 %.

## Rotation and deployment

The catalog (`workspace/Hedgefire/Branding/catalog.json`) holds three loading and three menu
variants; `Start-Mod.cmd` on the development PC, and the launcher on friends' PCs, pick one of
each per launch without an immediate repeat and copy it to the 25 alias paths. The exporter changes
source only and records a pending update; the next preparation verifies the staged catalog,
refuses to proceed while the game runs, and deploys before choosing artwork. Original archives and
descriptors are never edited.

## Checks

- `scripts/test-branding.py`: every selection, checksums, repeat prevention, the running-game
  guard, the catalog's brand and layout revision, and the seven title-logo overrides.
- The exporter's pixel round trips (15 variant textures, 7 logos).
- In game: `python scripts/run-runtime-test.py --frontend-screens 22,30` captures the start-up
  loading screen (checked on 2026-11-14, run `20261114T114945Z-frontend`). After about 35 s the
  installed game opens its disc prompt and the Relic Online login over the menu, which need
  input, so the menu itself is checked by a person.
