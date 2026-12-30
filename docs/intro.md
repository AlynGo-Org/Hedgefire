# Start-up intro

The 15-second film tells Hedgefire's story in six shots of the hedgerow fighting in Normandy,
June 1944 (the owner chose this scenario, "through the hedgerows", on 2026-11-27):

1. The AlynGame mark rises out of embers and smoke, and a glint crosses it.
2. A flight of P-47 Thunderbolts sweeps low over the bocage at sunrise.
3. An American squad lies pinned behind a hedgerow while machine-gun tracers shred it.
4. A Sherman with hedge-cutter prongs smashes through the hedge, with the squad beside it.
5. A Panzer IV fires from an orchard.
6. The squad advances past a burning hedge as Company of Heroes above Hedgefire lands with a warm
   flash.

Each cut has its sound:

- A riser and a low hit lead into the first cut.
- The orchestral score swells on the Panzer's blast.
- A deeper hit sounds as the title lands, and the film fades to black.

There is no dialogue. See `docs/hedgefire-design.md`, section 8. It replaces the map-to-field film
of 2026-11-22, which was never released and which the owner disliked.

## How it was made

- **Storyboard:** Codex drew one keyframe per shot in the art direction (bright daylight, war-film
  realism, no markings but the Sherman's white star). The first Sherman frame was the reference for
  the others. Frames and prompts are in `design/hedgefire/intro/hedgerows/<shot>.png` and `.json`.
- **Motion and sound:** the house video server animated each keyframe with MiniMax H3 (5 s at
  1344×768 and 24 fps, with sound), in `<shot>-shot.mp4` with their prompts and seeds.
  - The Panzer shot starts from an edit of its keyframe a moment before the gun fires. The first
    take started on the flash, and the model dropped the flash within a frame.
  - In the shot under the title, the edit starts at 0.95 s, after a pink streak the model drew
    above the tank.
- **Score:** LTX-2.5 made 15 s of orchestral war-film music, of which only the sound is kept
  (`score.m4a`). Its swell starts 0.4 s into the film so that it lands on the Panzer's blast.
- **Edit:** `design/hedgefire/intro/intro.json` sets each shot's stretch of its clip and its sound
  level, and the score's level and start. `scripts/film_intro.py` renders the master:
  - hard cuts at 29.97 fps, a light vignette, and a fade from and to black;
  - the AlynGame mark (`alyngame/alyngame-mark.png`) over the first shot, and the title lockup
    (`wordmark/title-lockup.png`) over the last, both composited from their exact PNGs;
  - the shots' own sound, the score and the synthesized accents, levelled to -16 LUFS.

## How the game plays it

- `mod/Hedgefire.module` lists `Hedgefire\Movies` as the first movie folder, before the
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
  `Engine\Archives\Engine.sga`; `build-intro.py` extracts it into the git-ignored `local/reference/`
  when missing) with its one length-prefixed name changed to `IntroMovies\alyngame`; it plays
  `Hedgefire/Data/sound/wav/intromovies/alyngame.smf`, which is an `fssm` header (version 1, value
  2) followed by an MP3 stream, as the stock files are. The owner heard it in game on 2026-11-14.
- The intro plays only without `-nomovies`. `Start-Mod.cmd` and the launcher start the game
  without it; the harness adds it except with `--movies`.

## Building it

```powershell
# Rebuild the AlynGame lockup after an edit to the studio emblem or lettering.
.\local\tools\art-venv\Scripts\python.exe .\scripts\build-intro.py mark
# Rebuild the shared two-line title and the game's title textures.
.\local\tools\art-venv\Scripts\python.exe .\scripts\export-branding.py
# Build the game files and an optional review MP4 with sound.
.\local\tools\art-venv\Scripts\python.exe .\scripts\build-intro.py build --preview local/runs/alyngame-hedgerows-preview.mp4
python .\scripts\manage.py deploy
```

`build-intro.py` encodes the game video and sound bank from the master that `scripts/film_intro.py`
renders (above), with a keyframe forced on every cut. Run the tests from `scripts` with
`..\tools\art-venv\Scripts\python.exe -m unittest test-build-intro`.

## What the engine's player accepts

The game decodes movies with its own DivX 5 decoder (`DivxDecoder.dll`) while it loads, and drops
frames under that load. Each finding below comes from an in-game probe
(`run-runtime-test.py --frontend-screens ... --movies`, run ids under `local/runs/`):

