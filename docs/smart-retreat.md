# Smart retreat

A retreating squad goes to the nearest place where it can be reinforced, its own or a teammate's,
instead of always to the HQ; engineers still go to the HQ. Request 6 of the owner's batch of
2026-12-05 ([roadmap](roadmap.md#batch-of-2026-12-05)).

Status: **designed and approved by the owner on 2026-12-05** (after the agent's review and the owner's). Not built yet; the plan: [plans/2026-12-05-request-batch.md](plans/2026-12-05-request-batch.md).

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

## The stock behaviour

- A squad retreats to buildings whose unit types are in its `squad_retreat_ext.retreat_building_types`
  (stock: `hq`, `hq_wreck`, `retreat_target`); in Skirmish only HQs carry those types.
- **The engine does not pick the nearest target.** With a second HQ (`hq_2`) placed 110 m forward,
  Riflemen 50 m from the stock HQ and 71 m from the second both retreated to the second, as did
  Riflemen beside it (`probe_batch_feasibility`, run `20261205T152452Z`).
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

## Design

### The SCAR rule

One rule, `hedgefire_smart_retreat`, in Hedgefire's copy of `scarutil.scar` (template
`scripts/templates/smart-retreat.scar`), every 0.25 s under `pcall`:

1. **A new retreat.** A squad whose active command has become the retreat state and that the rule has
   not yet handled in this retreat. A squad of the crew flight rule ([crew-flight.md](crew-flight.md))
   is never one: its retreat leads off the map.
2. **Candidates.** The owner's and teammates' (`Player_GetTeam`) entities of the reinforcement-point
   blueprints in `config/smart-retreat.json`, written by `scripts/build-smart-retreat.js` from every
   blueprint with a reinforce radius, less the half-tracks. A British truck counts only while set up
   and a house only once converted; how each state is read is settled by a probe in the build
   (an upgrade the setup or conversion adds, or the spawner's state).
3. **Engineers.** Squads of the engineer blueprints listed there are not turned: the engine's own
   retreat already takes them to their HQ (its retreat types are the HQ's), its wreck included.
4. **Nearest.** By straight-line distance from the squad. The squad is ordered
   `Cmd_Retreat(group, position)` to the target building's position; the path ends at the building's
   edge, inside its reinforce radius, as the engine's own retreat ends at the HQ. If no candidate
   exists, the engine's own retreat stands.
5. **Done.** When the retreat state ends, the squad is forgotten until its next retreat.

The rule runs in Skirmish and LAN games only (the agent's call): campaign missions are written around
their own retreat points (`sp_retreat_point`, the `retreat_target` unit type) and keep the stock
retreat. How the rule tells a mission from a skirmish is settled in the build from the stock scripts.

### A teammate's points

The stock game already reinforces a squad at a teammate's point (measured, above), so the engine
does not change; the rule only has to send the squad there.

### The Replacement Depot

Its SCAR rule ([base-reinforcement.md](base-reinforcement.md#the-hq-upgrade)) tests a short squad
against the reinforce radius of every reinforcement point of its player, from the same blueprint list
as the retreat (a British truck while set up, a house once converted), instead of the HQs alone.
Cost and time per soldier stay the Reinforce button's. It passes over two kinds of short squad that
are short by design: a fleeing crewman ([crew-flight.md](crew-flight.md)) and a US sniper squad whose
spotter row is empty ([sniper-spotter.md](sniper-spotter.md), whose spotter comes only through its
button). The upgrade's help text, the README and `changes.md` say "at every reinforcement point"
instead of "near the HQ".

### Harness

The runtime launcher gets teams: `--ally-race` adds an AI teammate on the tester's team on a map with
four starts (one start left empty or a second enemy), so cases about teammates can run.

## Approaches considered

| Approach | Verdict |
| --- | --- |
| A SCAR rule that turns a new retreat toward the nearest point (chosen) | A retreat to a point is measured to keep the retreat; works for teammates' buildings without changing the engine's target choice |
| A unit type on every reinforcement building in the squads' retreat lists | The engine does not pick the nearest (measured), so squads would run to an arbitrary one |
| Patch the engine's target choice | Possible, but the SCAR route is measured and needs no patch |

## Verification

- `smart_retreat` (new case, four armies, with a teammate): a squad nearer its own Barracks than its
  HQ retreats to the Barracks and can reinforce there; nearer a teammate's building, it goes there and
  reinforces there (`Cmd_ReinforceUnit` accepted and charged); a half-track nearer than every building
  is passed over; engineers go to their HQ; a packed British truck is passed over and a set-up one
  taken; a converted house is taken; the retreat state and speed hold all the way. The AI's squads
  retreat the same way. With the Replacement Depot bought, a squad that stops at a forward Barracks
  is refilled there at the Reinforce button's cost and time.
- Regressions: base reinforcement (`base_reinforcement_hq` extended to a forward point), garrison
  repair.
- By hand: the manual scene `smart_retreat`, LAN and campaign.
