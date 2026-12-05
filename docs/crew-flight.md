# Crew flight

When a crew-served weapon is down to one man who cannot work it alone, the stock game abandons the
weapon and kills him. In Hedgefire he leaves the battle instead: he runs, under the stock retreat's
protection, to the edge of the map on his own side and disappears there, and his weapon stays on the
field for any squad to crew. Request 1 of the owner's batch of 2026-12-05
([roadmap](roadmap.md#batch-of-2026-12-05)).

Status: **designed and approved by the owner on 2026-12-05** (after the agent's review and the owner's). Not built yet; the plan: [plans/2026-12-05-request-batch.md](plans/2026-12-05-request-batch.md).

## Decisions (owner, 2026-12-05)

- Every squad whose last man is killed automatically changes; found in the whole game.
- He flees to the point of the map edge nearest his own base.
- He cannot be selected or commanded by his owner; he has the stock retreat's protection (double
  speed, half the chance to be hit, no suppression); enemies may still shoot him.
- At the edge he disappears and his population is freed; the weapon stays abandoned on the field.
- Every army and the AI. A spotter whose sniper died flees the same way
  ([sniper-spotter.md](sniper-spotter.md)).

## The stock behaviour

Read in `reference/vanilla` and measured in game (`probe_batch_feasibility`):

- A team weapon entity's `team_weapon_ext.role_list` marks roles `required`. With two required roles
  (gunner and loader) the weapon is abandoned when one man is left, and its
  `on_abandon_action.critical_actions` run: 34 stock weapons use `critical_action\make_dead`, which
  kills him. They are every mortar, anti-tank gun and howitzer, the Nebelwerfer, the 88 and the
  Bofors, with campaign variants (the list is in `config/crew-flight.json`, written by the build).
- Heavy machine guns (MG42, M1917, Vickers) have one required role and fire on with one man. The
  Flakvierling and three campaign 88s use `no_action`. None of these changes.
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
constants: every squad blueprint with one of them in a `sync_weapon` loadout row, and every capture
squad that the weapons name (`team_weapon_ext.capture_squad_blueprint_*`, whose `sync_weapon` row
names no weapon), so a weapon crewed again by another squad behaves the same. `--check` verifies that
every listed weapon is overridden, that nothing else in the file changed, and that no other team
weapon kills on abandon.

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
   `Cmd_Retreat(group, target)`.
3. **Kept on the way.** While he is not retreating (`Squad_GetActiveCommand` is not the retreat
   state), the order is given again, so neither his owner's AI nor any order stops him.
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
speed; he cannot be selected, and the squad leaves the selection panel when it was selected. His
weapon stands where it was, abandoned, and any squad can crew it as in the stock game.

## Approaches considered

| Approach | Verdict |
| --- | --- |
| `no_action` in the data and a SCAR rule for the flight (chosen) | The survivor exists and obeys orders (measured); a SCAR retreat to a point keeps the retreat's protection (measured) |
| A critical `retreat_action` in `on_abandon_action` | It retreats to the HQ types, not to the map's edge, and nothing would make him disappear |
| Keep `make_dead`, spawn a runner in his place | A new squad, not the man who served the gun; his veterancy and decorations lost |

## Verification

- `crew_flight` (new case), each army: a mortar and an anti-tank gun reduced to one man; checked: he
  lives, cannot be selected, retreats (state 11) toward his own side's edge at the retreat's speed,
  disappears there, and the population falls; the weapon is abandoned and a second squad crews it.
  An enemy squad on his path fires at him. A machine-gun team reduced to one man still fires.
- AI: the opponent's mortar reduced to one man flees the same way.
- Data: `build-crew-flight.js --check`; `manage.py check`; the start-up check (`--boots 20`), since
  34 entity files change.
- By hand: the manual scene `crew_flight` (`tests/runtime/play/`), LAN and campaign.