| Encoding | Result | Run |
| --- | --- | --- |
| Quality 2 (about 9 Mbit/s, 15 Mbit/s in the title), one keyframe for 6 s | Mark clean; title broken up to the end | `20261114T132529Z-frontend` |
| 4.4 Mbit/s two-pass, keyframe every 2 s | Title broken from the cut to the next keyframe | `20261114T133113Z-frontend` |
| As above with B-frames (the stock files use packed B-frames, which ffmpeg cannot write) | Glitches in the mark, ghosted letters in the title | `20261114T133403Z-frontend` |
| No B-frames, keyframe every 0.5 s, 4.5 Mbit/s cap, 500 kbit buffer | Clean except one frame at the dip to black between the parts | `20261114T133628Z-frontend`, `20261114T133831Z-frontend` |
| The same with a hard cut instead of the dip to black | All 29 captures from 22 s to 36 s clean | `20261114T134109Z-frontend` |
| New title and studio artwork with the same encoder settings | Access violation in the DivX decoder during the title scene on both starts | `20261121T221410Z-frontend`, `20261121T221935Z-frontend` |
| New artwork with zero-motion prediction | Both runs played through the intro and reached the front end | `20261121T222120Z-frontend`, `20261121T222251Z-frontend` |
| Map-to-field film with zero-motion prediction | Both shots played through; moving foliage and road edges lost detail | `20261121T231244Z-frontend` |
| Map-to-field film encoded with Xvid | Both shots, the fade and the loading screen played through; the landscape retained more detail | `20261121T231758Z-frontend` |
| Hedgerows film, Xvid, a keyframe on every cut | Played through to the title and the fade on both starts, clean, no stock logo, no decoder fault. The first shot ran slow while the game loaded (5 and 7.5 s instead of 2.8 s, embers still moving), then every shot at speed | `20261127T115540Z-frontend`, `20261127T115730Z-frontend` |

The current `encode_avi` uses Xvid to write MPEG-4 tagged `DXGM` at 1280×720 and 29.97 fps.
It uses two passes with a target of 4 Mbit/s (cap setting 4.5 Mbit/s, 500 kbit buffer),
no B-frames, a keyframe interval of 15 frames and a forced keyframe at every cut. The AVI
carries stereo MP3 at 160 kbit/s and 48 kHz. The stock intros run at about 4 Mbit/s too.

## Checking it

- Start-up timing varies: with movies, the window is not capturable until 22 to 42 s (slower on
  a cold disk cache), and the intro starts soon after. Capture every 0.5 s over the window, for
  example `--frontend-screens 22,22.5,...,36 --movies`, and look at every frame: the mark, the
  cut, the title, and no stock logo.
- The start-up check (`--boots 20`) runs with `-nomovies`; the intro runs above count as movie
  starts.
- **Timing with sound.** The harness still starts silently by default. With `--frontend-screens`, `--movies` and `--sound`,
  align a process-only recording with `start_utc` and the actual `before` and `after` times of each capture in `result.json`.
  The requested time alone can be misleading while the engine is busy. A muted application can produce an entirely silent recording.
  In that case the frames alone cannot establish synchronisation.
  On 2026-11-14 a normal start (full screen, sound on) showed its window only
  after about 100 s, against 22 to 42 s for the harness's windowed start.
  The hedgerows film's mix was checked without listening: its spectrogram shows the riser into the
  first cut, the hit on it, the machine-gun bursts, the blast, the score's swell and the title hit
  where the edit puts them, at -14.9 LUFS with peaks at -1.6 dBFS. Whether the generated score
  sounds good needs the owner's ears.
- **Sound and picture during load.** Earlier silent probes suggested a delay of 2 to 5 seconds. In the
  windowed run `20261230T194019Z-frontend`, the game processed sound while its Windows session stayed muted.
  The first 90 capture requests preceded the window, so the harness marked the run incomplete. It then
  captured 103 frames. The session peak envelope aligned with the installed intro at about 133 s after
  launch (correlation 0.84). Compare each matched movie frame with the midpoint of its actual capture.
  Of the frames with a grayscale RMS error under 25 and capture duration at most 1 s, 20 matched the film.
  The estimated sound lead ranged from −0.04 to +0.26 s with a median of +0.10 s. Zero was within
  every capture interval. This run showed no multi-second drift. Keep the existing timing pending
  the owner's listening check during a normal start.
- If the engine ever refuses the intro, the fallback in design section 8 applies: start with
  `-nomovies` (the launcher's `skip_movies`) and keep the intro as a file.
