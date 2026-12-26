# Smart retreat

A retreating squad goes to the nearest place where it can be reinforced, its own or a teammate's,
instead of always to the HQ; engineers still go to the HQ. Request 6 of the owner's batch of
2026-12-05 ([roadmap](roadmap.md#batch-of-2026-12-05)).

Status: **designed and approved by the owner on 2026-12-05** (after the agent's review and the owner's);
**built on 2026-12-05 and tested in game for all four armies** ([Verification](#verification)),
verified with the batch's whole set of cases on 2026-12-07 ([roadmap.md](roadmap.md#verified-together)), by
[plans/2026-12-05-request-batch.md](plans/2026-12-05-request-batch.md), Task 4. Not released
([changes.md](changes.md)); LAN and the manual scene are checked by hand. **Revision 2** (the engine
chooses the point, so the path is right from the first moment) approved and built on 2026-12-07
([below](#revision-2-the-engine-chooses-the-point)): `smart_retreat` passes for every army with the
first-decision checks; the owner's look at the path preview is pending.

## Decisions (owner, 2026-12-05)

- Targets: HQs, production buildings, British trucks while set up, houses converted to forward HQs.
  Not half-tracks, which move and are often at the front.
- A teammate's points count too, and squads may reinforce there (added if the stock game does not
  allow it).
- Engineers always retreat to the HQ: US Engineers, Wehrmacht Pioneers, British Royal Engineers. The
  Panzer Elite, who have no engineers, have no exception.
- Every army and the AI.
- Answering the design review: the Replacement Depot, which refilled short squads only around the HQ,
  refills them at every reinforcement point of its player, since retreating squads now stop at the
  nearest one ([base-reinforcement.md](base-reinforcement.md#decisions-user-2026-11-30) records the
  change).
- 2026-12-07, after playing the manual scene: the destination is right from the first moment. The
  path preview shown when Retreat is pressed and the squad's first step already lead to the chosen
  point; no correction may follow the first decision. The engine chooses the point
  ([Revision 2](#revision-2-the-engine-chooses-the-point), approved the same day).
- 2026-12-11, on the finding that a squad could stop beyond the chosen point's radius ([Where a
  retreat ends](#verification)): the engine module gives the point's position as the retreat's
  target instead of the point itself, so that the retreat ends nearer it, inside its radius with
  room to spare (chosen from three: the position, leaving it as a limit, or a short move inside
  after the retreat). Built the same day: squads stop 8 to 16 m from a point, not the 3 to 8 m of
  Revision 1's ordered retreats ([Verification](#verification)); the owner kept that result,
  declining the engine work that a 5 m stop would need (2026-12-11). Replaced on 2026-12-24 by the
  agent's own correction, for the position made small squads stop half way: the point itself is the
  target again and the retreat ends 3 to 8 m from its edge, so that the owner's aim, a stop inside
  the radius with room to spare, holds ([Where a retreat ends](#verification)).

## The stock behaviour

- A squad retreats to buildings whose unit types are in its `squad_retreat_ext.retreat_building_types`
  (stock: `hq`, `hq_wreck`, `retreat_target`); in Skirmish only HQs carry those types.
- **The engine does not pick the nearest target.** With a second HQ (`hq_2`) placed 110 m forward,
  Riflemen 50 m from the stock HQ and 71 m from the second both retreated to the second, as did
  Riflemen beside it (`probe_batch_feasibility`, run `20261205T152452Z`).
- **How the engine chooses** (read in `WW2Mod.dll` 2.602, 2026-12-07): one function,
  `0x10377E90 (Squad*, ConstTarget*) -> bool`, picks a retreat order's target when the order names
  none. It is called by the retreat state's command check (0x102B2040, which the Retreat button's
  order passes), by the retreat state itself (0x102B21D0) and by the AI (0x103A9880, 0x103AA910), so
  the path the player sees comes from it. It collects the squad owner's entities that pass
  0x10377D00 (alive, not under construction, a unit type in the squad's `retreat_building_types`),
  and only when the owner has none, those of every allied player (0x10379700 returning 2). It sorts
  them (0x1009DD90, comparator 0x1009DCC0): an entity of unit type `hq` before every other, two `hq`
  in no defined order, the others by straight-line distance from the squad. The first becomes the
  target (`ConstTarget::Reset(Entity*, 0x18)`); with no candidate, the player's fallback position
  (player +0x6E0, when +0x6EC is set), else no retreat.
- A retreat ordered to a point (`Cmd_Retreat(group, position)`) keeps the retreat state and speed
  (run `20261205T152626Z`; see [crew-flight.md](crew-flight.md#the-stock-behaviour)).
- A squad reinforces only inside the radius of a reinforcement point (`spawner_ext.reinforce_radius`;
  [base-reinforcement.md](base-reinforcement.md#measured)). Skirmish points: every HQ (25 m); the US
  Barracks, Weapons Support Center, Motor Pool, Tank Depot and Supply Yard; the Wehrmacht Quarters,
  Krieg Barracks, Sturm Armory, Panzer Command and Kampfkraft Centre; the Panzer Elite Kampfgruppe
  Kompanie, Logistik Kompanie, Panzer Artillerie Kommand and Panzerjaeger Kommand; the British HQ,
  Field Support and Armor Command trucks and the glider HQ; convertible houses (25 m); the M3, 251
  and 250 half-tracks (20 m).
- **A teammate's point counts in the stock game.** The engine's point test (`WW2Mod.dll` 2.602 at
  0x1023D3B0, called by the reinforcement check at 0x101D0725) walks every player whose team matches
  the squad owner's; measured (`probe_ally_reinforcement`, run `20261205T172619Z`, on `4p_bedum`):
  Riflemen 13 m from the teammate's HQ took the Reinforce button's order, paid 27 manpower and gained
  a man, as beside their own HQ; 146 m from every point the order was taken but charged nothing and
  added no one. `Squad_CanInstantReinforceNow` answered true in all three places, so it does not test
  the place.
- **A British truck is a point only while set up** (`probe_retreat_states`, run `20261205T210104Z`):
  it reinforces while it has `commonwealth_building_enable_spawning` and not `_enable_mobile`. The HQ
  truck spawns set up; the Field Support and Armor Command trucks arrive packed (`_enable_mobile`);
  the setup ability removes `_enable_mobile` and adds `_enable_spawning` 10 s later, and packing up
  does the reverse. A truck given `_enable_spawning` while it kept `_enable_mobile` reinforced nobody.
- **A house is a point only once converted** (run `20261205T205541Z`): a house of the tester's
  that was not converted charged nothing and added no one; converted with the stock
  `convert_ambient_building`, it keeps that upgrade and reinforced as a Barracks did (27 manpower, a
  man in 12 s).
- **A bunker is a point after the Defensive doctrine's first unlock** (`base_reinforcement_bunker`,
  run `20261207T180522Z`): `upgrade/axis_defense_01` gives every bunker of its player
  (`axis_bunker`, `axis_bunker_starting_position`) a 25 m reinforce radius through a
  `reinforce_radius_modifier`. Before it the engine refused the Reinforce button's order beside a
  bunker. It is the only upgrade in the stock data and the mod's own that gives a blueprint a radius
  (`apply_to_entity_type`); the British trucks' set-up upgrades change the truck's own radius.
- **A retreating squad takes no new order** (`probe_retreat_states`, runs `20261205T214534Z`,
  `214745Z`): once a retreat has begun, neither `Cmd_Retreat` to another point, `Cmd_Stop` (with the
  new retreat in the same tick, 0.25 s or 1 s later), `Cmd_Move`, `Squad_SetPosition` on the spot nor
  `Squad_DeSpawn` and `Squad_Spawn` turned it from the HQ; a squad that was not retreating went to the
  point. The cause is in the engine: the retreat state's command filter (`SquadStateRetreat`, vtable
  `0x104ADD74` in `WW2Mod.dll` 2.602, slot `+0x10`, the function `0x102B19D0`: `mov al, 1; ret 8`)
  swallows every command, while the move state's filter reads the command's id (`SCMD_Move` 45,
  `SCMD_Retreat` 63). With that slot returning false, a retreating squad took a retreat to a point and
  kept the retreat state, but also a move and a stop (run `20261205T215253Z`, a test module).
- **A campaign mission loads no win condition.** Both stock win conditions set `g_CheckAnnihilate`
  as they load (`scar/winconditions/zannihilate.scar`, `vptickerwin-annihilate.scar`); the stock
  scripts have no other flag that tells a mission from a lobby's game (`scar/setup.scar` only offers
  the missions' own presets). The runtime harness loads a win condition only with `--win-condition`
  (runs `20261205T205541Z`, `210004Z`; [runtime-testing.md](runtime-testing.md)).

## Design

### The SCAR rule

Since Revision 2 ([below](#revision-2-the-engine-chooses-the-point), built 2026-12-07) the rule no
longer turns retreats: it publishes the points, and the engine module chooses. One rule,
`hedgefire_smart_retreat`, in Hedgefire's copy of `scarutil.scar` (template
`scripts/templates/smart-retreat.scar`), every 0.25 s under `pcall`, in a game with a win condition:
for each player by index, `Hedgefire_ClearRetreatPoints(player)`, then
`Hedgefire_AddRetreatPoint(entity)` for each of its active points (step 2), in the engine's order. At
init, in every game, each player's entries are cleared first, so that no entry of an earlier game of
the session matches a player of this one. Without the engine module's two functions the stock
retreat stands, and the SCAR log says so once.

Until 2026-12-07 (Revision 1) the rule turned each retreat after the engine had begun it:

1. **A new retreat.** A squad that is retreating (the stock `Squad_IsRetreating`) and that the rule
   has not yet handled in this retreat. A squad of the crew flight rule ([crew-flight.md](crew-flight.md))
   is never one: its retreat leads off the map.
2. **Candidates.** The owner's and teammates' (`Player_GetTeam`) entities of the reinforcement-point
   blueprints in `config/smart-retreat.json`, written by `scripts/build-smart-retreat.js` from every
   entity blueprint with a reinforce radius, less the vehicles but the British trucks (the half-tracks
   and, since 2026-12-09, Blitzkrieg's WC54 ambulance ([blitzkrieg-vehicles.md](blitzkrieg-vehicles.md)),
   which move and are often at the front, as the owner decided for the half-tracks), and every
   blueprint that a player upgrade gives a radius: 320 points, of them 4
   British trucks, 261 houses and the 2 Wehrmacht bunkers. A British truck counts only while it has
   `commonwealth_building_enable_spawning` and not `_enable_mobile`, a house only while it has one of
   the three stock conversion upgrades, a bunker only while its player owns Upgraded Bunkers (`axis_defense_32`; the stock tree's `axis_defense_01` until 2026-12-17)
   (measured above; the bunkers were added on 2026-12-07 after the owner's manual test,
   [base-reinforcement.md](base-reinforcement.md#the-owners-manual-test-2026-12-07)). Since 2026-12-24 also the forward Airborne HQ and its
   conversion of a house, and the gliders that give themselves a radius on their player's ground (the British HQ glider, the stock Commando gliders): these count only while
   they stand in their player's territory (`territory`; `supply` where they ask for supplied territory)
   ([officers-and-retreat-points.md](officers-and-retreat-points.md)).
3. **Engineers.** Squads of the 11 engineer blueprints listed there (US Engineers, Pioneers, Royal
   Engineers and their variants) are not turned: the engine's own retreat already takes them to
   their HQ (its retreat types are the HQ's), its wreck included. Since Revision 2 each of them
   carries a mark in its squad data instead (its first retreat type once more,
   `scripts/lib/smart-retreat.js`), by which the engine module leaves them the stock choice.
4. **Nearest.** By straight-line distance from the squad. The squad is ordered
   `Cmd_Retreat(group, position)` to the target's position; the path ends at the building's edge,
   inside its reinforce radius, as the engine's own retreat ends at the HQ. If no candidate exists,
   the engine's own retreat stands.
5. **Retreat pressed again.** Players press Retreat again while a squad runs, and the engine then
   sends it to the HQ, without the retreat state ending. So while a squad retreats, the rule follows
   its distance to its point: once it is 5 m farther than the nearest it came, the rule sends it to
   the nearest point again (the agent's call, found in the review of the design: without it the
   second press would undo the rule).
6. **Done.** When the retreat ends, or the squad is gone, it is forgotten until its next retreat.

The rule runs only in a game with a win condition, that is Skirmish and LAN (the agent's call):
campaign missions are written around their own retreat points (`sp_retreat_point`, the
`retreat_target` unit type), load no win condition, and keep the stock retreat. It reads the flag
both stock win conditions set, `g_CheckAnnihilate`, at every tick. A mode of its own without a win condition
switches the rule on with `Hedgefire_SmartRetreat.mode = true`, as [Stonewall](stonewall.md) does (2026-12-26).

### The engine change

Hedgefire's engine module ([base-reinforcement.md](base-reinforcement.md#the-engine-patch)) points the
retreat state's command filter at a routine of its own (`retreat_command`,
`scripts/templates/retreat-command.asm`; the vtable slot in `config/engine-patch.json`,
`pointer_sites`): a new retreat order (`SCMD_Retreat`) is let through, so the rule's
`Cmd_Retreat(group, position)` turns a squad already retreating, and it keeps the retreat state;
every other command is swallowed as in the stock game, so a player still cannot stop or turn a
retreating squad by hand. A player who presses Retreat again sends the squad to the HQ (the engine's
own target), and the rule sends it to the nearest point again (step 5 above). Measured with the built
module (run `20261205T215646Z`): the retreat to a point turned the squad; a move and a stop order left
it running to the HQ; the rule sent a squad 35 m beyond a forward Barracks there (5.7 m from it 8 s
later).

### Revision 2: the engine chooses the point

Approved by the owner on 2026-12-07 and built the same day ([verified](#verification)). The design above
turns a retreat after the engine has begun it: the order goes out to the engine's own target (the
HQ), the path preview shows the way there and the squad takes its first steps on it, and up to a
quarter of a second later the rule sends it to the nearest point. The owner saw that correction in
the manual scene and asked that the first decision be the right one.

**Built on 2026-12-07** (plan [`plans/2026-12-07-retreat-target.md`](plans/2026-12-07-retreat-target.md);
`scripts/templates/retreat-target.asm`, engine patch version 4):

- The engine module keeps a table in its data section: up to 128 entries `{Player *owner, entity
  id}` for all players together, the id the one `EntityController::GetID` gives. Two SCAR functions
  it registers with the `Setup_` functions fill it, `Hedgefire_ClearRetreatPoints(player)` (removes
  the player's entries and makes it the owner of the next additions) and
  `Hedgefire_AddRetreatPoint(entity)`, with the binders the stock gives `Player_ClearPopCapOverride`
  and `Entity_Kill`.
- The target choice (`0x10377E90`) branches to `retreat_target`. Of the published entities that
  belong to the squad's owner or a teammate (the stock ally test, `0x10379700`), stand alive and are
  not under construction (as the stock test at `0x10377D00` asks), the one nearest the squad on the
  ground becomes the target, set as the stock sets its own (from 2026-12-11 to 24, engine patch versions 5 to 8, its
  position: [Where a retreat ends](#verification)), and the retreat state's entry (`retreat_enter`,
  `scripts/templates/retreat-approach.asm`, version 9) lets the retreat to it end nearer; the first found wins a tie, players by
  index and each player's entities in the engine's order, so every machine of a network game
  chooses the same. The stock choice stands for an empty table (a campaign mission), a squad without
  an owner or retreat data, an engineer, and when no candidate stands.
- Engineers: each of the 11 engineer squads holds its first retreat type twice
  (`scripts/lib/smart-retreat.js`, a squad layer every build that writes a squad applies; the engine
  reads the list up to its first empty entry, `0x103A11D0`). `build-smart-retreat.js --check` finds
  the mark on all 11 and on no other squad of the stock game or the mod.
- A retreat ordered to a point (`Cmd_Retreat(group, position)`, crew flight's fleeing man) never
  reaches the target choice, which picks a target only for an order that names none; the retreat
  state's command filter stays, because crew flight may order such a retreat for a squad its player
  had already retreated.

1. **The engine's choice.** Hedgefire's engine module puts a routine in front of the target choice
   (`0x10377E90`, [above](#the-stock-behaviour)). In a game where the smart retreat runs, for a squad
   that is not an engineer, the target is the nearest point, by straight-line distance from the
   squad, among the points published for the squad's owner and its allies; with none published, the
   stock choice stands. Engineers, and every game where the rule does not run (campaign missions),
   keep the stock choice.
2. **The points come from SCAR.** The smart retreat module keeps the list it already keeps (HQs,
   production buildings, British trucks while set up, converted houses; half-tracks out; the owner's
   and teammates') and publishes it to the engine through a SCAR function the engine module
   registers, as it registers the lobby options' getters ([game-options.md](game-options.md)). The
   states stay in SCAR, where they are tested; the assembly holds no list of blueprints.
3. **The rule stops turning retreats.** Steps 4 and 5 of [the SCAR rule](#the-scar-rule) go: the
   order's own target is the nearest point, and Retreat pressed again chooses again from where the
   squad stands. The rule keeps the list current; the Replacement Depot keeps reading the same
   points.
4. **Multiplayer.** The choice runs in the simulation, from a list SCAR keeps in the simulation, so
   every machine of a LAN game chooses alike (ties keep the published order).
5. **Verification.** `smart_retreat` checks that a retreating squad heads for its point from the
   first sample after the order and never gains distance to it, for every army, at a teammate's
   point, for engineers (to the HQ), past a packed British truck and an unconverted house, and for
   the AI's squads; the owner sees the path preview in the manual scene.

Left to the build: the signature of the new SCAR function and the existing binder it reuses, how
the routine tells an engineer squad (the blueprints SCAR names, or their soldiers' unit type), and
whether the retreat state's command filter ([the engine change](#the-engine-change)) is still
needed by another feature.

### A teammate's points

The stock game already reinforces a squad at a teammate's point (measured, above), so the
reinforcement code does not change; the rule only has to send the squad there.

### The Replacement Depot

Its SCAR rule ([base-reinforcement.md](base-reinforcement.md#the-hq-upgrade)) tests a short squad
against the reinforce radius of every active reinforcement point of its player, instead of the HQs
alone: it asks the retreat's module for them (`Hedgefire_SmartRetreat_Points`), so both use one list
and one state test. Unlike the retreat it also runs in campaign missions, which is why the campaign's
own HQs and points stay in the list. Cost and time per soldier stay the Reinforce button's. It passes
over two kinds of short squad that are short by design: a fleeing crewman ([crew-flight.md](crew-flight.md))
and a US sniper squad, whose spotter comes only through its button ([sniper-spotter.md](sniper-spotter.md);
the test reads `Hedgefire_SniperSpotter.sniper_bps` once that feature exists). The upgrade's help
text, the README and `changes.md` say "at every reinforcement point" instead of "near the HQ".

### Harness

The runtime launcher gets teams: `--ally-race` adds an AI teammate on the tester's team on a map with
four starts, so cases about teammates can run; and `--win-condition` loads a win condition as a lobby
does, without which the rule stays off ([runtime-testing.md](runtime-testing.md)).

## Approaches considered

| Approach | Verdict |
| --- | --- |
| A SCAR rule that turns a new retreat toward the nearest point (chosen) | A retreat to a point is measured to keep the retreat; works for teammates' buildings without changing the engine's target choice. Built, it needed one engine change after all: a retreating squad swallowed the rule's order (measured), so the retreat state now lets a new retreat order through (ruling, 2026-12-05) |
| A unit type on every reinforcement building in the squads' retreat lists | The engine does not pick the nearest (measured), so squads would run to an arbitrary one |
| Patch the engine's target choice | Chosen for [revision 2](#revision-2-the-engine-chooses-the-point) (2026-12-07): only the engine's choice makes the preview and the first step right. The objection, the list of points, their states and the teammates moving into assembly, is met by SCAR publishing the points |
| The rule turning the retreat faster (every simulation tick) | Shortens the wrong first steps, but the path preview still shows the HQ: SCAR cannot act before the engine's choice |

## Verification

- Determinism (Task 15, 2026-12-06): `scripts/templates/smart-retreat.scar` read against the [multiplayer rule](blitzkrieg-architecture.md#rules-for-future-features):
  players by index, squads in the engine's order, tables keyed by game IDs, no random numbers;
  nothing departs.
- Regression set (Task 15, 2026-12-07): this feature's cases passed with every other case on the
  final deployment; the runs are listed once, in [roadmap.md](roadmap.md#verified-together).
- `smart_retreat` (`tests/runtime/cases/`; each army with a teammate of its own army on `4p_bedum`,
  fixed starts, the annihilation win condition): a squad 55 m beyond its own forward point (US
  Barracks, Wehrmacht Quarters, Panzer Elite Kampfgruppe Kompanie, British Field Support truck set
  up) retreats there, in the retreat state and at retreat speed (7.0 to 7.5 m/s at best over 2 s,
  walking 4.7 to 4.9; the check asks 1.25 times the walk over 8 s since 2026-12-06, when 5 s and
  1.4 times failed two runs of three of an unchanged retreat), stops inside its radius and
  reinforces there; Retreat pressed twice: the same;
  beside a teammate's point, the tester's squad and a squad of the teammate's go there, and the
  tester's reinforces there (charged); a half-track 10 m away is passed over; engineers run to their
  HQ; a packed Field Support truck is passed over (the British); a house is passed over until
  converted, then taken; with the Replacement Depot, a crewman fleeing from inside a point's radius
  gets no target from the rule and is not refilled, and a short squad at the point is refilled.
  Before each retreat the case checks that its point is the team's nearest. Final runs, all passing:
  `20261205T222042Z` (US, 43 checks), `222206Z` (British, 43), `222333Z` (Wehrmacht, 43),
  `222453Z` (Panzer Elite, 40: no engineers). On the module as built before the engine change every
  stage that needs a turn failed, the squads running to the HQ (`20261205T213548Z`); with the
  crewman and engineer exceptions removed, stages 4 and 7 failed (`20261205T220436Z`). With the Depot's
  own exception removed the walking crewman was not refilled either, so the case shows the outcome,
  not that exception's own effect.
- `base_reinforcement_hq`, extended with a forward point 68 to 74 m from the HQ (each army's, the
  British truck set up): a short squad there is refilled one soldier per order, each charged. Runs
  `20261205T222608Z` (US, 31), `222714Z` (Wehrmacht, 31), `222820Z` (Panzer Elite, 31),
  `221914Z` (British, 32).
- `probe_retreat_states` (the states, the win condition flag, the engine's command filter): runs in
  [The stock behaviour](#the-stock-behaviour) and [The engine change](#the-engine-change).
- The manual scene `tests/runtime/play/smart_retreat.scar` was loaded and its squads and points
  checked in place for the US and the British (`20261205T222929Z`, `223021Z`).
- Regressions with the engine module changed: `crew_flight` US 27 (`20261205T223115Z`),
  `base_reinforcement_hold` US 35 (`223221Z`), `garrison_repair` 46 (`223336Z`); 20 of 20 starts
  without a crash (`20261205T223438Z-boots`).
- **Revision 2** (2026-12-07): `smart_retreat` reads the order's first decision after every
  retreat: for its first second, with the rule removed so that only the engine's choice is read,
  every destination the squad has must lie within the expected place's reach. On the build before
  the change the first stage's first decision went 70.1 m from the forward point, to the HQ (run
  `20261207T204415Z`). With the engine module's choice every first decision passed, in every stage:
  `20261207T204550Z` (US, 59 checks), `204721Z` (British, 59), `204854Z` (Wehrmacht, 59),
  `205020Z` (Panzer Elite, 54: no engineers); the engineers' own retreat to their HQ (stage 4)
  passed too, and so did stage 7, where the fleeing crewman's way never leads to the point. The
  engine build's tests (`scripts/test-build-engine-dll.py`, 24) cover the hook, the registration
  and the table; `build-smart-retreat.js --check` covers the engineer mark. Regressions:
  `crew_flight` US 28 (`20261207T205208Z`), British 25 (`205328Z`), Wehrmacht 28 (`205454Z`),
  Panzer Elite 28 (`20261208T093010Z`); `base_reinforcement_bunker` Wehrmacht 18 (`093130Z`);
  `base_reinforcement_hq` US 31 (`092727Z`) and British 32 (`092845Z`); 10 of 10 starts without a
  crash (`20261208T093600Z-boots`).
- **The module those runs used was not the committed template's** (found 2026-12-09 by
  `build-engine-dll.py --check`): the module committed with Revision 2 held a 462-byte
  `retreat_target`, while the committed `retreat-target.asm` assembles to 491 bytes, its inputs
  unchanged and the build the same under three hash seeds; the module had not been rebuilt after the
  template's last edit. Rebuilt from the committed template (`122c3631…`) and run again, all passing:
  `smart_retreat` US 59 (`20261209T104749Z`), British 59 (`104942Z`), Wehrmacht 59 (`105132Z`),
  Panzer Elite 54 (`105319Z`); `base_reinforcement_hq` US 31 (`104320Z`) and British 32 (`104457Z`);
  `base_reinforcement_bunker` 18 (`104633Z`); `crew_flight` US 28 (`104146Z`).
- **Where a retreat ends (found 2026-12-10).** Since Revision 2 the engine's own retreat to the
  chosen point ends farther from it: US squads stopped 11.9 to 21.6 m from a US Barracks (reinforce
  radius 20 m), where the rule's ordered retreats of Revision 1 had stopped 3.3 to 7.6 m away. Of the
  108 stops at a point the case measured in 18 runs since (every army), one lay beyond the radius:
  stage 1b of `20261210T173625Z` (US), 21.6 m, the first decision heading for the right point; the
  three US runs after it stopped 11.9 to 18.2 m away in that stage. A squad that stops so cannot be
  reinforced, nor refilled by the Replacement Depot, until it steps 2 m in. The runs of the full
  regression set: [roadmap.md](roadmap.md#verified-together-2026-12-10).
- **The point's position as the target (2026-12-11, the owner's choice).** `smart_retreat` checks that
  every retreat the module chose ends within 90 % of its point's radius (the engineers' stock retreat
  aside); on engine patch version 4 it failed in every army (`20261211T021351Z`, US: 19.0 m of 20).
  With version 5 the stops lay 8.3 to 16.3 m from their points in six runs of every army
  (`20261211T021837Z` to `022833Z`), at most 81.5 % of a radius, and the check passed for every army
  (`20261211T025659Z` US 66 checks, `025905Z` Wehrmacht 66, `030058Z` British 66, `030256Z` Panzer
  Elite 61; 8.6 to 16.3 m), but not as near as Revision 1's:
  `probe_retreat_end` (run `20261211T025257Z`) sent riflemen from one place to one Barracks both ways,
  and a retreat whose target the engine chose ended 9.8 to 11.5 m from the position, one whose order
  named the same position 4.8 to 5.7 m. So the engine approaches a target it chose itself to about
  10 m: the entity's edge plus that (version 4), or its centre plus that (version 5). Where the approach
  distance is set (in `SimEngine.dll`'s movement, not in the retreat state, which compares no
  distance) is not yet read. Regressions on version 5: `crew_flight` US 28 and Panzer Elite 28
  (`20261211T023031Z`, `023217Z`), `base_reinforcement_hq` US 31 and British 32 (`023358Z`, `023543Z`),
  `base_reinforcement_bunker` 18 (`023733Z`), `base_reinforcement_hold` US 35 (`023901Z`),
  `ai_crew_pickup` 3 (`024053Z`), `ai_weapon_production` with the Wehrmacht AI 10 (`024220Z`), 10 of 10
  starts without a crash (`20261211T024631Z-boots`).
- **Small squads stopped half way (found and mended on 2026-12-24, engine patch version 9).** A
  Panzer Elite squad of two always stopped 27 m from its converted house (`forward_hqs --part
  serves`, `20261224T085334Z`; four times of four in a probe, `091233Z`), where no reinforcement
  reaches. `probe_retreat_size` tells why: with the point's position as the target, squads of one or
  two men ended their retreat at one gap in a fence, 29 m from a house (`092022Z`) or a Barracks
  (`092346Z`) and 78 m from the HQ (`094147Z`), while larger ones went through, and from six other
  directions two men reached the house (`093115Z`). With the game's own choice, the HQ itself as the
  target, two men pass the gap (no win condition: `094737Z`); probably because a building's position
  lies inside it, where no path ends. What had kept the retreats of version 4 far from a point is a
  pair of numbers of the retreat state (the question left open above): its move ends 13 to 18 m from
  the target, or 3 to 8 m when an order names the place (0x102B26EA). Version 9 makes the point
  itself the target again and takes the nearer pair for it. Measured after it, one to six men: 5.4
  to 10.1 m from the house, 6.2 to 10.6 m from the Barracks, 6.9 to 11 m from the HQ
  (`probe_retreat_size`, `20261224T100537Z`, `100719Z`, `101308Z`). `forward_hqs --part serves`
  sends two men back in every army now; `smart_retreat`: every retreat the module chose stopped 4.0
  to 8.9 m from its point (US, 66 checks, `20261224T101838Z`; Panzer Elite, 61, `102434Z`).
- By hand: the manual scene (the owner's look at the path preview), LAN and campaign.
