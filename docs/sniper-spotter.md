# Sniper spotter

## Sight and stationary bonuses

The five-star marker stops both stationary sight additions on a sniper. The US rifle company also stops the extra sniper-only 10 m at
the first star because its original first rank already multiplies sight by 1.2. The intended standing sequence is 65 m at rank 0,
66 m at ranks 1–4 and 70 m at rank 5. The first three stock ranks stay intact. Other infantry still receive their own stationary sight.

Run `20261229T170357Z` measured 70 m with no Spotter, 110 m after the purchase and join, and 70 m again after the Spotter fell.
This matches the purchase text. The 63 checks included the control squad, purchase gates, price, Spot ability and the second purchase.

A US sniper who reaches his fifth star can get a spotter: a second man with a carbine and binoculars
who joins his squad and, while he lives, lets the sniper see and hit farther and more surely. Since
Revision 2 the squad buys him in its purchase box while it stands at a reinforcement point, and he
walks out of that point's building to join it.
Request 4 of the owner's batch of 2026-12-05 ([roadmap](roadmap.md#batch-of-2026-12-05)); Revision 2 is
row 3 of the requests of 2026-12-07 ([roadmap](roadmap.md#requests-of-2026-12-07)).

Status: **designed and approved by the owner on 2026-12-05**, **built on 2026-12-06** and verified on
2026-12-07 ([Verification](#verification)); the owner's manual test of 2026-12-07 led to
[Revision 2](#revision-2-approved-2026-12-07), **approved on 2026-12-07 and built on 2026-12-09**
([As built (Revision 2)](#as-built-revision-2); plan:
plans/2026-12-09-sniper-spotter-revision-2.md). The
sections from [Design](#design) to [Verification](#verification) describe the first build; Revision 2
replaces its button, cost and arrival and keeps the rest.

## Decisions (owner, 2026-12-05)

- At five stars a Spotter button adds the spotter to the US sniper's squad, for about 120 manpower;
  he can be bought again after he dies; the AI buys him on its own.
- While he lives the sniper has sight 110 m, range 120 m and 25 % more accuracy. The five-star US
  sniper already has sight 70 m, range 100 m and 20 % more accuracy than the stock one
  ([veterancy.md](veterancy.md)); the stock sniper has 35 m, 50 m and accuracy 1.0 beyond short range.
  The 25 % is the spotter's own bonus on top of the five-star sniper's (x1.25, so x1.5 against the
  stock sniper), as the options it was chosen from were the spotter's additions (+10, +15, +25 %).
- The spotter has a binocular ability that reveals a far point for a few seconds, as Blitzkrieg's.
- If the sniper dies, the spotter flees as a crew's last man does ([crew-flight.md](crew-flight.md)).
- US snipers only.

## Decisions (owner, 2026-12-07, after playing the manual scene)

Recorded for the spotter's next revision, whose design is still to be written and approved:

- The button to get the spotter is not in the 12-cell command grid: it sits in the box left of the
  grid, where a squad's weapon purchases are (the owner's screenshot of the scene).
- It is active only while the sniper stands near a reinforcement point, any of the player's
  reinforcement buildings, not only the HQ; the spotter comes out of the nearest one, walks to the
  sniper and joins him, as a squad's reinforcement does, instead of appearing beside him.
- The spotter costs 200 manpower (was 120).
- Spot does not work as meant: the squad walks toward the point it is given until it sees it. It
  must reveal the point from where the spotter stands.
- As in Blitzkrieg, a spotter who stands still raises his binoculars to his face, unless he is in a
  fight.
- Approved the same day: the design of [Revision 2](#revision-2-approved-2026-12-07), approach A
  (a squad upgrade in the purchase box); built on 2026-12-09.
- Decided on 2026-12-09, after the probe found that Spot walks only to a point beyond its range
  ([As built (Revision 2)](#as-built-revision-2)): Spot reaches **150 m** (it was 110 m), so the walk
  becomes rarer; the spotter then reveals beyond the sniper's 120 m reach, which the owner accepted.

## Revision 2 (approved 2026-12-07)

The design for the decisions above. Approach A was the owner's choice between two: a squad upgrade
whose spotter SCAR brings from the building (A), or the stock Reinforce of the squad's spotter row (B:
the stock sniper squad has no `squad_reinforce_ext`, and whether its Reinforce could wait for the
fifth star was not known).

1. **The Spotter is a squad upgrade** shown in the sniper squad's purchase box, where the weapon
   packages show ([squad-weapons.md](squad-weapons.md)): 200 manpower; usable at rank 5 with no
   spotter in the squad or on his way, and only while the sniper has the marker of item 2 (a `usage`
   requirement, so the button shows greyed elsewhere and its tooltip names the condition). The
   Spotter ability at cell 8 goes.
2. **The marker.** The SCAR rule gives the squad a hidden squad upgrade while it stands within the
   reinforce radius of an active reinforcement point of its owner or a teammate (the smart retreat's
   list, `Hedgefire_SmartRetreat_Points`, as the Replacement Depot reads it), and takes it away when
   the squad leaves.
3. **The arrival.** When the purchase completes, the rule makes the spotter at that point's building
   (a temporary squad of the sniper's blueprint with its sniper destroyed, as now), orders him to the
   sniper, again while the sniper moves, and joins him to the sniper's squad within 3 m
   (`Squad_Merge`, as now). The agent's calls: if the sniper dies first, the spotter goes back into
   the building and the 200 manpower come back; if the spotter dies on his way, the upgrade can be
   bought again, as after he dies in the squad.
4. **Spot** reveals the point from where the spotter stands, range 110 m (150 m since the owner's
   decision of 2026-12-09), in the fog too. The walk the owner saw is reproduced by a case first and
   its cause fixed.
5. **Binoculars.** Blitzkrieg's binocular motion (the `binoculars_state` state machine of its motion
   tree, "ready" raised and "unarmed" lowered, as its `aufklaerung` abilities set it) is copied into
   Hedgefire for the spotter's animator, self-contained; the rule sets "ready" while the spotter
   stands still and neither attacks nor is under attack, and "unarmed" otherwise.
6. **The AI** buys the upgrade when its five-star sniper has the marker.

## As built (Revision 2)

Built on 2026-12-09 by the same build ([`scripts/build-sniper-spotter.js`](../scripts/build-sniper-spotter.js),
[`config/sniper-spotter.json`](../config/sniper-spotter.json), the squad layer and the SCAR template),
with the binoculars through [`scripts/build-held-weapon-models.py`](../scripts/build-held-weapon-models.py)
and the Reserves lock through [`scripts/build-game-options.js`](../scripts/build-game-options.js). The
plan's Run record holds the rulings.

- **The Spotter** is `upgrade/allies/hedgefire_spotter`, made from the stock US squad package
  `allies_paratrooper_anti_tank_package` (a purchase box item) with its actions, requirements, texts and
  AI weights cleared: 200 manpower, 5 s, the first place of the purchase box, the same picture as the
  first build's button (`upgrades\hedgefire_spotter`). Its requirements: the rank-5 mark present, the
  presence mark, the request mark and itself absent (`usage_and_display`: hidden otherwise), and the
  near-point mark present (`usage`: greyed elsewhere, its tooltip line "Only at a reinforcement
  point"). The US sniper squads list it in their upgrade list; the cell-8 button and its icon are gone.
- **The near-point mark** (`hedgefire_spotter_near_point`, a copy of the stock marker) is held by every
  US sniper squad that stands within the reinforce radius of an active reinforcement point of its team,
  as `Hedgefire_SmartRetreat_Points` lists them; the rule adds and removes it each half second.
- **The arrival.** The rule takes a bought upgrade off the squad, adds the request mark and makes the
  spotter at the front of the nearest point's building (its centre plus its radius and 2 m, toward the
  sniper): a squad of the sniper's own blueprint with its sniper destroyed at once, as the first build
  joined him. It sends him to the sniper again whenever the sniper has moved 2 m or he stops, and
  merges him within 3 m of a sniper in the open; beside a sniper inside a structure or vehicle he waits.
  A walking spotter killed: the request mark goes, the upgrade can be bought again, nothing is paid
  back. The sniper killed first: his player gets the 200 manpower back at once, and the spotter walks
  back to where he came out and leaves (or after 60 s). A purchase that finds a spotter there or on his
  way is paid back.
- **The AI**: an AI player's five-star sniper holding the near-point mark, with neither spotter nor
  walker, gets one when its player has 200 manpower and the Reserves option allows a soldier; the rule
  takes the manpower and makes the walker.
- **Binoculars**: the stock binoculars prop (`Allies\Props\binoculars`, as Blitzkrieg's soldiers list
  it) is added to the US Lieutenant's animator the spotter uses; its state machine `binoculars_state`
  starts `invisible`. The rule sets `ready` (raised) once a joined spotter has moved under 0.5 m per
  half second for 2 s while his squad, in the open, neither attacked nor was under attack in the last
  3 s, and `unarmed` otherwise (`Entity_SetAnimatorState`, only on a change);
  `Hedgefire_SniperSpotter_Binoculars(entity)` gives the state for the cases.
- **The Reserves option** locks the Spotter upgrade at zero (`Player_SetUpgradeAvailability`), as it
  locked the button.
- **Spot** reaches 150 m (the owner's decision of 2026-12-09; config `spot.range`, its help text
  with it); the rest of it is unchanged. The walk the owner saw (item 4) did not reproduce within its
  former 110 m range (`probe_spotter_spot_walk`, runs `20261209T095901Z`, `100217Z`, `100453Z`):
  ordered to the squad, as the command card gives it, or to the spotter, and with a spotter joined as
  in the owner's game, the squad stayed where it stood (0.0 m) and a hidden enemy 94 m away showed
  within 1 s. Given a point 125 m away, beyond the range, the squad walked 15.1 m and stopped 109.7 m
  from it, the walk every targeted ability makes into its range; the targeting ring shows the range.
  The longer range makes that walk rarer. Stage G of `sniper_spotter` holds the no-walk at 140 m.

### Verification (Revision 2)

- `sniper_spotter` (rewritten for Revision 2; its header lists the stages A to O): red on the first
  build's data at C (no near-point mark) and D (no walker), run `20261209T100709Z`; on the built
  revision 63 checks, no failure, run `20261209T102214Z`. Measured there: the spotter came out 5 s
  after the purchase, 9.8 m from the HQ's centre (its radius 6.3 m) and 12 m from the sniper, and
  joined him 1.9 m from where the sniper had been sent on; the sniper sees 110 m with him (the
  control 70 m) and fires at 108 m; Spot left the squad where it stood and showed a hidden squad 96 m
  away within 1 s, for 11 s; the price came back the moment the sniper fell, and the walking spotter
  left; the AI's sniper got none outside its points and one beside its HQ, for 200 manpower; the
  binoculars read `ready` while he stood still, `unarmed` while he moved and while the squad fought.
  The spotter reads 110 m of sight himself now (the first build measured 70 m).
- Spot's 150 m (stage G given a hidden enemy 141 m away): red on the 110 m build, the squad walking
  31.2 m and the enemy not seen within 8 s, run `20261209T123441Z` (every other check passing); on
  the 150 m build 63 checks, no failure, run `20261209T123759Z`: the squad moved 0.0 m, the enemy
  140.9 m away showed within 1.0 s and for 10.5 s.
- `ui_sniper_spotter` (real time, posted input), 7 checks, no failure, run `20261209T102450Z`: the
  Spotter shows in the purchase box's first place; away from every point it is greyed, its tooltip
  says "Requires: Only at a reinforcement point" (captured on the hover), and a click takes
  nothing; beside the HQ it is bright, one click took 200 manpower once and the spotter joined 9.3 s
  later; with him in the squad the box is empty and Spot showed at cell 9 (6 since 2026-12-22). The panel still reads
  "Sniper (1/1)", as with the first build.
- The binoculars, looked at: the spotter standing still holds them at his face, the carbine in his
  other hand (run `20261209T101905Z`). The campaign's McKay, on the same animator and never given a
  state, shows no binoculars in hand with the prop listed or without it (`probe_lieutenant_binoculars`,
  runs `20261209T102854Z` and `103215Z` with it, `103017Z` and `103338Z` without); his idle stance
  differed between runs either way.

## Precedents and measurements

- Blitzkrieg's British `artillery_spotter_squad` holds two entity types (`artillery_spotter` and
  `artillery_spotter_2nd_man`); its `spotting` ability (targeted, range 90 m) plays the binocular
  animation, switches the weapon off while it runs (`enable_weapon_modifier` on `hardpoint_01`) and
  reveals the target area (`reveal_area`); its `sniper_sight_bonus` is an always-on sight addition.
- Measured (`probe_batch_feasibility`, run `20261205T152300Z`): one instant reinforcement fills the
  first loadout row with room (a sergeant lost alone came back; a rifleman and the sergeant lost, a
  rifleman came first). Run `20261205T152626Z`: `Cmd_InstantReinforceUnit` adds men far from every
  reinforcement point.
- `Squad_Merge` merges only squads of the same blueprint, whatever their loadout limit (stock
  `scar/groups.scar`), so it cannot join a spotter squad of its own blueprint to a sniper.
- Measured on 2026-12-05 for the build (`probe_sniper_spotter`, `probe_spotter_production`, against a
  probe build: two spotter entities and copies of the US sniper squad with a spotter row, num 0 and
  max 1, without `squad_reinforce_ext`):
  - **A building makes every row full.** The opponent's AI, asked through `AI_DoString` to make the
    US sniper squad with that row at its Weapons Support Center, made it with both men (run
    `20261205T224835Z`); no stock or Blitzkrieg squad that a building makes has a row below its
    maximum. `Util_CreateSquads` with its default loadout (0) makes the full squad too.
  - **No Reinforce extension, no instant reinforcement:** `Squad_CanInstantReinforceNow` was false
    and `Cmd_InstantReinforceUnit` added nobody to a sniper whose spotter had been destroyed or killed
    (run `20261205T225036Z`). `Entity_Destroy` of the spotter the moment the squad appeared left a
    healthy one-man squad.
  - **`Squad_Merge` joins a spotter:** a temporary squad of the sniper's own blueprint, its sniper
    destroyed at once, merged into the sniper's squad: two of two men, the temporary squad gone (run
    `20261205T225254Z`). The joined spotter did not take the rank's entity modifiers (sight 35 m
    beside the five-star sniper's 70) but did take its weapon modifiers: with a stock carbine (35 m)
    he fired at an enemy 50 m away.
  - **A carbine on `hardpoint_02` with `hardpoint_01` empty never fired**, at 54 m or at 31 m; on
    `hardpoint_01` it took the rank's range x2 and fired at 54 m (run `20261205T224459Z`).
  - `Squad_IncreaseVeterancyRank(squad, 5)` is refused ("invalid number of arguments");
    `Squad_IncreaseVeterancyExperience` reaches rank 5. `Player_AddResource` takes a negative amount.
- Measured on 2026-12-06:
  - **A sight addition is added to the stock radius, before the multipliers, and a sight reads at
    most 127 m** (`probe_sight_modifiers`, run `20261205T233116Z`, US riflemen of 35 m): +40 read
    75 m; x2 then +40 and +40 then x2 both read 127 m, as (35 + 40) x 2 = 150 would; x4 (140 m) read
    127 m and x3.6 read 126 m. A five-star sniper (35 m, rank 1 x1.2, rank 5 x1.667) read 127 m with
    +40 (the first build's bonus, run `20261205T232353Z`) and 110 m with x 11/7.
  - **An ability made from the stock flare cannot target the fog** (`can_target_in_fow` false): Spot
    on a hidden squad showed nothing (run `20261205T232353Z`). Blitzkrieg's `spotting` sets it true.
  - **No stock ability plays a binocular animation:** none of the 3,195 stock `abilities`, `upgrade`,
    `ebps` and `sbps` files sets an animator state about binoculars; Blitzkrieg's `binoculars_state`
    belongs to its own motion tree.
  - **The stock US Lieutenant holds a Colt .45, not a carbine:** his `ebps` gives him
    `colt_m1911_45_pistol` and his animator (`Races\Allies\Soldiers\Officer_Lieutenant`) lists only
    the Colt's model besides the shared motion tree and slot-weapon list.

## Design

### The spotter

`ebps/races/allies/soldiers/hedgefire_spotter`: the stock US Lieutenant's model
(`Races\Allies\Soldiers\Officer_Lieutenant`, binoculars and an M1 carbine), the stock
`m1_carbine` weapon, the sniper's sight package and health, and the ability **Spot**: targeted, range
110 m, reveals a 10 m circle for 10 s, recharge 30 s, the binocular animation and no fire while it
runs (Blitzkrieg's `spotting` pattern, built as a `hedgefire_` ability). No cost or population of his
own (the agent's call: the button pays for him, and a full population cap cannot then leave a paid
button without its man).

**The sniper's ranks are the sniper's.** The five-star layer gives the US sniper squad range and
sight x2, accuracy x1.2, fire rate x1.25, health x1.15 and damage taken x0.85
([`config/veterancy.json`](../config/veterancy.json)), applied to the squad's entities and to the
weapon on `hardpoint_01`; the spotter, a member of the squad, would get them too, and his carbine
would reach twice its range. The spotter keeps a stock carbine and a soldier's health: either his
carbine sits on a hardpoint the rank modifiers do not name, or his entity carries modifiers that
offset them; the build measures which works and records it. His sight may take the rank's
doubling, which suits a spotter.

### The sniper's squad

Every US sniper squad that has the five-star ranks (`sniper_squad` and its campaign variants in the
veterancy layer) gets a second loadout row: the spotter, 0 at the start, at most 1. Its
`squad_reinforce_ext` goes, so the empty row can never be filled by the Reinforce button; the
Replacement Depot's automatic refill passes these squads over (it fills squads short of their
maximum, and this one is short by design); the spotter comes only through the button below.

### The button

`hedgefire_call_spotter`, a squad ability: shown at rank 5 while no spotter is in the squad
(`required_squad_upgrade` on two markers, `usage_and_display`: the rank-5 marker that rank 5's
squad actions add, and the absence of the spotter marker), cost 120 manpower, a free cell of the
sniper's panel. It adds a request marker; the SCAR rule below answers it.

### The SCAR rule

`hedgefire_sniper_spotter`, in Hedgefire's copy of `scarutil.scar` (template
`scripts/templates/sniper-spotter.scar`), every 0.5 s under `pcall`:

- **Request:** a sniper squad with the request marker gets `Cmd_InstantReinforceUnit(group, 1)`,
  which fills the spotter row (the only one with room); the request marker goes and the spotter
  marker comes. A sniper inside a structure or vehicle gets his spotter seated inside, through
  Hedgefire's engine patch for reinforcing held squads ([base-reinforcement.md](base-reinforcement.md)).
  If no spotter joins within 2 s, the 120 manpower goes back to the player and the request marker
  goes, so a press never costs without a man.
- **Spotter lost:** the squad no longer holds a spotter while it has the spotter marker: the marker
  goes, so the bonuses end and the button returns.
- **Sniper lost:** the squad holds only the spotter: it is handed to the crew flight rule, which sends
  him off the map.
- **AI:** a squad of an AI player at rank 5 without a spotter gets one when the AI has 120 manpower,
  which the rule takes.

### The bonuses

`hedgefire_spotter_bonus`, an always-on squad ability gated on the spotter marker
(`required_squad_upgrade`, `usage`), applies to the sniper entity only: sight +40 m (70 to 110 m),
weapon range x1.2 on the sniper rifle's hardpoint (100 to 120 m), accuracy x1.25. When the marker
goes, its requirement fails and the modifiers end. Whether a modifier can be kept off the spotter's
carbine by its target, or needs a filter on the entity type, is settled by a probe in the build.

If removing the Reinforce extension also stops `Cmd_InstantReinforceUnit` (measured first), the
request is answered by replacing the squad instead: a two-man squad of a `hedgefire_` sniper-with-
spotter blueprint at the same place, raised to the old squad's rank and health.

## As built

Built on 2026-12-06 by `scripts/build-sniper-spotter.js` from
[`config/sniper-spotter.json`](../config/sniper-spotter.json), the squad layer
`scripts/lib/sniper-spotter.js` (applied by every build that writes a squad file) and the SCAR
template `scripts/templates/sniper-spotter.scar`. Where it departs from the design above, on the
measurements listed in [Precedents and measurements](#precedents-and-measurements) (the rulings are
in the plan's Run record):

- **The join.** Without the Reinforce extension no instant reinforcement adds a man, so the rule
  makes a squad of the sniper's own blueprint beside him (made with both men), destroys its sniper at
  once and merges the rest into his squad with `Squad_Merge`. The request mark stays until the
  spotter has joined, at the rule's next step (0.5 s); no join failed in the runs, so the design's
  2 s refund is not built. A sniper inside a structure or vehicle gets his spotter when he steps
  out: a squad made outside and merged into a held one was not measured.
- **A building makes every row full**, so a sniper squad comes out of a building with a spotter;
  the rule destroys a spotter it did not bring as soon as it sees him (within 0.5 s).
- **The spotter** is the US sniper's soldier (`sniper.rgd`: health, posture, camouflage) with the US
  Lieutenant's model and portrait, sight 70 m (a joined spotter takes none of the rank's entity
  modifiers), no cost and no population, and `hedgefire_spotter_carbine`: the stock carbine with its
  distances divided by 2.4, because the squad's weapon modifiers do reach a joined spotter (rank 5's
  range x2 and the bonus's x1.2 on `hardpoint_01`), so he fires as far as a stock carbine. The
  Lieutenant's animator lists only his Colt .45, so the held weapon models build adds the stock carbine
  model to it ([`config/held-weapon-models.json`](../config/held-weapon-models.json), `own_weapons`;
  the two models share no mesh name, so the campaign's Lieutenant keeps his Colt). His model wears
  binoculars on the chest.
- **The bonus** multiplies the sniper's sight by 11/7 (70 m to 110 m) instead of adding 40 m, which
  read 127 m. Range x1.2 and accuracy x1.25 apply to `hardpoint_01`, the spotter's carbine included
  (his distances allow for it); the sight bonus does not reach him (70 m measured).
- **The button**, `hedgefire_call_spotter`, takes cell 8 (the camouflage is at 7). It is built from
  the stock `villers_bocage_drop_weapons` squad ability, whose own slot-item requirement is cleared:
  it shows while the rank-5 mark is there and the presence and request marks are not. Its tooltip
  shows its name, the 120 manpower, its help and its own usage line ("Left-click icon to call a
  spotter. If he falls, he can be called again."); the template's usage line ("Left-click to drop
  any found weapons") showed until the build cleared it, and the build now fails on any text a file
  keeps from its template. Its icon is new, in the family of the stock US reinforcement abilities:
  Codex drew the spotter and the export lays the stock white plus over him
  (`design/hedgefire/sniper-spotter`, `scripts/export-spotter-icon.py`).
- **Spot** is built from the stock campaign flare (`sp_m02_flare`), targeted: range 110 m, a 10 m
  circle shown for 10 s, recharge 30 s, at cell 6 (9 until 2026-12-22, which Rapid Shots took), with the stock binoculars-and-eye icon of the
  Wehrmacht's Observational Status (never on screen with the button: the button shows while no
  spotter is in the squad, Spot only while one is). Unlike the flare it can target the fog and its
  reveal outlives the ability, as every stock targeted reveal's does. It plays no binocular
  animation (no stock ability has one), and it is instant, so his weapon stays on.
- **The Replacement Depot** passes over the US sniper squads, which are short by design.
- The selection panel names the squad "Sniper (1/1)" with the spotter in it (screenshots); the
  panel's count was not looked into.

## Approaches considered

| Approach | Verdict |
| --- | --- |
| A spotter row in the sniper's squad, filled by a scripted instant reinforcement (designed) | Refused without the Reinforce extension (measured); the row is filled by a merge instead |
| `Squad_Merge` of a spotter squad | Merges only squads of the same blueprint; a squad of the sniper's own blueprint, its sniper removed, merges (built) |
| A rank's squad-size modifier | Raises every row of the squad (measured for Riflemen), so it would also allow a second sniper |
| A separate spotter squad that follows the sniper | Two squads, two selections; not a team |

## Verification

- Determinism (Task 15, 2026-12-06): `scripts/templates/sniper-spotter.scar` read against the [multiplayer rule](blitzkrieg-architecture.md#rules-for-future-features):
  players by index, squads in the engine's order, tables keyed by game IDs, no random numbers;
  nothing departs.
- Regression set (Task 15, 2026-12-07): this feature's cases passed with every other case on the
  final deployment; the runs are listed once, in [roadmap.md](roadmap.md#verified-together).
The case `tests/runtime/cases/sniper_spotter.scar` (US against the Wehrmacht's AI, fixed starts;
its header lists the stages A to K) passed on 2026-12-06 on the committed data, run `20261206T000807Z`,
28 checks:

| Stage | Measured |
| --- | --- |
| A, B | a sniper squad made with both men keeps one; at rank 4 the button takes nothing; no reinforcement fills the row |
| C | at rank 5 the button takes 120 manpower and the spotter joins (two men) at the rule's next step |
| D | the sniper sees 110.0 m with his spotter, the control sniper 70.0 m |
| E | the sniper with a spotter fires at an enemy squad 106.8 m away; the control, 108.1 m from one, does not |
| F | Spot shows a hidden squad 93.5 m away for 11.3 s |
| G | the spotter killed: one man, sight 70 m, the button brings a new one |
| H | the sniper killed: his spotter flees (crew flight) and is gone after 19 s |
| I | the opponent's AI, with a five-star sniper, gets a spotter and pays 120 manpower |
| J | with the Replacement Depot bought, a sniper without a spotter beside the HQ stays one man |
| K | screenshots in the open, below |

- **The real button** (`tests/runtime/cases/ui_sniper_spotter.scar`, real time, a posted mouse move
  and click on cell 8 as the owner allowed): one click took 118.9 manpower (120 less a moment's
  income) once and brought the spotter (run `20261206T000206Z`); the capture of the hover showed the
  tooltip with the template's usage line, which led to the fix above. With the fix: the same click and
  charge, and the tooltip with its own usage line (run `20261206T000632Z`, `screens/hover-tooltip.png`).
- **Seen failing first:** the stock build failed at C (run `20261205T230548Z`); the first build at D
  (127 m), F (Spot could not target the fog) and I (run `20261205T232353Z`; I was the case's own
  control sniper shooting the AI's sniper, now removed first); then F at 0.8 s (run
  `20261205T233344Z`).
- **Mutation:** the bonus's +40 and a reveal ending with the ability, put back in the deployed mod:
  D failed at 127 m and F at 1.8 s (run `20261205T235225Z`). An earlier F, measured with the snipers'
  fire held, passed that mutation at 10.3 s (run `20261205T235002Z`): with nothing to do the spotter
  kept the ability running. F now runs with fire free.
- **Once:** in one run a revealed squad stayed in view 20.8 s (run `20261205T234015Z`), and in none of
  the nine passing runs since. F's log showed the control sniper, 99.6 m from it with a 100 m reach,
  engaging it in a later run; that is the suspected cause, not a measured one.
- **Screenshots** (run `20261206T000807Z`, `screens/`): `01-rank5-button` (the new icon at cell 8),
  `02-two-man-squad` (Spot's icon at cell 9), `03-spotter-close-up` (his model, binoculars on the
  chest, the carbine in his hands), `04` to `06-spotter-firing` (both prone and firing, the carbine
  shown). Before the carbine model was added the spotter showed no gun (run `20261205T234015Z`).
- **Regressions** (US): `veterancy_five_ranks` (run `20261205T235526Z`, 24 checks),
  `squad_weapons_capacity` (`20261205T235651Z`, 10 checks) and `crew_flight` (`20261206T000020Z`, 27
  checks, after its speed margin was corrected: the plan's Run record, 45).
- **By hand:** `python scripts/run-runtime-test.py --play sniper_spotter --race allies --enemy-race axis --game-option SLOC=1`
  (`tests/runtime/play/sniper_spotter.scar`): a five-star sniper, 600 manpower, and enemy squads in
  the fog 95, 105 and 115 m down his lane.
