# Sniper Spotter Revision 2 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use `running-a-plan` to implement this plan. Run every
> task to the end in one go; the Execution protocol below is the complete list of stops. Steps use
> checkbox (`- [ ]`) syntax for tracking. Do NOT use superpowers:executing-plans or
> superpowers:subagent-driven-development — both are banned (global rules §9, §10).

**Goal:** The five-star US sniper's spotter as the owner decided after playing the first build: bought
in the squad's purchase box near a reinforcement point for 200 manpower, walking out of that point's
building to join his sniper; Spot reveals its point from where the spotter stands; the spotter raises
his binoculars to his face while he stands still out of a fight.

**Architecture:** The cell-8 Spotter ability gives way to a squad upgrade in the US sniper squads'
upgrade list, gated by a hidden near-point mark that the SCAR rule keeps from the smart retreat's list
of active reinforcement points (`Hedgefire_SmartRetreat_Points`). The rule answers a purchase by making
the spotter at the front of that point's building and walking him to the sniper, where `Squad_Merge`
joins him (the first build's join); it refunds a purchase whose sniper falls first, buys for the AI, and
drives the stock binoculars prop's `binoculars_state` (`Entity_SetAnimatorState`), the prop listed in
the spotter's animator as Blitzkrieg lists it in its soldiers'. Spot's data is corrected after a case
reproduces the walk.

**Tech Stack:** RGD data builds in Node (`scripts/build-sniper-spotter.js`, `scripts/lib/sniper-spotter.js`,
`scripts/build-game-options.js`), the animator build in Python (`scripts/build-held-weapon-models.py`),
SCAR (Lua 5.1, `scripts/templates/sniper-spotter.scar`), the runtime harness
(`scripts/run-runtime-test.py`, posted clicks for the purchase box).

**Spec:** [docs/sniper-spotter.md](../sniper-spotter.md), "Revision 2 (approved 2026-12-07)", with the
owner's decisions of 2026-12-07 above it and the measurements in "Precedents and measurements".

## Execution protocol

Run every task and every step to the end without stopping. Do not report between tasks and do not ask
whether to continue. There is no checkpoint inside this plan: the owner plays the `sniper_spotter`
manual scene with the other manual scenes of the requests of 2026-12-07, after rows 4 and 5
([roadmap.md](../roadmap.md#requests-of-2026-12-07)).

Everything else is a ruling: decide it with the spec as the authority, record it in the Run record at
the end of this plan, keep going.

## Global constraints

- Read before acting: `AGENTS.md`, `README.md`, [sniper-spotter.md](../sniper-spotter.md),
  [runtime-testing.md](../runtime-testing.md) (posted clicks: the owner allowed them for the sniper's
  Spotter button on 2026-12-05, which covers its purchase box button), [squad-weapons.md](../squad-weapons.md)
  (how a squad upgrade shows and repeats), [smart-retreat.md](../smart-retreat.md) (the points),
  [game-options.md](../game-options.md) (the Reserves option's locks).
- Never build, deploy or start a test while a game runs (`Get-Process RelicCOH`).
- Every chat message to the owner is Persian; every file, comment and commit is English.
- Commits go on `main`, staged by name; `python scripts/check-identity.py --tracked --git` prints
  `clean` first; the message ends with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- `docs/changes.md` changes in the same commit as the behaviour.
- Every gameplay change passes an in-game case that was seen failing first.
- Multiplayer: the rule walks players by index and squads in the engine's order, keys tables by game
  IDs, uses no random numbers and no local-player state.
- Numbers from the spec: 200 manpower; Spot range 110 m; the join within 3 m; US snipers only.

## Review focus

1. The sniper walks out of the point's radius while the purchase is under way: the purchase was paid
   and must still bring a spotter (the mark gates the button, not a purchase already made).
2. Two purchases in one moment (a double click, or the player's purchase and the AI rule in the same
   step): one spotter, one charge.
3. The point's building is destroyed while the spotter walks to the sniper or back: he still joins, or
   still leaves, and nothing stops the rule.
4. The sniper enters a building or a vehicle while his spotter walks: the spotter waits outside and
   joins when the sniper steps out (as the first build).
5. A sniper squad made by a building (both rows full) right beside the HQ: the rule's removal of a
   spotter it did not bring must never take a walking spotter or a joined one.

---

### Task 1: The cases see Revision 2 (red)

**Files:**
- Modify: `tests/runtime/cases/sniper_spotter.scar`
- Modify: `tests/runtime/cases/ui_sniper_spotter.scar`

- [ ] **Step 1: Rewrite `sniper_spotter`'s stages** (US against the Wehrmacht, fixed starts, the map
  not revealed; the purchase made with `Cmd_Upgrade(group, SPOTTER, 1, false)`, which charges and
  checks the requirements as a press does). The header lists them:
  - A. A building's squad with both rows full loses the spotter it did not bring (as now).
  - B. Rank 4 beside the HQ: the purchase takes nothing and brings nobody.
  - C. Rank 5 outside every reinforcement point: no near-point mark; the purchase takes nothing.
  - D. Rank 5 within the HQ's reinforce radius: the mark within 1 s; the purchase takes 200 manpower;
    a squad holding only a spotter appears within (HQ radius + 4) m of the HQ's centre and farther
    than 5 m from the sniper, walks, and joins within 45 s (two men, the second the spotter; the
    walking squad gone).
  - E. The purchase made, the sniper moves 15 m away while the spotter walks: he still joins.
  - F. The bonus: sight 110 m (the control 70 m); fire at an enemy 108 m away (as now D and E).
  - G. Spot with the sniper's sight cut, on a hidden enemy 95 m away: the squad moves less than 1 m in
    the 8 s after the order (**the owner's walk**), the enemy shows for at least 7 s and hides again
    within 30 s.
  - H. The joined spotter killed: one man, the presence mark and the bonus gone (sight 70 m); beside
    the HQ the purchase brings a new one.
  - I. The walking spotter killed: the purchase can be made again and brings one.
  - J. The sniper killed while his spotter walks: 200 manpower back at once; the spotter turns back
    and is gone within 60 s.
  - K. The sniper killed with his spotter joined: crew flight takes the spotter (as now H).
  - L. The AI: the opponent's five-star sniper outside every point gets no spotter in 10 s; beside its
    HQ, with 300 manpower, a spotter walks from its HQ and joins within 45 s, and its manpower is
    200 lower.
  - M. The Replacement Depot beside the HQ fills no spotter row (as now J).
  - N. Binoculars: the joined spotter, still for 4 s with no enemy in sight: the rule's state is
    `ready` (read with `Hedgefire_SniperSpotter_Binoculars(entity)`) and a close-up shows them at
    his face; ordered to move: `unarmed` within 1 s, a close-up shows them lowered.
  - O. Screenshots in the open (as now K).
- [ ] **Step 2: Rewrite `ui_sniper_spotter`** (real time, posted input): a five-star sniper outside
  every point, selected: the purchase box captured (the Spotter button greyed) and hovered (its
  tooltip names the near-point condition: capture); moved beside the HQ: captured (available); an
  `ACTION` line asks for the click on the button's window coordinates, measured from the first
  capture and written into the case; the click takes 200 manpower and a spotter walks out of the HQ
  and joins. The run's captures are read by the agent.
- [ ] **Step 3: Run both on the current build.** Expected: A, F (sight and range), K and M pass; B to
  E, H to J, L and N fail (no Spotter upgrade, no near-point mark, no binoculars state); G fails on the
  movement if the walk reproduces. Record the runs in the Run record.

### Task 2: Spot from where the spotter stands

**Files:**
- Modify: `config/sniper-spotter.json` (`spot`), `scripts/build-sniper-spotter.js` (Spot's fields)

- [ ] **Step 1: The cause.** With G red, change one field of `abilities/hedgefire_spotter_spot.rgd`
  at a time in the deployed mod and rerun G alone (a probe case of G's scene), in this order, each
  from Blitzkrieg's `spotting`, which reveals from where its spotter stands: `squad_caster` `squad`
  (now `all_entities`; the 114 stock targeted abilities with Spot's other flags that never close in
  on a fogged point are `one_entity` or `squad`); then `facing_ignore` true with `facing_angle` 180;
  then `caster_close_in_distance` 1. Stop at the first that turns G green; the cause is that field.
- [ ] **Step 2: Build it.** The field goes into the config with a note naming the run, the build
  writes it, `--check` verifies it; G passes on the built mod.

### Task 3: The Spotter upgrade and the near-point mark (data)

**Files:**
- Modify: `config/sniper-spotter.json`, `scripts/build-sniper-spotter.js`, `scripts/lib/sniper-spotter.js`,
  `scripts/export-spotter-icon.py`
- Modify: `config/game-options.json` or `scripts/build-game-options.js`, `scripts/templates/game-options.scar`
- Modify: `config/held-weapon-models.json`, `scripts/build-held-weapon-models.py` (+ its tests)

- [ ] **Step 1: The upgrade.** `upgrade/allies/hedgefire_spotter.rgd`, built from the stock US squad
  package `upgrade/allies/items/allies_paratrooper_anti_tank_package.rgd` (a squad upgrade shown in a
  purchase box): its actions `no_action`; cost 200 manpower, time 5 s (Ruling: a short purchase, the
  walk being the reinforcement-like wait); its texts ours (name "Spotter", help, the cost line,
  usage line), no template text left (the build's existing check); icon
  `upgrades\hedgefire_spotter` (the export writes the same picture there; the ability's icon goes
  with the ability). Requirements: the rank-5 mark present, the presence mark absent, the request
  mark absent and the upgrade itself absent, each `usage_and_display`; the near-point mark present,
  `usage`, its `ui_name` a new string ("Only near a reinforcement point").
- [ ] **Step 2: The near-point mark.** `upgrade/allies/hedgefire_spotter_near_point.rgd`, a copy of
  `upgrade/ability_lock_out.rgd` like the other marks.
- [ ] **Step 3: The squads.** The layer (`scripts/lib/sniper-spotter.js`) puts the upgrade in the
  first free entry of each listed squad's `squad_upgrade_ext.upgrades`, and no longer the Spotter
  ability; `carries()` checks it. The ability file `abilities/hedgefire_call_spotter.rgd` and its
  icon leave the mod (the build removes what it no longer writes, or the plan step deletes them and
  `--check` fails on any left).
- [ ] **Step 4: Strings.** The string list changes: the button's three strings become the upgrade's
  name, help and cost line; its usage line stays; the near-point requirement's line is added. IDs from
  19020600 as now; a removed string leaves no hole the localization check refuses.
- [ ] **Step 5: The Reserves option.** Its lock at zero names the Spotter upgrade instead of the
  ability: `Player_SetUpgradeAvailability(player, upgrade, ITEM_LOCKED)` (`soldier_upgrades` beside
  `soldier_abilities`, the latter dropped when empty). `game_options`' reserve stage covers it.
- [ ] **Step 6: The binoculars prop.** `own_weapons.animators["races\\allies\\soldiers\\officer_lieutenant"]`
  gains `props: ["Allies\\Props\\binoculars"]` (Blitzkrieg's soldiers list the stock prop; its default
  state, `invisible`, leaves the campaign's Lieutenant as he is); the build adds the entry after the
  carbine's, refuses a prop model that does not exist, and its tests cover the entry.
- [ ] **Step 7: Build and check.** `node scripts/build-sniper-spotter.js --write` then `--check`;
  the game options and held weapon builds `--write`/`--check`; the Python tests
  (`python scripts/test-build-held-weapon-models.py`) green; deploy.

### Task 4: The rule

**Files:**
- Modify: `scripts/templates/sniper-spotter.scar`

- [ ] **Step 1: The near-point mark.** Every step, a five-star sniper squad of a player that stands
  within the radius of an active point of its team (`Hedgefire_SmartRetreat_Points(Hedgefire_SmartRetreat_Team(player))`,
  nearest first, ties by the lower game ID) holds the mark; otherwise it does not.
- [ ] **Step 2: The purchase.** A squad holding the Spotter upgrade: the upgrade goes, the request
  mark comes, and a walker is made: a temporary squad of the sniper's blueprint at the nearest
  point's front (the building's centre plus its radius and 2 m toward the sniper), its sniper
  destroyed at once, ordered to the sniper. The walker is remembered by its squad game ID with its
  sniper's, its point's front and what was paid. When the sniper has no point within reach (he left
  during the purchase), the walker starts at the nearest active point of his team; with none, beside
  the sniper (Ruling: a paid purchase always brings its man).
- [ ] **Step 3: The walk.** Each step: the walker is ordered again when the sniper has moved 2 m from
  the last order; within 3 m of a sniper who is not held, the walker merges (`Squad_Merge`), the
  request mark goes and the presence mark comes (the first build's join). A walker never counts as a
  sniper squad (Review focus 5).
- [ ] **Step 4: The losses.** The walker gone: the request mark goes (the upgrade can be bought
  again), nothing is refunded. The sniper gone or holding no sniper while his spotter walks: the paid
  amount returns at once, the walker is ordered back to his front point and removed within 3 m of it
  or 60 s after (Ruling: the refund does not wait for the walk back).
- [ ] **Step 5: The AI.** An AI player's five-star sniper holding the near-point mark, without a
  spotter or a walker, buys when the player has 200 manpower and the Reserves option allows a soldier:
  the rule takes the 200 and makes the walker as for a purchase.
- [ ] **Step 6: The binoculars.** Each joined spotter: `ready` after he has stood still (under 0.5 m
  per step) for 2 s while his squad neither attacks (`Squad_IsAttacking(squad, 1)`) nor is under
  attack (`Squad_IsUnderAttack(squad, 3)`), else `unarmed`; set with `Entity_SetAnimatorState(entity,
  "binoculars_state", state)` only when it changes, remembered by entity game ID;
  `Hedgefire_SniperSpotter_Binoculars(entity)` returns it for the cases.
- [ ] **Step 7: Build, deploy, run** `sniper_spotter` and `ui_sniper_spotter`: every stage green.

### Task 5: The manual scene, the docs and the regressions

**Files:**
- Modify: `tests/runtime/play/sniper_spotter.scar`, `docs/sniper-spotter.md`, `docs/changes.md`,
  `docs/roadmap.md`, `docs/runtime-testing.md` (only for a new engine fact), this plan's Run record

- [ ] **Step 1: The manual scene.** A five-star sniper beside the HQ and one 80 m out, 600 manpower,
  enemies in the fog 95, 105 and 115 m down a lane; its Persian checklist goes into the final report.
- [ ] **Step 2: Docs.** `sniper-spotter.md`: status, "As built (Revision 2)" with every departure and
  measurement, Verification with the runs; `changes.md`: the spotter's line updated; `roadmap.md` row 3.
- [ ] **Step 3: Regressions.** `veterancy_five_ranks` (US), `crew_flight` (US), `game_options` (the
  reserve stage), `base_reinforcement_hq` (US), `smart_retreat` (US), `batch_load`; then commit.

## Run record

Rulings and runs, in the order made.

1. Ruling: the near-point mark goes to every listed US sniper squad at a point, whatever its rank; the
   upgrade's own rank-5 requirement hides it below rank 5 — one condition fewer in the rule — costs
   nothing if wrong (the mark is hidden).
2. Ruling: the purchase takes 5 s (`upgrade.seconds`); the spotter's walk from the building is the
   reinforcement-like wait — the owner may want a longer purchase; one config value.
3. Ruling: the price comes back the moment the sniper falls; the spotter's walk back is only what is
   seen — a refund that waited for the walk would be lost if the spotter were killed on his way back.
4. Ruling: a purchase that finds a spotter there or on his way (two purchases queued together) is paid
   back — Review focus 2; the upgrade's own "itself absent" requirement and its limit of one stop most
   of them before.
5. Ruling: a spotter bought while the sniper has left the point's radius (during the 5 s) comes out of
   the team's nearest active point, else beside the sniper — Review focus 1: a paid purchase always
   brings its man.
6. Ruling: the binoculars prop goes into the US Lieutenant's animator the spotter already shares with
   the stock Lieutenant (as his carbine did), not into a copy for the spotter; the prop's default state
   is `invisible` — if a Lieutenant whose state is never set shows it, the spotter gets his own copy.
7. Ruling: the Reserves option locks the Spotter upgrade (`Player_SetUpgradeAvailability`) instead of
   the retired button; `game_options`' reserve stage gains a check for it, seen red by putting the old
   lock back.
8. Found on the way (2026-12-09, `blitzkrieg_teams`, row 2's interactive case): the case placed the US
   Motor Pool outside the tester's territory, where it makes nothing (run `20261209T083716Z`); it now
   places its buildings in supply (`World_IsInSupply`) and captures each panel before the press: US 78
   checks, no failure (run `20261209T084735Z`). The British Field Support truck, set up by
   `TZ_SetUpTruck`'s upgrades alone, took the 2-inch mortar's price and made nothing (run
   `20261209T085822Z`); the case now drives it to open ground and sets it up with its own setup
   ability: British 56, Wehrmacht 55, Panzer Elite 69 checks, no failure (commit `9895d94`).
9. Task 2 (Spot's walk), `probe_spotter_spot_walk` (runs `20261209T095901Z`, `100217Z`, `100453Z`): no
   walk within the 110 m range, ordered to the squad or the spotter, nor with a spotter joined by the
   first build's button as in the owner's game; beyond it the squad walked 15.1 m and stood 109.7 m
   from the point, as every targeted ability walks into its range. Nothing in Spot's data makes the
   walk, so the bisection's mutations were not run and Spot's data stays; stage G of `sniper_spotter`
   guards the no-walk within range. Whether a point beyond the range should be refused, or the range
   changed, is the owner's question (asked with the manual scenes).
10. Found by the build checks before the deployment: `build-engine-dll.py --check` failed. The engine
    module committed with smart retreat's Revision 2 (`ffd431a`) held a 462-byte `retreat_target`, the
    committed `retreat-target.asm` assembles to 491 bytes (its inputs unchanged since, the build
    deterministic under three hash seeds): the module had not been rebuilt after the template's last
    edit, so the cases of 2026-12-07 ran the earlier routine. Ruling: rebuild it from the committed
    template (`122c3631…`), deploy it with this revision, and run smart retreat's cases again in the
    regression set — the committed source is the authority; what ran before is no longer what ships.
