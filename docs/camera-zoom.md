# Camera zoom range

Requested on 2026-11-07: a 1.5x mouse-wheel zoom range. Settings: `config/camera.json`.

| Setting in `Data\camera.lua` | Vanilla | Hedgefire |
| --- | --- | --- |
| `DistMax` (farthest zoom-out distance, metres) | 40 | 60 |

Nothing else changes: closest zoom (`DistMin`), wheel speed, default height (35),
angles and far clipping (3600) keep their vanilla values.

## How it is applied

The original file is in `Engine\Archives\Engine.sga`. `Hedgefire.module` searches
`Hedgefire\Data` (`data:common:01`) before `Engine\Archives\Engine`
(`data:common:04`), so `workspace/Hedgefire/Data/camera.lua` overrides it for this
mod only. The plain game and other mods keep the original camera. This is engine
configuration, not a SCAR script.

`scripts/set-camera-zoom.js --write` extracts the original from the installed
archive, changes only the configured lines and asserts that every other line is
identical. `--check` verifies the source copy. Deploy with `manage.py deploy`.

## Runtime acceptance

- Start a match and zoom out fully with the wheel: the camera should go about 1.5x
  higher than before.
- Whether the engine reads the override from the mod folder must be confirmed in
  the game. If the zoom is unchanged, the engine reads this file outside the mod's
  data search path.
- Farther zoom shows more terrain at once and may lower the frame rate on large maps.
- The camera is a local setting, so LAN peers do not need to match it, but they
  normally share the same mod files anyway.
