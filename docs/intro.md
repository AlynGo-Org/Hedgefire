# Start-up intro

The 15-second film shows the siege of a Norman town in June 1944. The owner asked for it on
2026-12-30: infantry, tanks and other arms surround a town and enter it, in the khaki, black smoke
and amber fire of the menu, loading and launcher pictures. A broken church tower stands in every
shot and is nearer each time.

| Film | Shot | What happens |
| --- | --- | --- |
| 0.0–3.6 s | `town` | The AlynGame mark over black smoke and embers; the smoke opens on the burning town and on the men and the tank that besiege it |
| 3.6–5.4 s | `guns` | Four M2A1 howitzers fire at the town one after the other, two fighters pass over |
| 5.4–7.8 s | `wall` | A Sherman with hedge-cutter prongs breaks through the town wall, infantry behind it |
| 7.8–9.6 s | `street` | A squad goes up a burning street beside its tank and takes cover from a machine gun |
| 9.6–12.0 s | `tiger` | A Tiger turns its gun on the camera and fires; the flash fills the frame |
| 12.0–15.0 s | `square` | Out of the white, men and tanks enter the square before the church; Company of Heroes above Hedgefire lands with the last chord |

There is no dialogue. The Americans attack and the Germans defend (the owner's choice). See
`docs/hedgefire-design.md`, section 8. The film replaces the hedgerow film of 2026-11-27, whose bright
daylight did not match those pictures and in which hardly anything moved.

## How it was made

Everything lies in `design/hedgefire/intro/siege/`, each file with a `.json` beside it that holds its
prompt, model and references.

- **Pictures:** each shot starts from a still the owner approved (`<shot>.png`; the first shot goes
  from `smoke.png` to `town.png`). The town came first and fixes the tower, the light and the colours;
  the wall fixes the Sherman and the men. Codex drew the first ones, GPT Image 2.6 on Higgsfield the rest.
  Two were corrected before any clip was made: howitzers with barrels that gun never had, and a tank that
  faced the wrong way.
- **Motion and sound:** Happy Wan on Higgsfield animated each still once (`<shot>-shot.mp4`, 4 to 5 s,
  1280×720, 24 fps, with sound). Its prompts follow the model's guide: one camera move a shot, cause
  before effect, counts and screen direction fixed, every sound named. All six are first tries. The film cost
  59.13 credits: clips 50, pictures 8, music 1.13.
- **Score:** two cues by Sonilo Music (`score.json`). The siege cue runs at 100 beats a minute, and the
  cuts lie on its beats; it stops before the Tiger fires. The final chord comes with the title.
- **Edit:** `design/hedgefire/intro/intro.json` names each shot's stretch of its clip, its sound level,
  the flash between two shots and the times of the studio mark. `scripts/film_intro.py` renders the master:
  - 24 fps, the clips' own rate, so that no frame is shown twice; a light vignette; a fade from and to black;
  - 16 black rows at the top and at the bottom (1.85:1), for the reason [below](#what-the-engines-player-accepts);
  - the AlynGame mark (`alyngame/alyngame-mark.png`) over the first shot, and the title lockup
    (`wordmark/title-lockup.png`) over the last, both composited from their exact PNGs;
  - the shots' own sound, the score and the synthesized accents, levelled to -16 LUFS by one gain. A levelling
    that follows the sound lifted the quiet opening by 14 dB and the cannon shot by 2.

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
# Build the game files and an optional review MP4 with sound (about a minute).
.\local\tools\art-venv\Scripts\python.exe .\scripts\build-intro.py build --preview local/runs/intro-preview.mp4
python .\scripts\manage.py deploy
```

`build-intro.py` encodes the game video and sound bank from the master that `scripts/film_intro.py`
renders (above), with a keyframe forced on every cut. The same sources give the same bytes. The
tests: `python .\tests\scripts\run.py build_intro`.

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
| Hedgerow film, Xvid, a keyframe on every cut | Played through to the title and the fade on both starts, clean, no stock logo, no decoder fault. The first shot ran slow while the game loaded (5 and 7.5 s instead of 2.8 s, embers still moving), then every shot at speed | `20261127T115540Z-frontend`, `20261127T115730Z-frontend` |
| Siege film, Xvid, 24 fps, a keyframe every 0.5 s | Clean from the first shot to the title, in its 15 s, no stock logo. But 5.7 s into the film the player stopped renewing the lowest eight or nine rows, which kept an old strip of picture. The hedgerow film shows the same (`20261230T194019Z-frontend`) | `20261230T221123Z-frontend` |
| The same with 16 black rows at the top and at the bottom | Clean, and the lowest rows are black in every picture of the film: 38 in a release's game folder, 22 in the installed game | `20261230T221924Z-frontend`, `20261230T231316Z-frontend` |

The current `encode_avi` uses Xvid to write MPEG-4 tagged `DXGM` at 1280×720 and 24 fps, the rate
of the generated clips and of the stock films of the campaign (`WW2\Movies\CXP2_*.avi`).
It uses two passes with a target of 4 Mbit/s (cap setting 4.5 Mbit/s, 500 kbit buffer),
no B-frames, a keyframe interval of 12 frames and a forced keyframe at every cut. The AVI
carries stereo MP3 at 160 kbit/s and 48 kHz. The stock intros run at about 4 Mbit/s too.

## Checking it

- Run `python scripts/run-runtime-test.py --frontend-screens auto --movies` for the siege film.
  The window can take more than three minutes to appear and the movie can start another 16 seconds
  later. The check allows `--timeout` seconds for the window (default 300), then up to 90 seconds to
  find the film. It asks for a window-only picture twice a second, less often if capture takes longer.
  The check needs the existing `local/tools/ffmpeg/ffmpeg.exe`. It reads only the picture track of the
  installed 15-second film, and compares luminance at 24 by 14 cells with eight samples per film second.
  Frames with too little contrast or a grayscale RMS error of 25 or more count as outside the film.
  The check looks for the opening, an intermediate shot and the title, then two seconds outside the film.
  Inspect the saved pictures for cuts, missing elements or unexpected logos. Numeric schedules remain
  relative to process start.
- On 2027-01-01 the silent check `20270101T104211Z-frontend` waited 44.3 seconds for the
  window and identified 29 film pictures from 0.25 to 14.75 seconds. Replaying the saved
  pictures and capture times of the busy start `20261230T231316Z-frontend` matched 22 from
  0.5 to 14.5 seconds after a 76-second wait for the window. Both sets show the opening mark
  and closing title. A simulated missing window reports its timeout and closes only the test process.
- The start-up check (`--boots 20`) runs with `-nomovies`; the intro runs above count as movie
  starts.
- **Timing with sound.** The harness still starts silently by default. With `--frontend-screens`, `--movies` and `--sound`,
  align a process-only recording with `start_utc` and the actual `before` and `after` times of each capture in `result.json`.
  The requested time alone can be misleading while the engine is busy. A muted application can produce an entirely silent recording.
  In that case the frames alone cannot establish synchronisation.
  On 2026-11-14 a normal start (full screen, sound on) showed its window only
  after about 100 s, against 22 to 42 s for the harness's windowed start.
  The siege film's sound was measured while it was made, not listened to: -16.1 LUFS with a peak of
  -1.3 dBFS. The owner accepted the finished film on 2026-12-31.
- **Sound and picture during load.** Earlier silent probes suggested a delay of 2 to 5 seconds. In the
  windowed run `20261230T194019Z-frontend`, with the hedgerow film, the game processed sound while its Windows session stayed muted.
  The first 90 capture requests preceded the window, so the harness marked the run incomplete. It then
  captured 103 frames. The session peak envelope aligned with the installed intro at about 133 s after
  launch (correlation 0.84). Compare each matched movie frame with the midpoint of its actual capture.
  Of the frames with a grayscale RMS error under 25 and capture duration at most 1 s, 20 matched the film.
  The estimated sound lead ranged from −0.04 to +0.26 s with a median of +0.10 s. Zero was within
  every capture interval. This run showed no multi-second drift. The siege film has not been measured
  this way. Keep the existing timing pending the owner's listening check during a normal start.
- If the engine ever refuses the intro, the fallback in design section 8 applies: start with
  `-nomovies` (the launcher's `skip_movies`) and keep the intro as a file.
