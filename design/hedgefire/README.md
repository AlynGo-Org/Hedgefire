# Hedgefire art masters

Masters for Hedgefire's identity and art (`docs/hedgefire-design.md`, section 6). Everything here
is a source; game textures, the launcher's assets and the app icon are exported from it.

| Folder | Contents |
| --- | --- |
| `alyngame/` | The AlynGo mark (`alyngo-mark-1.svg`, from alyngo.com) and its renders; the AlynGame lockup (`alyngame-mark.png`) and its frame |
| `drafts/` | Draft candidates shown to the owner before finals |
| `loading/`, `menu/` | Loading-screen and main-menu masters, variants a, b and c |
| `launcher/` | The launcher's full-window background |
| `wordmark/`, `emblem/` | The Hedgefire wordmark and emblem (transparent PNG) |
| `icon/` | The app icon (`hedgefire.ico`) and its masters |
| `intro/` | The intro's two scenes from the house video server (`mark-scene.mp4`, `title-scene-motion.mp4`), the title scene's still, and `intro.json`; the build is described in `docs/intro.md` |

## Layout

- Loading masters keep their figures in the upper two thirds; `scripts/export-branding.py`
  darkens the lower band under the engine's white loading label and legal text and places the
  wordmark per variant over open sky (`LOADING_MARKS`), inside the central 75 % that the 4:3 crop
  keeps.
- Menu masters keep the upper left calm for the title logo and put their figure in the centre
  right, between the title and the live navigation menu at the lower right.

## Rules

- Images come from the house image server (ai-image-engine). Bring each one in with
  `python scripts/import-art.py SOURCE.png DESTINATION.png`: the server writes the calling
  machine's name into a PNG text chunk and its JSON sidecar, and the import drops both while
  keeping the pixels byte for byte. The sidecar keeps prompt, model, seed, size and options.
  Clips from the house video server come in the same way (`SOURCE.mp4 DESTINATION.mp4`): remuxed
  without metadata, with a sidecar of prompts, model, seed and settings.
- Neither model draws a brand: the AlynGame lockup is composed from the AlynGo mark and Satoshi
  Black by `scripts/build-intro.py mark` (the font's licence does not allow keeping it here; the
  lockup PNG is the master), and the intro overlays both marks from their PNGs.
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
