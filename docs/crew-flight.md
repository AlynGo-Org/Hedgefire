# Crew flight

When a crew-served weapon is down to one man who cannot work it alone, the stock game abandons the
weapon and kills him. In Hedgefire he leaves the battle instead: he runs, under the stock retreat's
protection, to the edge of the map on his own side and disappears there. A towed gun stays on the
field for any squad to crew; a carried mortar is removed when it is abandoned, as in the stock game.
Request 1 of the owner's batch of 2026-12-05 ([roadmap](roadmap.md#batch-of-2026-12-05)).

Status: **built on 2026-12-05 and verified** for every army with the batch's whole set of cases on 2026-12-07 ([roadmap.md](roadmap.md#verified-together)) (designed and
approved by the owner on 2026-12-05); the owner's manual test is pending; not released (releases
are on hold). The plan: [plans/2026-12-05-request-batch.md](plans/2026-12-05-request-batch.md),
Task 3.

## Decisions (owner, 2026-12-05)

- Every squad whose last man is killed automatically changes; found in the whole game.
- He flees to the point of the map edge nearest his own base.
- He cannot be selected or commanded by his owner; he has the stock retreat's protection (double
  speed, half the chance to be hit, no suppression); enemies may still shoot him.
- At the edge he disappears and his population is freed; the weapon stays abandoned on the field (a
  towed gun does; the engine removes an abandoned carried mortar, in the stock game too).
- Every army and the AI. A spotter whose sniper died flees the same way
  ([sniper-spotter.md](sniper-spotter.md)).

## The stock behaviour

Read in `reference/vanilla` and measured in game (`probe_batch_feasibility`):

- A team weapon entity's `team_weapon_ext.role_list` marks roles `required`. With two required roles
  (gunner and loader) the weapon is abandoned when one man is left, and its
  `on_abandon_action.critical_actions` run: 22 of the 43 stock team weapons need two men and use
  `critical_action\make_dead`, which kills him. They are every mortar, anti-tank gun and howitzer,
  the Nebelwerfer, the 88 and the Bofors, with campaign variants (the list is in
  `config/crew-flight.json`, written by the build); Hedgefire's heavy mortar, a copy of the US
  mortar, is the 23rd, and since 2026-12-06 the thirteen of Blitzkrieg's guns on the shops' heavy
  weapons page that need two men join them ([blitzkrieg-weapons.md](blitzkrieg-weapons.md)): 36 in all.
- Heavy machine guns (MG42, M1917, Vickers) also use `make_dead` but have one required role, so they
  fire on with one man. The Flakvierling and three campaign 88s use `no_action`. None of these
  changes.
- An abandoned towed gun stays on the field, nobody's, for any squad to crew; an abandoned carried
  mortar is removed: none was left by a stock crew that died (`crew_flight`, run
  `20261205T193851Z`), nor by a crew killed to the last man here, and nothing was left on the ground
  in its place (run `20261205T203233Z`, stage W).
- The crews of towed guns and their capture squads (53 of the 73 squads the rule watches) have no
  `squad_retreat_ext`: `Cmd_Retreat` leaves them standing (`crew_flight`, run `20261205T194405Z`).
- A squad that crewed a captured gun (`Cmd_CaptureTeamWeapon`: Riflemen became a
  `heavy_weapon_capture_squad_at_gun` of three men and the gun) is turned back by the engine into a
  squad of its men's own type when it abandons the gun: its last man became a one-man Riflemen squad
  (run `20261205T200517Z`).
- The engine ignores the selectable flags on the Pak 38's crew: `Misc_SetSquadSelectable` and
  `Misc_SetEntitySelectable` were both taken, and the man could still be selected (run
  `20261205T202054Z`); on the mortar teams' and the US and British guns' crews they hold.
- Measured (run `20261205T152300Z`): a US mortar team that lost two of its three men disappeared at
  once, its last man killed. A campaign 88 whose weapon uses `no_action` (`88_flak_squad_sp_m01`) kept
  its last crewman as a one-man squad without the gun, and he obeyed a move order (31 m in 8 s).
