# Blitzkrieg vehicles

Blitzkrieg's vehicles join Hedgefire's production buildings, each army's in the place that fits it,
copied into Hedgefire with everything they need, so Blitzkrieg need not be installed. Requested by
the owner on 2026-12-07 ([roadmap](roadmap.md#requests-of-2026-12-07)); the copies follow the rules of
[blitzkrieg-architecture.md](blitzkrieg-architecture.md), as Blitzkrieg's weapons did
([blitzkrieg-weapons.md](blitzkrieg-weapons.md)).

Status: **requested and scoped on 2026-12-07**; the inventory, the placement table and the design
come to the owner for approval before anything is built. Last in the order of work (owner,
2026-12-07), after smart retreat's and the sniper spotter's revisions, Blitzkrieg's weapons and
pick-up for every infantry squad.

## Decisions (owner, 2026-12-07)

- The request: "I want all the vehicles of the Blitzkrieg mod added, each army's, in its proper
  place in the factories. Make sure all their belongings are moved over too, so that we have no
  errors."
- **Scope:** every distinct vehicle of each army: tanks, armoured cars, half-tracks, trucks and
  support vehicles, each once (its variants count once, as for the weapons). Aircraft, off-map
  call-ins and vehicles only the campaign uses stay out. The full list, with the building each
  vehicle goes to, comes to the owner for approval first.
- **Statistics on the stock scale**, as for the weapons: each vehicle matches the stock vehicle of its
  class and keeps Blitzkrieg's differences from it.
- **Everything that belongs to a vehicle comes with it:** models, textures, animations, effects,
  sounds, weapons, abilities, upgrades, icons and strings; no reference to a Blitzkrieg file remains,
  and the game logs show no new error.

## Measured

- Blitzkrieg's `sbps/races/<army>/vehicles` hold 55 squad files for the US, 61 for the British, 80
  for the Wehrmacht and 67 for the Panzer Elite (2026-12-07), stock vehicles, variants and towed
  guns among them; the inventory separates the distinct new vehicles.
