# Roadmap

Requests from the owner that are not built yet, with their status and their design. Each design
holds the request's decisions, what was read and measured, and its verification; what is built is
listed in [`changes.md`](changes.md).

## Batch of 2026-12-05

Received on 2026-12-05 as one batch. The owner's process for it: every request is clarified until it
is clear and known to be feasible, then recorded; then all of them are built and tested in one run,
in an order the agent chooses; at the end a manual test scene is prepared and started for each.
Clarified the same day in seven rounds of questions, with one round more after an independent
builder's review of the designs; the engine behaviours the designs rest on were measured first
(`probe_batch_feasibility`) or read in the disassembly where noted.

| # | Request (the owner's words, translated) | Design | Status |
| --- | --- | --- | --- |
| 1 | Some squads die when one man is left: a three-man mortar team's third man is killed automatically when the other two die. This is unnatural. Find every squad in the game whose last man is killed automatically and change it: when that man is left alone, he flees out of the game, running at his full natural speed to the side of the map, leaving it, and disappearing. | [crew-flight.md](crew-flight.md) | Built 2026-12-05, tested in game for all four armies; manual test pending |
| 2 | Blitzkrieg has several game modes that can be chosen when the game is set up and the map selected. Research them, report, and decide together which ones Hedgefire gets. | [game-options.md](game-options.md) | Approved 2026-12-05; being built |
| 3 | Blitzkrieg designs many weapons and gives them to the armies in different forms. Add those weapons to Hedgefire, with a proposal of how they enter the game and its gameplay. | [blitzkrieg-weapons.md](blitzkrieg-weapons.md) | Approved 2026-12-05; being built |
| 4 | When a US sniper reaches his fifth star, he can add a partner. The second man of the two-man team is a spotter: a simple weapon, but binoculars as his main tool, to extend the sniper's sight, as real snipers have an assistant for sight and guidance. The spotter's presence gives the sniper abilities such as more accuracy, sight and range. | [sniper-spotter.md](sniper-spotter.md) | Built 2026-12-06, tested in game (US, the AI's sniper included); manual test pending |
| 5 | In combat, infantry keep moving toward the enemy and expose themselves. Remove the pointless forward moves; keep the troops' natural behaviour, but keep the distance to the enemy and pick the best positions. | [infantry-behaviour.md](infantry-behaviour.md) | Built 2026-12-05, tested in game for all four armies; manual test pending |
| 6 | Retreat should be smart: not always to the base, but to the nearest place where the squad can be reinforced, which may be the nearest building that reinforces, even a teammate's. Exception: engineers always return to the base or main HQ. | [smart-retreat.md](smart-retreat.md) | Built 2026-12-05, tested in game for all four armies (with one change in Hedgefire's engine module); manual test pending |
| 7 | An option in which no army can use the Company Commander (the support doctrines). | [game-options.md](game-options.md) | Approved 2026-12-05; being built |

### How the designs meet

Found in the agent's review of the designs before the owner's (2026-12-05), and written into them:

- A fleeing crewman ([crew-flight.md](crew-flight.md)) is passed over by the smart retreat, the
  Replacement Depot's refill and the reserves count; a US sniper squad whose spotter row is empty is
  passed over by the Depot, which fills squads short of their maximum.
- The reserves count every soldier from every source (production, the Reinforce button, the Depot, a
  spotter, a heavy weapon's crew) and never the shops' stand-in squads.
- Infantry only locks towed guns, those of the shops' heavy weapons page included.
- Blitzkrieg's two-man team weapons follow crew flight, and their capture squads too.
- The five-star sniper's rank modifiers reach his spotter's carbine as well (measured), so its
  distances allow for them and he fires as far as a stock carbine
  ([sniper-spotter.md](sniper-spotter.md#as-built)).
- Every new SCAR rule follows the multiplayer rule of
  [blitzkrieg-architecture.md](blitzkrieg-architecture.md#rules-for-future-features), and the batch's
  rules are measured together with about 300 squads on the map.

Decisions that reach beyond one design: the game's executable may change for the lobby (owner,
2026-12-05; [game-options.md](game-options.md#decisions-owner-2026-12-05)); the Replacement Depot
refills at every reinforcement point ([base-reinforcement.md](base-reinforcement.md#decisions-user-2026-11-30));
automated tests may click in the test game's window for the lobby, the Spotter button and the shops'
new pages ([runtime-testing.md](runtime-testing.md)).
