# Sniper spotter

A US sniper who reaches his fifth star can call a spotter: a second man with a carbine and binoculars
who joins his squad and, while he lives, lets the sniper see and hit farther and more surely.
Request 4 of the owner's batch of 2026-12-05 ([roadmap](roadmap.md#batch-of-2026-12-05)).

Status: **designed and approved by the owner on 2026-12-05** (after the agent's review and the owner's). Not built yet; the plan: [plans/2026-12-05-request-batch.md](plans/2026-12-05-request-batch.md).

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

## Precedents and measurements

- Blitzkrieg's British `artillery_spotter_squad` holds two entity types (`artillery_spotter` and
  `artillery_spotter_2nd_man`); its `spotting` ability (targeted, range 90 m) plays the binocular
  animation, switches the weapon off while it runs (`enable_weapon_modifier` on `hardpoint_01`) and
  reveals the target area (`reveal_area`); its `sniper_sight_bonus` is an always-on sight addition.
- Measured (`probe_batch_feasibility`, run `20261205T152300Z`): one instant reinforcement fills the
  first loadout row with room (a sergeant lost alone came back; a rifleman and the sergeant lost, a
  rifleman came first). Run `20261205T152626Z`: `Cmd_InstantReinforceUnit` adds men far from every
  reinforcement point.
- `Squad_Merge` cannot join a spotter to a sniper: it merges only squads of the same blueprint (stock
  `scar/groups.scar`).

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

## Approaches considered

| Approach | Verdict |
| --- | --- |
| A spotter row in the sniper's squad, filled by a scripted instant reinforcement (chosen) | Row order and instant reinforcement measured; one squad, one selection, the sniper keeps his veterancy |
| `Squad_Merge` of a spotter squad | Merges only squads of the same blueprint |
| A rank's squad-size modifier | Raises every row of the squad (measured for Riflemen), so it would also allow a second sniper |
| A separate spotter squad that follows the sniper | Two squads, two selections; not a team |

## Verification

- `sniper_spotter` (new case, US): below rank 5 no button and no Reinforce button; at rank 5 the
  button shows; pressed (posted click), 120 manpower goes and the spotter joins (two men); the sniper's
  sight reads 110 m (`Entity_GetSightOuterRadius`), his rifle engages a truck at 115 m that a five-star
  sniper without a spotter leaves alone, and his hits on a moving target rise by about 25 %; Spot
  reveals a hidden point; the spotter killed: bonuses gone, button back, bought again; the sniper
  killed with the spotter alive: the spotter flees off the map. The opponent's AI sniper at rank 5
  gets a spotter.
- Screenshots: the button, the two-man badge, the spotter's model with binoculars during Spot.
- By hand: the manual scene `sniper_spotter`.