- Measured (run `20261205T152626Z`): a retreat ordered to a point (`Cmd_Retreat(group, position)`,
  stock `scar/command.scar`) keeps the retreat state (`Squad_GetActiveCommand` 11) and its speed:
  19.4 m in 4 s against 11.6 m for a plain move. The stock retreat's modifiers give double speed, half
  the received accuracy and no received suppression (`squad_retreat_ext.modifiers`).

## Design

### Data

`scripts/build-crew-flight.js` reads every stock team weapon entity and writes, for each one whose
`on_abandon_action` holds `make_dead` while two or more roles are required, an override with
`no_action` in its place; Blitzkrieg's team weapons that Hedgefire copies
([blitzkrieg-weapons.md](blitzkrieg-weapons.md)) get the same. It records the weapons and the squads
that carry them in `config/crew-flight.json`, which the SCAR rule reads through its generated
constants: every squad blueprint with one of them in a loadout row (117 since Blitzkrieg's guns
joined on 2026-12-06, 65 before, capture squads among them), and every other capture squad that the
weapons name (`team_weapon_ext.capture_squad_blueprint_*`, 11; 8 before). A capture crew that abandons
its gun turns back into its men's own squad type (measured), so its last man stays with his player as
a one-man squad; the listing only covers one that would not. `build-elite-mortar.js` applies the same
layer (`scripts/lib/crew-flight.js`) to Hedgefire's heavy mortar, and `build-blitzkrieg-weapons.js`
to Blitzkrieg's guns. `--check` verifies that every listed weapon is overridden, that nothing else in the file
changed, and that no team weapon in the mod source kills on abandon.

### The SCAR rule

One rule, `hedgefire_crew_flight`, in Hedgefire's copy of `scarutil.scar` beside the existing rules
(template `scripts/templates/crew-flight.scar`), run every 0.5 s under `pcall`, as the project's
SCAR rules are:

1. **Left alone.** A squad of a listed blueprint that holds no entity of its team weapon and has at
   least one man alive (the weapon was abandoned). A squad that never had its weapon is not one.
2. **Away.** The target is the point on the map's edge (`World_GetWidth`, `World_GetLength`, centre
   at the origin, as stock `scar/moreutils.scar` clamps positions) nearest the owner's starting
   position (`Player_GetStartingPosition`), moved 3 m inside. The rule makes the squad unselectable
   (`SGroup_SetSelectable(group, false)`, as stock `scar/command.scar` does) and orders
   `Cmd_Retreat(group, target)`. A squad without a retreat extension (a towed gun's crew, which
   `Cmd_Retreat` leaves standing) gets the stock retreat's own modifiers from SCAR instead (posture
   speed +2 and half the received accuracy on each man, no received suppression and no reactions on
   the squad, `Modifier_Create`, as stock `scar/modifiers.scar` applies modifiers) and a move to the
   target (`Cmd_Move`); the build lists these squads from the data (ruling, 2026-12-05).
3. **Kept on the way.** While he is not retreating (the stock `Squad_IsRetreating`, which asks
   `Squad_HasActiveCommand` before `Squad_GetActiveCommand`: the second alone is fatal on a squad
   without a command, [runtime-testing.md](runtime-testing.md)), or for a moving crewman whenever he
   stands still or has not come closer since the last
   tick (`Squad_IsMoving`, his distance to the target), the order is given again, so neither his
   owner's AI nor any order stops him; this also covers the Pak 38's crewman, whom the engine leaves
   selectable.
4. **Gone.** Within 6 m of the target, when he has not come 1 m closer in 10 s (the edge's last
   reachable point is short of the target), or after 90 s on the way, `Squad_Destroy`. If he dies on
   the way, nothing more happens.
