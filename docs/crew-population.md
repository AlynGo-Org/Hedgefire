# Crew population

A weapon that its crew serves takes as much of the population cap as it has men on the field: bought, built or captured.
Asked by the owner on 2026-12-17: the 76 mm M5 anti-tank gun has five men and took ten; "identify them all and fix them".

Status: **built and verified in game on 2026-12-17**, all four armies.

## Why they took more

The game adds up `population_ext.personnel_pop` of every entity of a squad. Two kinds of data made that more than the men:

- **The weapon counted too.** A gun took 1 to 8 beside its crew: the M5 5, the 75 mm pack howitzer 7, the Pak 43, the
  300 mm Nebelwerfer and the stock 88 mm Flak 36 8.
- **A crewman counted for two**: the .50 cal, 82nd Airborne and 81 mm mortar teams, the 2-inch, 4.2-inch, 50 mm and
  120 mm mortars, Hedgefire's own Elite Mortar Section (six men, 12).

The Panzer Elite's flak crews were the reverse: the men counted for nothing and the gun for 3 (right, until somebody captured
it) or 8. Six emplacements counted as a building beside the crew they come with (the 76 mm one 3, the US howitzer 12).

## The rule

`scripts/lib/crew-population.js`, with the lists of `config/crew-population.json`:

| What | Population |
| --- | --- |
| Every entity with a `team_weapon_ext` (the gun, the mortar, the machine gun) | 0 |
| Every listed crewman | 1 |
| Every listed emplacement | 0 |

So a lost man frees his place, and a captured gun costs its new crew only. Campaign variants are included. **Free as before:**
the two anti-aircraft guns an Axis HQ starts with, men and gun. The Panzer Elite's share their crewman with the guns a player makes, so
they take a copy of him that stays free (`hedgefire_weapon_flak_crew_starting`).

Not part of it (no crewed weapon): the Stormtroopers, the Knight's Cross Holders, the officers and the Tank Commanders,
whose men count for two in the stock game or in Blitzkrieg, and the medics, who count for nothing.

## Build

Each build that writes such a file applies the layer: the copies from Blitzkrieg (`scripts/lib/blitzkrieg-source.js`), the stock guns
(`build-crew-flight.js`), the stock squads (`build-veterancy.js`). `build-elite-mortar.js` takes its 6 from
`config/elite-mortar.json`. The ten files no other build writes are this build's:

```powershell
node .\scripts\build-crew-population.js --write
node .\scripts\build-crew-population.js --check
```

`--check` walks every squad of the stock data and the mod source whose loadout holds a team weapon (190), and fails when its
population is not the number of its men: a weapon added later cannot bring the defect back.

## Verified

`crew_population` (`tests/runtime/cases/crew_population.scar`), 2026-12-17: every crewed squad an army can own put on the field
alone, and every emplacement with its crew.

| Army | Before | After |
| --- | --- | --- |
| US | 9 of 15 squads wrong (`20261217T111834Z`) | 15 squads, 4 emplacements right |
| British | | 11 squads, 5 emplacements right |
| Wehrmacht | | 11 squads, the emplacement and the free HQ gun right |
| Panzer Elite | | 10 squads and the free HQ gun right |

With the old 76 mm emplacement put back the case failed (3 to 9). The stock game's accounting of a building a player orders was read in
the engine, not run: it reserves the building and its crew with the order and frees the crew's share when the crew
arrives. A scripted order (`Command_PlayerSquadConstructBuilding`) neither pays nor reserves, and the share is freed all
the same, so after one the crew seems to take nothing (`probe_emplacement_population`): a test must not count that way.
