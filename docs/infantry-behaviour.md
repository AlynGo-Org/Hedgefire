# Infantry behaviour in combat

Infantry stop walking toward the enemy in a fight: a squad ordered to attack advances only until most
of its men can fire at its target and takes the best cover around there, and a squad that is shot at
while idle stays and takes cover. Request 5 of the owner's batch of 2026-12-05
([roadmap](roadmap.md#batch-of-2026-12-05)).

Status: **designed and approved by the owner on 2026-12-05** (after the agent's review and the owner's). Not built yet; the plan: [plans/2026-12-05-request-batch.md](plans/2026-12-05-request-batch.md).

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
`WW2Data.sga: Data/squadai/*.squadai`, built from the actions of `squadai-util.squadai`
(`ACTION_MOVE_POSTURE_EXT(distance_from, distance_percentage, cover_search_radius,
cover_search_angle, formation, pace, min_pace, posture, min_posture, max_order_delay,
allow_backwards, allow_leave_los, always_move)`).

| Plan | Used by (stock squads) | What it does |
| --- | --- | --- |
| `infantry-plan` | 53, the attack plan of most infantry | Five bounds toward the target: 100 % of the longest range, then 85 % of it, then 70, 75 and 60 % of the **shortest** weapon's range, each looking for cover; two moves for line of sight |
| `cw-infantry-plan`, `pe-infantry-plan` | 6 each | The same pattern for the British and Panzer Elite |
| `infantry-idle-plan` | 71, the retaliation plan | One move to 98 % of the shortest weapon's range |
| `cw-infantry-idle-plan` | 16 British squads (11 as retaliation, 5 as attack plan) | Nothing: no archive holds the file, so these squads have no plan there |
| `default-plan` | 59 | One move to 95 % of the longest range |
| `reaction-plan`, `pinned-reaction-plan` | reaction and pinned | A dive for cover away from the target |

Blitzkrieg ships its own copies of these files (`BKData.sga`, `BKDataPatch.sga`). It comments out the
line-of-sight moves of `infantry-plan` and the single moves of `infantry-idle-plan`, `default-plan`
and the British and Panzer Elite plans, and keeps the forward bounds.

## Design

Hedgefire ships loose copies of the stock files under the same names in `Hedgefire/Data/squadai/`,
as Blitzkrieg does, written by `scripts/build-infantry-behaviour.js` from the stock text with listed
edits (`config/infantry-behaviour.json`), as the project's AI script copies are
([`config/ai-scripts.json`](../config/ai-scripts.json)):

- **Attack plans** (`infantry-plan`, `cw-infantry-plan`, `pe-infantry-plan`,
  `engineer-attack-plan`): one move only, to the range at which most of the squad's men can fire,
  cover searched within 10 m and on every side (`allow_backwards` true), and only when needed
  (`always_move` false); then the stock waits and returns of fire, without the later bounds and
  without the line-of-sight moves. The plan's distance types are the squad's longest range
  (`DT_MAX_SQUAD_RANGE`) and each element's shortest (`DT_MIN_ELEM_RANGE`, an element being the
  core, a flank or the scout of the squad formation); the build measures which type and percentage
  give "most of the men", per plan, and records it. A squad of short-ranged weapons still closes to
  its range.
- **Idle plans** (`infantry-idle-plan`, `default-plan`): no move toward the attacker; a search for
  cover within 6 m that never brings the squad closer (`DT_AWAY_FROM_TARGET`, as `reaction-plan`
  does). `cw-infantry-idle-plan` is not added: the British squads that name it have no plan there
  today, and adding the file would start one.
- Untouched: weapon teams, snipers, officers, vehicles, the reaction and pinned plans.

The exact percentages and radii are tuned in the build by measurement against the goals above; each
value and the run that chose it are recorded here.

## Approaches considered

| Approach | Verdict |
| --- | --- |
| Hedgefire copies of the squad AI plans (chosen) | The behaviour lives in these files; Blitzkrieg's precedent shows a mod's copies are used |
| Blitzkrieg's `hold_ground` toggle | A button the player must press; the default behaviour stays the same |
| A SCAR rule that stops squads that advance without an order | Fights the engine every tick and cannot tell a bound from a cover search |

## Verification

- `infantry_behaviour` (new case, US and Wehrmacht, with the stock plans as the baseline run): Riflemen
  ordered to attack Grenadiers 50 m away stop within their range and do not close further over 30 s
  (the stock plan closes to about 60 % of the range); Riflemen holding a sharpshooter rifle stop where
  the other riflemen can fire, not at the scoped rifle's range; an idle squad shot at from beyond its
  range moves less than 6 m and never toward the shooter; a Thompson-armed squad closes to its range;
  the attackers' hits keep landing (damage dealt within 25 % of the stock run's).
- Regressions: every case with infantry combat (`squad_weapons_*`, `veterancy_five_ranks`).
- By hand: the manual scene `infantry_behaviour`.
