# Hedgefire art masters

Masters for Hedgefire's identity and art (`docs/hedgefire-design.md`, section 6). Everything here
is a source; game textures, the launcher's assets and the app icon are exported from it.

| Folder | Contents |
| --- | --- |
| `alyngame/` | The AlynGame [emblem](alyngame/emblem.json) and [lettering](alyngame/lettering.json), combined as `alyngame-mark.png`. The AlynGo SVG and render are the parent brand reference. |
| `drafts/` | Draft candidates shown to the owner before finals |
| `loading/` | Loading-screen masters and generation records [A](loading/loading-a.json), [B](loading/loading-b.json), [C](loading/loading-c.json) |
| `menu/` | Main-menu masters and generation records [A](menu/menu-a.json), [B](menu/menu-b.json), [C](menu/menu-c.json) |
| `launcher/` | The launcher's four full-window backgrounds, of the family of the menu and loading masters (2026-12-26), one for each army: [american](launcher/american.json), [british](launcher/british.json), [wehrmacht](launcher/wehrmacht.json), [panzer-elite](launcher/panzer-elite.json). The left 40 % of each is calm and dark for the title and the card, and no uniform or vehicle but the Sherman's star carries a sign |
| `wordmark/` | The [Company of Heroes line](wordmark/company-of-heroes.json), the [Hedgefire line](wordmark/wordmark.json), and the composed `title-lockup.png` |
| `emblem/`, `icon/` | The [helmet and hedgerow emblem master](emblem/emblem.json) and the Windows `hedgefire.ico` export |
| `intro/` | The film's edit list `intro.json` and, in `siege/`, the stills the shots start from (`<shot>.png`; the first shot goes from `smoke.png` to `town.png`), the clips made from them (`<shot>-shot.mp4`) and the score (`score.m4a`), each with its record. See `docs/intro.md`. |
| `veterancy/` | Codex masters of the five-star veterancy textures (ranks 4 and 5 on the unit panel and in the rank-up message, levels 4 and 5 of the Kampfkraft and Panzer Elite path buttons), each with its prompt and references. `scripts/export-veterancy-icons.py` turns them into the game textures; see `docs/veterancy.md`. |
| `base-reinforcement/` | Codex masters of the four Replacement Depot upgrade icons, one per army, each with its prompt, references and review. `scripts/export-upgrade-icons.py` fits the drawn subject into the icon, lays the stock upgrade badge over it and writes the game textures; see `docs/base-reinforcement.md`. |
| `squad-weapons/` | Codex masters of the ten Drop icons, one per weapon type (`hedgefire_drop_<type>.png`), each with its prompt and review in the `.json` beside it. `scripts/export-drop-icons.py` fits the weapon into the icon, lays the stock drop badge over it and writes the game textures; see `docs/squad-weapons.md`. `hedgefire_weapon_<id>.png` are masters for the weapon shop only, rendered from the mod's weapon models by `scripts/render-weapon-master.py`; see `docs/weapon-production.md`. |
| `stonewall/` | Codex masters of the Stonewall headquarters' pictures and of the four paths of a unit's levels: steel plates for menus and pages, painted objects for upgrades, enamel badges for roles, each for both sides; the prompts are in [masters.json](stonewall/masters.json). `scripts/export-stonewall-icons.py` adds the stock badge, the numbers and the page dots and writes the game textures; see `docs/stonewall.md`. |
| `sniper-spotter/` | The Codex master of the sniper's Spotter button (`hedgefire_call_spotter.png`), with its prompt, references and review in the `.json` beside it. `scripts/export-spotter-icon.py` fits the spotter into the icon, lays the stock white plus of the reinforcement abilities over it and writes the game texture; see `docs/sniper-spotter.md`. |

## Layout

- The six front-end masters were edited with OpenAI's built-in image generator from the
  approved campaign-map illustrations. Their sidecars record the edit prompts and reference
  hashes. The source layouts, figures, daylight and aged map textures guide the edits.
- The game name appears on the first line and Hedgefire, the edition, appears on the second.
  Both use bone-coloured lettering inspired by wartime field signs. The custom
  AlynGame letters use the same ink and wear. Its open angular badge shares the parent mark's A and
  open frame as family features and adds its own shape for the game studio.
- Loading masters keep the faces above the title. `scripts/export-branding.py` builds the shared
  title image from its two lines and centres it above the AlynGame signature. Both marks fit
  the 4:3 crop and end above the engine overlay. A light darkening of the lower map keeps the
  loading label, progress bar and legal text readable.
- Menu masters keep the upper left calm for the title logo and put their figure in the centre
  right, between the title and the live navigation menu at the lower right.

## Rules

- Bring generated images in with `python scripts/import-art.py SOURCE.png DESTINATION.png`.
  The import removes PNG text and machine metadata while keeping the pixels byte for byte.
  For images from the house image server, the sidecar keeps prompt, model, seed, size and options.
  Clips from the house video server come in the same way (`SOURCE.mp4 DESTINATION.mp4`): remuxed
  without metadata, with a sidecar of prompts, model, seed and settings.
- Run `scripts/build-intro.py mark` to combine the two AlynGame PNGs into the lockup.
  The intro and loading export share the composed lockup and the Hedgefire wordmark.
- The AlynGo mark is rendered from its SVG with resvg (`local/tools/resvg/`, provenance in
  `reports/resvg-provenance.json`), never redrawn by an image model:
  `local\tools\resvg\resvg.exe -w 2048 -h 2048 design\hedgefire\alyngame\alyngo-mark-1.svg OUT.png`.
- Run `scripts/export-branding.py` before rebuilding the intro and launcher art so both use the
  same title composition as the game.
- The launcher window's art is exported with
  `local\tools\art-venv\Scripts\python.exe scripts\export-launcher-assets.py` into
  `launcher/src/Hedgefire.Launcher/Assets/`: every `launcher/NAME.png` cover-cropped to 2200×1240 (twice the
  1100×620 window) as `background-NAME.jpg`, the wordmark trimmed to 880 px as PNG, all without metadata. The
  launcher uses `icon/hedgefire.ico` from here directly. A new picture needs its name in
  `launcher/src/Hedgefire.Launcher.Core/Artwork/WindowArtwork.cs` too; the window's tests draw each one.
- The app icon is built with
  `local\tools\art-venv\Scripts\python.exe scripts\export-app-icon.py design\hedgefire\emblem\emblem.png design\hedgefire\icon\hedgefire.ico`
  (seven frames from 16 to 256 px). The helmet silhouette carries the icon at the smallest sizes.
- `python scripts/check-identity.py --tracked` must stay clean after every import.
