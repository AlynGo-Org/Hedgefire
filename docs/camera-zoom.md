# Camera controls

## Panning in a match

Either set of keys moves the camera. The unit commands that previously needed a
single W, A, S or D use Alt with that same letter. The available orders depend
on the selected unit, army and menu.

| Direction | Camera keys | Order shortcut | Examples |
|---|---|---|---|
| Up | W or Up | Alt+W | Barbed wire, cut wire |
| Left | A or Left | Alt+A | Attack |
| Down | S or Down | Alt+S | Sandbags, mortar smoke |
| Right | D or Right | Alt+D | Unload, hold fire |

Ctrl+A and Ctrl+D remain the attack and defence signals. Shift remains available
for queued orders. Type normally in chat. The camera does not use a Windows key
remapper or change the player's profile.

The order bindings come from the installed game's `game/keydefaults.lua`.
Of 561 assignments, 94 use a single camera letter (16 W, 16 A, 41 S and 21 D).
There are no existing Alt combinations in that table. HedgefireMod reads the
game's parsed combination before assembling the command and its label. Only a
single matching key acquires the Alt prefix. Existing combinations are preserved.

The executable checks the current mod name through `ActiveMod`, using the same
wide name as `FindMod`. The lobby's setup object is unavailable during play.
The match camera compares its original four pan actions against a temporary
arrow event. A direction remembers the arrow and letter in separate bits until
each is released. Only the camera sees the alias, after the UI has handled chat.

The `camera_pan` case in a US skirmish measured four stationary letters
before the change (`20261231T132634Z`). The clean build passed 17 checks
in `20270101T104357Z`. Each letter followed the corresponding arrow.
Typing D in an unsent chat draft left the camera still and all six passengers
aboard the selected M3. Alt+D unloaded the M3. All four modified letters
left the camera still. The case uses posted messages to the test game's own
window. It does not exercise each of the 94 orders separately.

## Zoom range

Requested on 2026-11-07: a 1.5x mouse-wheel zoom range. Settings: `config/camera.json`.

| Setting in `Data\camera.lua` | Vanilla | Hedgefire |
| --- | --- | --- |
| `DistMax` (farthest zoom-out distance, metres) | 40 | 60 |

Nothing else changes: closest zoom (`DistMin`), wheel speed, default height (35),
angles and far clipping (3600) keep their vanilla values.

## How it is applied

The original file is in `Engine\Archives\Engine.sga`. `Hedgefire.module` searches
`Hedgefire\Data` (`data:common:01`) before `Engine\Archives\Engine`
(`data:common:04`), so `mod/Hedgefire/Data/camera.lua` overrides it for this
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