5. **Left alone by the other rules.** A fleeing squad carries the rule's mark, and the smart retreat
   ([smart-retreat.md](smart-retreat.md)), the Replacement Depot's refill
   ([base-reinforcement.md](base-reinforcement.md)) and the reserves count
   ([game-options.md](game-options.md)) pass it over, so nobody turns him toward a building or gives
   him new crewmen on his way out.

### What the player sees

The last man stays a soldier on the field, running toward his own side with the retreat's flag and
speed (a towed gun's crewman moves, under the retreat's modifiers); he cannot be selected (the Pak
38's crewman can be, but an order given him is replaced within half a second), and the squad leaves
the selection panel when it was selected. A towed gun stands where it was, abandoned, and any squad
can crew it as in the stock game; a carried mortar is removed, as in the stock game.

## Approaches considered

| Approach | Verdict |
| --- | --- |
| `no_action` in the data and a SCAR rule for the flight (chosen) | The survivor exists and obeys orders (measured); a SCAR retreat to a point keeps the retreat's protection (measured) |
| A critical `retreat_action` in `on_abandon_action` | It retreats to the HQ types, not to the map's edge, and nothing would make him disappear |
| Keep `make_dead`, spawn a runner in his place | A new squad, not the man who served the gun; his veterancy and decorations lost |

## Verification
The owner played the manual scene on 2026-12-07 (US, 58 minutes) and raised nothing.


- Determinism (Task 15, 2026-12-06): `scripts/templates/crew-flight.scar` read against the [multiplayer rule](blitzkrieg-architecture.md#rules-for-future-features):
  players by index, squads in the engine's order, tables keyed by game IDs, no random numbers;
  nothing departs.
- Regression set (Task 15, 2026-12-07): this feature's cases passed with every other case on the
  final deployment; the runs are listed once, in [roadmap.md](roadmap.md#verified-together).
- `crew_flight` (`tests/runtime/cases/`), each army: a mortar team and an anti-tank gun reduced to
  one man. Checked: the rule takes him; he lives, alone, without the weapon; the mortar man cannot be
  selected and retreats (state 11), the gun's crewman moves; an order from his player to go elsewhere
  does not hold; he runs for his side's edge faster than the army's rifle squad walks; he is gone
  within 70 s and the population falls; the gun stands where it was, nobody's; a rifle squad crews
  the abandoned gun and, cut to one man, that crew's last man is a one-man rifle squad his player
  commands; a machine-gun team reduced to one man keeps its gun and fires; the opponent's AI mortar's
  last man flees and is gone. Final runs, all passing: `20261205T203233Z` (US, 27 checks),
  `203340Z` (Wehrmacht, 27), `203446Z` (British, 25; their machine guns are emplacements),
  `203551Z` (Panzer Elite, 27). In 4 s at full run the men covered 22.9 to 29.9 m, the rifle squads
  9.7 to 15.5 m walking. On the stock data the same case failed at once: the mortar's and the gun's
  last men died (run `20261205T193851Z`).
- Blitzkrieg's team weapons (2026-12-06, [blitzkrieg-weapons.md](blitzkrieg-weapons.md)): `blitzkrieg_teams`
  cuts every team made on a heavy weapons page to one man; the last man of each of the thirteen guns that
  need two left it and fled, and the machine guns' last men kept theirs. US `20261206T150128Z`, British
  `151123Z`, Wehrmacht `151807Z`, Panzer Elite `161811Z`, no failure.
- Data: `build-crew-flight.js --check` and every other build's `--check`; `verify-elite-mortar.js`;
  `manage.py check`.
- Regressions: `elite_mortar_recruitment` (`20261205T203859Z`, 6 checks), `base_reinforcement_hq`
  (`203957Z`, 26), `squad_weapons_capacity` (`204101Z`, 10), `smoke --race axis` (`204224Z`, 3).
- Start-up: 20 of 20 starts without a crash with the 22 weapon overrides deployed
  (`20261205T204318Z-boots`).
- By hand: the manual scene `tests/runtime/play/crew_flight.scar` (its squads checked in place for
  the US and the British before it was handed over), LAN and campaign.
