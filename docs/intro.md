# Start-up intro

The game starts with the AlynGame mark over smoke and embers, then a hard cut on an impact sound
to Company of Heroes above the Hedgefire edition over a burning Normandy
hedgerow (about 10.5 s). Design: `docs/hedgefire-design.md`, section 8. Art rules and sources:
`design/hedgefire/README.md`.

## How the game plays it

- `workspace/Hedgefire.module` lists `Hedgefire\Movies` as the first movie folder, before the
  stock `WW2\Movies` and `Engine\Movies`; a descriptor there wins over the stock one of the same
  name (proved in game, below). `manage.py check` fails if a `Movies` folder exists and is not the
  first movie folder.
- `Hedgefire/Movies/OptionalIntro.lua` plays `alyngame_intro.avi` with
  `audio = "IntroMovies/alyngame"`; `RelicIntro.lua`, `ThqIntro.lua`, `NvidiaIntro.lua` and
  `DivxIntro.lua` play `blank.avi` (one black frame) with `audio = ""`, so the stock logos do not
  show.
- The engine does not play a movie's own sound track (the owner heard a silent intro on
  2026-11-14). Like the stock intros, the sound comes from the game's sound banks:
  `Hedgefire/Data/sound/intromovies/alyngame.bsc` is the stock `relic.bsc` definition (from
  `Engine\Archives\Engine.sga`; `build-intro.py` extracts it into the git-ignored `reference/`
  when missing) with its one length-prefixed name changed to `IntroMovies\alyngame`; it plays
  `Hedgefire/Data/sound/wav/intromovies/alyngame.smf`, which is an `fssm` header (version 1, value
  2) followed by an MP3 stream, as the stock files are. The owner heard it in game on 2026-11-14.
- The intro plays only without `-nomovies`. `Start-Mod.cmd` and the launcher start the game
  without it; the harness adds it except with `--movies`.

## Building it

```powershell
# Bring a clip from the house video server in without machine metadata (also stills: .png).
python .\scripts\import-art.py "<server output>.mp4" .\design\hedgefire\intro\<name>.mp4
# Rebuild the AlynGame lockup after an edit to the studio emblem or lettering.
.\tools\art-venv\Scripts\python.exe .\scripts\build-intro.py mark
# Rebuild the shared two-line title and the game's title textures.
.\tools\art-venv\Scripts\python.exe .\scripts\export-branding.py
# The intro, the blank clip and the five descriptors, from design/hedgefire/intro/intro.json.
.\tools\art-venv\Scripts\python.exe .\scripts\build-intro.py build
python .\scripts\manage.py deploy
```

The house video server (LTX-2.5, 30 fps) makes only the two scenes; `build-intro.py` overlays both
marks from their exact PNGs, finds the impact in the title scene's sound (`title_at: null` in
`intro.json`; it is at the scene's start), normalises the loudness, encodes the movie and writes the
sound bank files. Tests: `tools\art-venv\Scripts\python.exe -m unittest test-build-intro` from
`scripts`.

## What the engine's player accepts

The game decodes movies with its own DivX 5 decoder (`DivxDecoder.dll`) while it loads, and drops
frames under that load. Each finding below comes from an in-game probe
(`run-runtime-test.py --frontend-screens ... --movies`, run ids under `reports/runtime/`):

| Encoding | Result | Run |
| --- | --- | --- |
| Quality 2 (about 9 Mbit/s, 15 Mbit/s in the title), one keyframe for 6 s | Mark clean; title broken up to the end | `20261114T132529Z-frontend` |
| 4.4 Mbit/s two-pass, keyframe every 2 s | Title broken from the cut to the next keyframe | `20261114T133113Z-frontend` |
| As above with B-frames (the stock files use packed B-frames, which ffmpeg cannot write) | Glitches in the mark, ghosted letters in the title | `20261114T133403Z-frontend` |
| No B-frames, keyframe every 0.5 s, 4.5 Mbit/s cap, 500 kbit buffer | Clean except one frame at the dip to black between the parts | `20261114T133628Z-frontend`, `20261114T133831Z-frontend` |
| The same with a hard cut instead of the dip to black | All 29 captures from 22 s to 36 s clean | `20261114T134109Z-frontend` |
| New title and studio artwork with the same encoder settings | Access violation in the DivX decoder during the title scene on both starts | `20261121T221410Z-frontend`, `20261121T221935Z-frontend` |
| New artwork with zero-motion prediction | Both runs played through the intro and reached the front end | `20261121T222120Z-frontend`, `20261121T222251Z-frontend` |

The current `encode_avi` writes MPEG-4 tagged `DXGM` at 1280×720 and 29.97 fps. It uses two
passes at 4 Mbit/s (cap 4.5, buffer 500 kbit), zero-motion prediction, no B-frames, a keyframe
every 15 frames and at the cut, and MP3 at 160 kbit/s and 48 kHz. The stock intros run at
about 4 Mbit/s too.

## Checking it

- Start-up timing varies: with movies, the window is not capturable until 22 to 42 s (slower on
  a cold disk cache), and the intro starts soon after. Capture every 0.5 s over the window, for
  example `--frontend-screens 22,22.5,...,36 --movies`, and look at every frame: the mark, the
  cut, the title, and no stock logo.
- The start-up check (`--boots 20`) runs with `-nomovies`; the intro runs above count as movie
  starts.
- **Sound is not checked by the probe**: the harness starts the game with `-nosound` and captures
  carry no sound, so a change to the sound needs a person to listen in a normal start
  (`Start-Mod.cmd`). On 2026-11-14 such a start (full screen, sound on) showed its window only
  after about 100 s, against 22 to 42 s for the harness's windowed start.
- If the engine ever refuses the intro, the fallback in design section 8 applies: start with
  `-nomovies` (the launcher's `skip_movies`) and keep the intro as a file.
