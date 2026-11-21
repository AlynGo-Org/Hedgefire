# Hedgefire art masters

Masters for Hedgefire's identity and art (`docs/hedgefire-design.md`, section 6). Everything here
is a source; game textures, the launcher's assets and the app icon are exported from it.

| Folder | Contents |
| --- | --- |
| `alyngame/` | The AlynGo mark (`alyngo-mark-1.svg`, from alyngo.com) and its renders; the AlynGame lockup (`alyngame-mark.png`) and its frame |
| `drafts/` | Draft candidates shown to the owner before finals |
| `loading/` | Loading-screen masters and generation records [A](loading/loading-a.json), [B](loading/loading-b.json), [C](loading/loading-c.json) |
| `menu/` | Main-menu masters and generation records [A](menu/menu-a.json), [B](menu/menu-b.json), [C](menu/menu-c.json) |
| `launcher/` | The launcher's full-window background |
| `wordmark/`, `emblem/` | The Hedgefire wordmark and emblem (transparent PNG) |
| `icon/` | The app icon (`hedgefire.ico`) and its masters |
| `intro/` | The intro's two scenes from the house video server (`mark-scene.mp4`, `title-scene-motion.mp4`), the title scene's still, and `intro.json`; the build is described in `docs/intro.md` |

## Layout

- The six front-end masters were edited with OpenAI's built-in image generator from the
  approved campaign-map illustrations. Their sidecars record the edit prompts and reference
  hashes. The source layouts, figures, daylight and aged map textures guide the edits.
- Loading masters keep the faces above the title. `scripts/export-branding.py` centres the
  Hedgefire wordmark and a small, single-colour AlynGame credit below them. Both marks fit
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
- Render the brands from their masters. `scripts/build-intro.py mark` composes the AlynGame
  lockup from the AlynGo mark and Satoshi Black (the font's licence does not allow keeping it
  here; the lockup PNG is the master). The intro and loading export use the two PNG masters.
- The AlynGo mark is rendered from its SVG with resvg (`tools/resvg/`, provenance in
  `reports/resvg-provenance.json`), never redrawn by an image model:
  `tools\resvg\resvg.exe -w 2048 -h 2048 design\hedgefire\alyngame\alyngo-mark-1.svg OUT.png`.
- The launcher window's art is exported with
  `tools\art-venv\Scripts\python.exe scripts\export-launcher-assets.py` into
  `launcher/src/Hedgefire.Launcher/Assets/`: the background cover-cropped to 2200×1240 (twice the
  1100×620 window) as JPEG, the wordmark trimmed to 880 px as PNG, both without metadata. The
  launcher uses `icon/hedgefire.ico` from here directly.
- The app icon is built with
  `tools\art-venv\Scripts\python.exe scripts\export-app-icon.py MASTER.png design\hedgefire\icon\hedgefire.ico [--small SMALL.png]`
  (16 to 256 px; sizes of 32 px and below may come from a simpler master).
- `python scripts/check-identity.py --tracked` must stay clean after every import.
