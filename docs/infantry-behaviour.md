# Infantry behaviour in combat

Infantry stop walking toward the enemy in a fight: a squad ordered to attack advances only until most
of its men can fire at its target and takes the best cover around there, and a squad that is shot at
while idle stays where it stands and fires back (a suppressed one still dives for cover, as in the
stock game). Request 5 of the owner's batch of 2026-12-05
([roadmap](roadmap.md#batch-of-2026-12-05)).

Status: **built on 2026-12-05 and verified** for every army with the batch's whole set of cases on 2026-12-07 ([roadmap.md](roadmap.md#verified-together)), but for the
US close approach that stalls at times ([Limits](#limits)) (designed and approved by the owner on
2026-12-05); the idle plan makes no move since 2026-12-06 (ruling 125); the owner's manual test is
pending; not released (releases are on hold). The plan:
[plans/2026-12-05-request-batch.md](plans/2026-12-05-request-batch.md), Task 2.

## Decisions (owner, 2026-12-05)

- On an attack order a squad advances only until its target is within the range at which most of
  its men can fire (owner, answering the design review: not its longest weapon's range, from which
  the riflemen of a squad with one machine gun or scoped rifle could not reach), and takes cover
  around there, backwards too; no repeated bounds forward.
- An idle squad that is shot at stays and takes cover.
- A squad whose weapons are all short-ranged closes to its own range.
- The troops' natural behaviour is kept.

## The stock behaviour

A squad's moves in combat are scripted by its squad AI plans, which `squad_combat_behaviour_ext`
names: `squad_ai_file` when it attacks, `squad_ai_retaliation_file` when it is attacked while idle,
`squad_ai_reaction_file` and `squad_ai_pinned_file`. The plans are Lua files in
`WW2Data.sga: Data/squadai/*.squadai` (no other stock archive has any), built from the actions of
`squadai-util.squadai` (`ACTION_MOVE_POSTURE_EXT(distance_from, distance_percentage,
cover_search_radius, cover_search_angle, formation, pace, min_pace, posture, min_posture,
max_order_delay, allow_backwards, allow_leave_los, always_move)`).

| Plan | Used by (stock squads) | What its file does |
| --- | --- | --- |
| `infantry-plan` | 53, the attack plan of most infantry | Five bounds toward the target: 100 % of the longest range, then 85 % of it, then 70, 75 and 60 % of the **shortest** weapon's range, each looking for cover; two moves for line of sight |
| `cw-infantry-plan`, `pe-infantry-plan` | 6 each | The same pattern for the British and Panzer Elite |
| `engineer-attack-plan` | the US Engineers | Bounds to 95, 80 and 75 % |
| `infantry-idle-plan` | 71, the retaliation plan | One move to 98 % of the shortest weapon's range |
| `cw-infantry-idle-plan` | 16 British squads (11 as retaliation, 5 as attack plan) | Nothing: no archive holds the file, so these squads have no plan there |
| `default-plan` | 59: the attack and retaliation plan of officers, medics, command squads and captured-gun crews | One move to 95 % of the longest range |
| `reaction-plan`, `pinned-reaction-plan` | reaction and pinned | A dive for cover away from the target; a 7.5 s stop |

Blitzkrieg ships its own copies of these files (`BKData.sga`, `BKDataPatch.sga`). It comments out the
line-of-sight moves of `infantry-plan` and the single moves of `infantry-idle-plan`, `default-plan`
and the British and Panzer Elite plans, and keeps the forward bounds.

Measured in game (`probe_infantry_stock_moves`, run `20261205T175505Z`; `infantry_behaviour` on the
stock plans, runs `20261205T184645Z` to `185058Z`, every army, fixed starts), with a rifle squad 50 m
from enemy riflemen held in place:

- **Attack-move:** the bounds run: rifle squads stop at 23 to 25 m. With one man holding a heavy
  machine gun (45 m) they first stop at the gun's range, then bound on to 23 to 26 m; the Panzer
  Elite's stays at the gun's range (38 m), one of its three men firing.
- **Attack order:** the engine itself brings the squad into range, to 24 to 32 m, and the plan moves
  it no further.
- **Idle under fire:** a squad shot at by a machine gun 38 to 43 m away, beyond its sight and range,
  creeps toward it, 5 to 9 m in 40 s (a gun 44.6 m away drew no answer).
- **Close-range squads:** US Engineers stop at 16 to 18 m, Pioneers at 13 m, Commandos at 24 to 25 m,
  60 % or more of their range, where their submachine guns hit poorly (Sten: 0.75 at 8 m, 0.2 at
  17 m, 0.1 at 35 m).

## Design

Hedgefire ships loose copies of the stock files under the same names in `Hedgefire/Data/squadai/`,
as Blitzkrieg does. `scripts/build-infantry-behaviour.js` writes them from each stock file's header
(its import and battle chatter) and a new plan table; the values are in
[`config/infantry-behaviour.json`](../config/infantry-behaviour.json).

- **Attack plans** (`infantry-plan`, `cw-infantry-plan`, `pe-infantry-plan`): one move to 90 % of
  each element's shortest weapon range (`DT_MIN_ELEM_RANGE`: the riflemen's, not a held machine
  gun's), into the best cover within 3.5 m on any side, so that cover behind still lies in range
  (`allow_backwards`), and only when the target is not already in range (`always_move` false). Then,
  for as long as the attack lasts: 2 to 4 s holding fire, and a keeping move to 100 % of that range
  without a cover search and without stepping back, repeated (`PHASE_GOTO`). It moves only when the
  target has gone out of range, so the squad follows a target that pulls back. Without the loop, an
  attack order carried the squad on to 70 % of its range once the plan ended (run
  `20261205T180851Z`); repeating the cover move instead crept 3 to 6 m closer each time (run
  `20261205T181142Z`).
- **The close-range plan** (`engineer-attack-plan`, the stock plan of the US Engineers'
  submachine guns): one move to 50 % of the range, the weapons' medium distance (Sten 17 of 35 m,
  the Engineers' and Pioneers' 10 of 20 m), into cover within 2.5 m; then the same loop, keeping the
  target within 55 %, which also finishes an approach a pin cut short (at 75 % the Engineers stayed
  at 15.4 m, run `20261205T185918Z`).
- **The squad layer** (`scripts/lib/infantry-behaviour.js`): a squad that names a rifle plan and
  whose men mostly carry a weapon hitting at most 0.3 at its medium distance gets the close-range
  plan (`Engineer-attack-plan`): the Commandos (seven squad files, campaign ones included) and the
  Pioneers (four). No distance type of a plan tells such a squad from riflemen: every stock rifle and
  submachine gun reaches 35 m (the Sten as the Garand), and a plan sees only ranges. Every build that
  writes a squad file applies the layer after the other squad layers (`build-veterancy.js`,
  `build-squad-weapons.js`, `build-garrison-repair.js`, `build-elite-mortar.js`);
  `build-infantry-behaviour.js` writes the one squad no other build writes (the Commando mortar
  squad) and its `--check` verifies every squad file.
- **The idle plan** (`infantry-idle-plan`, the line infantry's retaliation plan): no move. A squad
  shot at while idle stays where it stands and fires back from there, as the British squads do, whose
  `cw-infantry-idle-plan` no archive holds (an idle Tommy squad under machine-gun fire from beyond its
  range moved 2.6 m and came no closer, run `20261205T184125Z`); a squad that is suppressed still
  dives for cover by its stock reaction plan. The plan file holds no phase, as the stock `empty-plan`
  holds none (ruling 125 of the [plan's run record](plans/2026-12-05-request-batch.md#run-record)).
  The first version (2026-12-05) took the best cover within 6 m that did not bring the squad closer
  (`DT_AWAY_FROM_TARGET`) and stayed there 100 s. The plan also runs when the squad only meets the
  enemy, so when two idle squads met near the edge of their range each stepped 2 to 4 m back and
  neither could reach the other again: whole squads whose centres stood 35 to 39 m apart traded one
  volley and then none for 36 s, where with no move they fired in every 4 s reading
  (`probe_idle_contact`, run `20261206T115142Z`; found by `blitzkrieg_weapons`, run
  `20261206T114030Z`).
- **Not copied:** `default-plan`, which the design listed as an idle plan: it is also the attack plan
  of the officers, which the design leaves untouched, and of medics, command squads and the crews of
  captured guns, so a copy would change how they attack (ruling, 2026-12-05);
  `cw-infantry-idle-plan` (no stock file: the British squads that name it have no plan there, and
  adding the file would start one); weapon teams, snipers, officers, vehicles, the reaction and
  pinned plans.

### Limits

- A squad's plan is fixed in its squad file, so a rifle squad re-armed with submachine guns (picked
  up or bought) keeps the rifle plan and stops where rifles fire. `Squad_SetAttackPlan(squad, plan)`
  (stock `groups.scar`) changes one squad's plan at run time; following each squad's weapons that way
  would take a SCAR rule, which the design did not choose.
- The attack order's own approach (24 to 32 m) is the engine's: the plan does not pull a squad back
  that the order brought closer.
- The close plan's approach does not always run: in `infantry_behaviour`'s stage D the US Engineers'
  attack-move sometimes stops 15.2 to 16.0 m from the target, where the engine's own approach stops,
  and stays. It did in runs of the design (`20261205T175121Z`, `182226Z`, `183246Z`, `185918Z`), in
  `20261206T115811Z`, `120544Z` and `121106Z`, and in 3 of the 14 US runs of Task 15's regression set
  (`20261206T211838Z` 15.5 m, `20261207T002414Z` 16.0 m, `012840Z` 15.8 m; the others ended 9.7 to
  13.3 m away), and in the one US run of the set of 2026-12-10 (`20261210T174259Z`, 15.7 m;
  [roadmap.md](roadmap.md#verified-together-2026-12-10)). The states the case logs every 5 s show the stalled squad attack-moving, under fire,
  all three men firing, neither pinned nor suppressed, its target not moved: it stops 10 s after the
  start, where a closing squad goes on to 13.2 m within the next 5 s (`20261207T013027Z`). The
  plan's move does not run, and SCAR does not show why. In the same scene repeated on its own the
  approach ended 9.6 to 13.7 m away in 16 trials with either idle plan (`probe_close_approach`, runs
  `20261206T125114Z` and `125333Z`), so the stall depends on what came before in the game; the
  Wehrmacht's Pioneers (10.3 m) and the Commandos (19.8 of 35 m) closed in the set's runs. A keeping
  move that also moves while the target stands within the weapons' range (`always_move`) made it
  worse: 4 of 8 trials stood 15.5 to 18.1 m away (run `20261206T124101Z`). Open; the case fails when
  it happens (plan Run record, rulings 126 and 159).

## Approaches considered

| Approach | Verdict |
| --- | --- |
| Hedgefire copies of the squad AI plans (chosen) | The behaviour lives in these files; Blitzkrieg's precedent shows a mod's copies are used |
| Blitzkrieg's `hold_ground` toggle | A button the player must press; the default behaviour stays the same |
| A SCAR rule that stops squads that advance without an order | Fights the engine every tick and cannot tell a bound from a cover search |

## Verification

- `infantry_behaviour` (`tests/runtime/cases/`), run with `--game-option SLOC=1` for each army:
  attack-move, the same with a held heavy machine gun, an attack order, an idle squad under machine-gun
  fire, the close-range squad, and damage. Final runs, all passing: `20261205T191039Z` (US, 15
  checks), `191201Z` (Wehrmacht, 15), `191323Z` (British, 15), `191446Z` (Panzer Elite, 13; it has
  no close-range squad). Distances in those runs: attack-move 32.4 to 33.8 m, with the held gun 32.9
  to 35.8 m, attack order 27.5 to 31.8 m; Engineers 10.3 m, Pioneers 9.9 m, Commandos 20.3 m; the
  idle squads ended 2.2 to 5.0 m farther from the gun. On the stock plans the same case failed in
  every army (runs `20261205T184645Z` to `185058Z`, 5 or 6 failures each).
- With the idle plan that makes no move (2026-12-06): `20261206T115937Z` (British, 15 checks),
  `120102Z` (Wehrmacht, 15) and `120228Z` (Panzer Elite, 13) passing; the US runs `115811Z`,
  `120544Z`, `121106Z` and `121233Z` passing all but stage D (see Limits). Stage C in all of them:
  the idle squad under machine-gun fire moved 1.6 to 3.2 m, from 1.5 m nearer to 2.4 m farther from
  the gun (the suppressed squad's stock dive for cover). Stage E: 212 to 315 (US), 720, 340 and 336.
  `probe_idle_contact`: two idle squads near the edge of their range fired in every 4 s reading at
  centre gaps of 35 to 39 m (run `20261206T115646Z`), where with the cover move they traded one volley
  and stopped (`20261206T115142Z`).
- Damage, stage E (three 30 s attack-moves on a target healed every second, its losses counted):
  stock 342, 720, 190 and 276 (US, Wehrmacht, British, Panzer Elite: 1,528 in all); new 211, 615,
  360 and 348 (1,534; runs `20261205T185243Z` to `185653Z`) and 300, 555, 475 and 396 (1,726; the
  final runs). The design's "within 25 % of the stock run" holds on the four armies' total; one
  army's run varies 0.62 to 2.5 times the stock (the noise of a single fight), so the case checks
  that each keeps at least half. By the weapons' accuracy tables the new distance costs 14 to 20 %
  per shot.
- Regressions, all passing: `squad_weapons_capacity` (`20261205T191620Z`, 10 checks),
  `squad_weapons_drop` (`191741Z`, 64), `veterancy_five_ranks` (`191900Z`, 24),
  `ai_weapon_production` (`192029Z`, 6), `garrison_repair_armies --race axis` (`192309Z`, 52; the
  Pioneers' file changed). Start-up check: 20 of 20 starts clean (`20261205T192432Z-boots`).
- Stage D's bound since Task 15 (2026-12-07): at most 55 % of the weapons' range plus 3 m (14 m for
  the US Engineers), not 60 %: the close plan moves to 50 % into cover within 2.5 m and keeps the
  target within 55 %, and the case measures the squad's centre, not its men; approaches that ran
  ended 12.2 and 12.7 m away and failed the old bound (`20261206T221725Z`, `221904Z`).
- Regression set (Task 15, 2026-12-07): the four armies' runs passed with every other case on the
  final deployment, but for the US stall above; the runs are listed once, in
  [roadmap.md](roadmap.md#verified-together).
- The owner's manual test (2026-12-07, US, 45 minutes): the riflemen, the Engineers and the idle
  squad under fire all as designed.
- By hand: the manual scene `tests/runtime/play/infantry_behaviour.scar` (its squads checked in
  place for the US and the British before it was handed over).
