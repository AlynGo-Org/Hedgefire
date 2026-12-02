# Weapon production

One building per army makes infantry weapons and puts them on the ground in front of itself, where
any squad can pick them up:

| Army | Building | Sells |
| --- | --- | --- |
| US | Supply Yard | the Allied list (US and British weapons) |
| British | Headquarters Command Truck | the Allied list |
| Wehrmacht | Kampfkraft Centre | the Axis list (Wehrmacht and Panzer Elite weapons) |
| Panzer Elite | Logistik Kompanie | the Axis list |

Two buttons on each of these buildings open a submenu: a page of anti-tank weapons or a page of
infantry weapons. On a page, the building's own buttons give way to the weapons. A weapon is made
like a unit: it waits in the building's queue with a progress bar, several of one weapon can be
queued, and a cancelled one is refunded.

Status: **design approved by the owner on 2026-12-02.** Nothing is built yet.

## Decisions (owner, 2026-12-02)

- Wanted: "In the Wehrmacht's unit upgrade buildings and in the US upgrade building, add the ability
  to produce weapons. Add a submenu for it: entering it switches the building's options to buying
  weapons. The US must be able to produce every hand-held weapon that US and British infantry can
  have, and the Germans every weapon the Wehrmacht and the Panzer Elite can have. Choose the time and
  resource costs yourself, by each weapon's power and abilities. When a weapon is ready, release it
  in front of the building."
- Buildings: "Supply Yard and Kampfkraft Centre", the two buildings whose only work is upgrades.
- Panzer Elite and British: "yes, they get it too": the Logistik Kompanie and the British HQ, each with
  its side's list.
- Weapons: "all, with a ground version made" for the weapons that the game never puts on the ground.
- Production: "like making units". The alternative, one of each weapon at a time like research, was
  declined.
- Prices and times: left to the designer, by each weapon's power (section 2).

## What exists (stock data and Blitzkrieg, read 2026-12-02)

**The buildings' command cards.** Twelve cells, numbered by row (1 to 4, 5 to 8, 9 to 12). A building
that makes units shows its rally point at 12, which no attribute file names
([measured](blitzkrieg-architecture.md#measured-in-game)). Every squad, upgrade and ability it offers
asks for a cell (`ui_group_position`; for a squad, in `squad_ui_ext`). Two buttons that ask for one
cell take turns only when requirements show one at a time: the British truck's squads share 1 and
2, and Blitzkrieg's Krieg Barracks gives its submenu's squads the cells of the squads they replace.

| Building | Blueprint | Its own buttons today |
| --- | --- | --- |
| Supply Yard | `ebps/races/allies/buildings/quarter_master` | two resource upgrades at 1 and 2; makes no units, but has a `spawner_ext` |
| Kampfkraft Centre | `ebps/races/axis/buildings/quarter_master` (Hedgefire's, from `build-veterancy.js`) | the next level of each of four veterancy groups at 1 to 4 (twenty upgrades, four shown); makes no units, but has a `spawner_ext` |
| Logistik Kompanie | `ebps/races/axis_panzer_elite/buildings/logistik_kompanie` | three vehicles at 1 to 3, an off-map bombardment at 6, upgrades at 9 and 10 |
| Headquarters Command Truck | `ebps/races/allies_commonwealth/vehicles/hq` and `hq_reinforcement` (Hedgefire's, from the HQ layer) | seven squads at 1, 2, 3 and 6, Replacement Depot at 4, the set-up and mobility controls at 9; economy and speed upgrades in the unit upgrade panel |

**Weapons.** The hand-held infantry weapons of each side. A ground version is the entity a squad
picks up (a slot item's `drop_item_entity`).

| Side | Has a ground version in use | Has one that nothing uses | Has none |
| --- | --- | --- | --- |
| Allied | M9 bazooka, M18 recoilless rifle, BAR, M1919, .50 cal, PIAT, Bren, Boys anti-tank rifle | Thompson (`allied_m1_thompson_item`, drawn with the BAR prop) | M2 flamethrower, the British sharpshooter rifle, the Tommies' rifle grenade (a Lee-Enfield with a launcher) |
| Axis | Panzerschreck (a Wehrmacht and a Panzer Elite version), MG42, MG42 HMG | MP44 (`axis_mp44_item`, with the stock MP44 prop) | MP40, G43, FG42, Flammenwerfer 42 |

Campaign variants (`trun_`, `villers_bocage_`, `la_fiere_`) are left out. So are the Panzerfaust (a
single-shot item, as in [`squad-weapons.md`](squad-weapons.md#3-drop)), grenades, explosives and
tools, and the guns that are only a unit's own weapon (line rifles, snipers' rifles), which no squad
buys or picks up.

**Precedents.**

1. **A submenu on a building.** Blitzkrieg's `abilities/building_submenue` is a toggle at cell 11
   (`ui_alternate_icon` `commands/icon_command_build_more`). Switched on, it adds the marker upgrade
   `upgrade/ability_lock_out_submenue` to the building; switched off, it removes it. The building's
   squads carry `required_entity_upgrade` on that marker with reason `display`: `is_present` true for
   the submenu's squads, false for the others. Blitzkrieg puts it on its Krieg Barracks (nineteen
   squads), its Motor Pools, **the Panzer Elite Logistik Kompanie and the British HQ trucks**. Its
   British HQ upgrades are gated the same way (`commonwealth_munition_upkeep_upgrade_basic`).
2. **A ground weapon made by data.** Blitzkrieg's supply crates (`ebps/props/supply_drop_*`) run
   `ability_action/spawn_entity` with `player_owned` false. Each crate puts three ground weapons into
   the world when it is created. The stock data uses the same action in 36 files for mines, booby
   traps and smoke (for example `abilities/greyhound_mines`), never for a ground weapon. Its fields are
   the blueprint, a target filter, a duration, `player_owned` and `permanent`: no offset.
   ([`squad-weapons.md`](squad-weapons.md#approaches-considered) said until 2026-12-02 that neither
   the stock data nor Blitzkrieg uses it.)
3. **A ground weapon placed by SCAR.** The stock Villers-Bocage drop and this project's Drop rule
   (`Util_CreateEntities(nil, ...)`, measured: any squad picks such a weapon up).
4. **New ground versions.** Blitzkrieg made ground versions of the FG42 (with the stock MP44 prop
   model), the MP40 and the Thompson (with prop models of its own), and the MG34, M1919A6 and M1941.
5. **No building makes entities.** No stock or Blitzkrieg building lists one in
   `spawner_ext.entity_table`: buildings make squads and upgrades only.

## Approaches considered

- **Production.** Chosen by the owner: like units. Each weapon is a squad blueprint, a stand-in that
  the building makes and that becomes the ground weapon as soon as it appears. Declined by the owner:
  like research, which allows one of each weapon in the queue at a time. Rejected: the building
  making the ground weapon itself, since no building makes entities (precedent 5).
- **Turning the stand-in into the weapon.** Chosen: a SCAR rule, as the Drop rule does. It places the
  weapon on a ring at the stand-in's spot, at fixed offsets, and removes the stand-in. Rejected: data
  alone, with `spawn_entity` in the stand-in's creation actions (precedent 2). That action takes no
  offset, so five weapons from one queue would lie in one spot and look like one. The stand-in would
  also have to die, because the ability, upgrade and critical action lists have no action that removes
  a squad without killing it.
- **Submenu.** Chosen: Blitzkrieg's building submenu (precedent 1), twice per building, one page by
  role. A page has ten cells for weapons: 1 to 11, less its own button (12 is the rally point). The
  Allied list has twelve weapons, so one page cannot hold it. Rejected: one page with a weapon fewer
  (the owner asked for all). Rejected: a "Weapons" button that opens a choice of two pages, which costs
  a click more each time for the same weapons.

## 1. Pages

- Each shop building owns two toggles: `hedgefire_weapons_page_anti_tank` and
  `hedgefire_weapons_page_infantry`. They are copies of Blitzkrieg's `building_submenue`: no cost, one
  second's recharge, usable while a squad is inside. Switched on, a toggle adds its page mark to the
  building (`upgrade/hedgefire_weapons_page_<page>`, a copy of the stock marker
  `upgrade/ability_lock_out`: no action, no requirement, no button). Switched off, it removes the mark.
- **Main mode** (no mark): the building's own buttons and the two page buttons.
- **A page** (its mark): its weapons in the order of section 2, in cells 1, 2, 3 and so on (each
  stand-in asks for its cell in `squad_ui_ext.ui_group_position`); and its own button, lit, which
  returns to the main mode. The other page's button and every button of the building's own are
  hidden. Each carries `required_entity_upgrade` with `is_present` false on both marks and reason
  `display`, as Blitzkrieg gates its own squads. Rally point stays.
- **Cells.** The page buttons take 10 and 11 where those are free (the Supply Yard, the Kampfkraft
  Centre and the British trucks). The Logistik Kompanie has an upgrade at 10, so it uses 8 and 11. The
  final cells come from the layout probe (Measured, 1).
- **What hides on a page**: every squad, upgrade and ability with a button that the building offers,
  stock and Hedgefire. That is:
  - Supply Yard: 2 upgrades.
  - Kampfkraft Centre: 20 upgrades.
  - Logistik Kompanie: 3 squads, 2 upgrades and 1 ability.
  - British trucks: 7 squads, the spawning, mobility and Replacement Depot upgrades, and the set-up
    ability.

  The trucks' economy and speed upgrades sit in the unit upgrade panel and stay, unless the probe
  finds them in the command cells.
- **The British trucks** can make units only while set up. Their weapons carry the same requirement as
  their own squads (`commonwealth_building_enable_spawning`). The page buttons always show, so a page
  that is open when the truck packs up can still be closed.

The US Supply Yard, as a sketch:

```text
Main mode                  Anti-tank page              Infantry page
[Res 1][Res 2][     ][   ] [Bazooka][M18][PIAT][Boys]  [BAR ][M1919][.50 ][Bren]
[     ][     ][     ][   ] [       ][   ][    ][    ]  [Thom][M2   ][Sharp][RGr ]
[     ][ AT  ][ Inf ][Ral] [       ][AT*][    ][Ral ]  [    ][     ][Inf* ][Ral ]
```

## 2. Weapons, prices and times

- **Price**: the weapon's stock price per weapon, the package price divided by the weapons it gives,
  rounded to 5. Where two armies sell the weapon, the dearer price applies: a shop gives the weapon to
  any squad, so it must not undercut a stock package.
- **Time**: 10 s plus 1 s per 5 munitions, rounded to 5 s, at most 45 s.
- **No population, no upkeep.** A weapon is sold without the doctrine or research that its stock
  package needs, since the owner asked for all weapons. The building's own rules for making units
  still apply (it must exist, and it must be in supply where its units need supply).

**Allied list** (Supply Yard, British HQ trucks):

| Page | Weapon | Stock source | Price | Time |
| --- | --- | --- | --- | --- |
| anti-tank | M9 bazooka | 2 for 60 MP + 90 MU | 30 MP + 45 MU | 20 s |
| anti-tank | M18 recoilless rifle | Airborne, 2 for 125 MU | 65 MU | 25 s |
| anti-tank | PIAT | 2 for 75 MU | 40 MU | 20 s |
| anti-tank | Boys anti-tank rifle | 1 for 35 MU | 35 MU | 15 s |
| infantry | BAR | 2 for 90 MU | 45 MU | 20 s |
| infantry | M1919 | 1 for 100 MU | 100 MU | 30 s |
| infantry | .50 cal | 1 for 100 MU | 100 MU | 30 s |
| infantry | Bren | 2 for 75 MU | 40 MU | 20 s |
| infantry | Thompson | Rangers, 4 for 100 MU | 25 MU | 15 s |
| infantry | M2 flamethrower | 1 for 50 MU | 50 MU | 20 s |
| infantry | Sharpshooter rifle | 1 for 35 MU | 35 MU | 15 s |
| infantry | Rifle grenade (Lee-Enfield with a launcher) | Tommies, 2 for 75 MU | 40 MU | 20 s |

**Axis list** (Kampfkraft Centre, Logistik Kompanie):

| Page | Weapon | Stock source | Price | Time |
| --- | --- | --- | --- | --- |
| anti-tank | Panzerschreck (the Wehrmacht's in the Kampfkraft Centre, the Panzer Elite's in the Logistik Kompanie) | 1 for 75 MU in both | 75 MU | 25 s |
| infantry | MG42 | 1 for 75 MU | 75 MU | 25 s |
| infantry | MG42 HMG | 1 for 200 MU | 200 MU | 45 s |
| infantry | MP40 | Volksgrenadiers, 5 for 50 MU | 10 MU | 10 s |
| infantry | MP44 | Wehrmacht 2 for 75, Panzer Elite 4 for 75 | 40 MU | 20 s |
| infantry | G43 | 2 for 50 MU | 25 MU | 15 s |
| infantry | FG42 | Fallschirmjäger, 4 for 75 MU | 20 MU | 15 s |
| infantry | Flammenwerfer 42 | 1 for 50 MU | 50 MU | 20 s |

The stock sources are the upgrades in `upgrade/*/items/` (and `allies_50cal_hmg_squad` for the
.50 cal), read 2026-12-02. The prices and times live in `config/weapon-production.json`.

## 3. Making and delivery

- **Stand-ins.** One squad blueprint per weapon and per army that sells it:
  `sbps/races/<army>/hedgefire_weapon_<weapon>`, twelve per Allied army and eight per Axis army. Each
  has one entity, `ebps/races/<army>/hedgefire_weapon_<weapon>`, whose `cost_ext` holds the price and
  the time. The entity is not visible, cannot be selected, has no sight, minimap mark or speech, and
  costs no population. Its AI ratings are zero, so the AI does not make it. The building lists the
  stand-ins in its squad table after its own squads.
- **The rule.** `Data/scar/hedgefire_weapon_production.scar`, imported by the mod's `scarutil.scar`
  beside the existing rules, runs every 0.25 s with its body under `pcall`. For each stand-in squad of
  each player:
  1. It takes the stand-in's position as the spot.
  2. It places the weapon's ground entity there, on the next free slot of a ring: eight slots at 2 m,
     then twelve at 4 m. The offsets are fixed, with no random numbers, so every machine of a LAN game
     places alike. The slot count is kept per building, the nearest shop of the owner.
  3. It removes the stand-in without a death. The SCAR call is chosen by measurement (Measured, 3).
- The ground entity belongs to the world (`Util_CreateEntities(nil, ...)`), so any squad, own, allied
  or enemy, can pick it up, up to its one-weapon-per-man capacity
  ([`squad-weapons.md`](squad-weapons.md)). How long it lies there is the stock game's rule for
  ground weapons; this feature does not change it.
- **In front of the building.** The spot is where the building puts out its units. If the probe finds
  that a building puts its units anywhere but in front, the spot becomes the building's position plus
  its facing times its half depth and 3 m (Measured, 2).

## 4. New ground versions

Two stock ground versions that nothing uses serve as they are or nearly: the MP44
(`axis_mp44_item`, used as it is, for both Axis shops; the same weapon in both armies) and the
Thompson (`allied_m1_thompson_item`, copied with the Thompson's own model, because the stock one is
drawn as a BAR). Every other new one is a copy of a stock ground weapon with its own model, the slot
item it gives when picked up, and its name. The slot items do not change: soldiers who die with these
weapons still drop nothing, as in the stock game.

| Weapon | Gives | Model |
| --- | --- | --- |
| MP44 | `axis_mp44` | the stock `axis_mp44_item`, unchanged (prop `art/models/gameplay/props/axis_mp44`) |
| FG42 | `panzer_elite_falschirmjager_fg42` | stock prop `art/models/gameplay/props/axis_mp44`, as Blitzkrieg did |
| MP40 | `axis_mp40_smg` | stock weapon model `art/models/races/axis/soldiers/weapons/mp40` |
| Thompson | `allies_thompson_smg` | stock weapon model `art/models/races/allies/soldiers/weapons/m1a1_thompson`; if it lies badly, the stock `allied_m1_thompson_item` as it is |
| G43 | `panzer_elite_g43` | stock weapon model `art/models/races/axis/soldiers/weapons/g43 sniper rifle` |
| M2 flamethrower | `allies_m2_flamethrower_item` | stock weapon model `art/models/races/allies/soldiers/weapons/flamethrower` |
| Flammenwerfer 42 | `axis_flammenwerfer_42_item` | stock weapon model `art/models/races/axis/soldiers/weapons/flamethrower` |
| Sharpshooter rifle | `commonwealth_sharpshooter_rifle` | a stock British rifle model, chosen by the build |
| Rifle grenade | `commonwealth_rifle_grenade` | a stock British rifle model, chosen by the build |

A model that lies badly on the ground (upright, floating or sunk) is replaced by the nearest stock
prop: the MP44 prop for sub-machine guns and rifles, the BAR prop for the flamethrowers. Every weapon
the shops sell takes one item slot (the squad weapons rule); the build asserts it.

## 5. Buttons and strings

- **Weapon buttons** use the weapon's stock package icon (for example `upgrades/package_panzerschrek`).
  Four weapons have no fitting one: the M1919, .50 cal and MG42 HMG packages name textures the
  game lacks, and the Boys rifle's package shows the recon icon. Their buttons use the Drop icon
  masters of [`squad-weapons.md`](squad-weapons.md#4-icons-and-strings) without the badge. Name: the
  weapon. Help: "Makes one <weapon>. It is placed on the ground in front of the building, where any
  infantry squad with room can pick it up."
- **Page buttons.** While a page is closed, its button shows the side's stock package icon:
  `icon_package_anti_tank` and `icon_package_anti_infantry` for the Allies, `package_panzerschrek`
  and `package_mp44_smg` for the Axis. The stock game has lit (`_hover`) versions of only 29
  textures, all commands and none of a weapon. So the open page's button shows a lit copy made by
  `scripts/export-weapon-icons.py`, with the gain measured between the stock build-menu buttons and
  their lit versions (red and green x1.2, blue x1.08). As every toggle must
  ([rules](blitzkrieg-architecture.md#rules-for-future-features)), `icon_name` is the lit one and
  `ui_alternate_icon` the plain one. Names: "Anti-tank Weapons" and "Infantry Weapons". Help: "Shows
  the anti-tank (infantry) weapons this building makes. Press again to return."
- Strings go in a new Hedgefire range in `scripts/lib/localization.js`.

## 6. Files

- `config/weapon-production.json`: the shops, page cells, the two lists, prices, times, icons, models
  and the ring.
- `scripts/lib/weapon-production.js`: the layer that adds the page toggles to a shop building and the
  page gates to its own squads, upgrades and abilities. Every build that writes one of those files
  applies it:
  - `build-veterancy.js`: the Kampfkraft Centre and its upgrades.
  - `build-base-reinforcement.js`: the British trucks and Replacement Depot.
  - The builds that write the British trucks' and the Logistik Kompanie's squads (the veterancy and
    squad weapons layers).
  - The feature's own build, for the rest.
- `scripts/build-weapon-production.js`: the stand-ins, the new ground versions, the toggles and marks,
  the Supply Yard and the Logistik Kompanie, the strings and the SCAR module (template
  `scripts/templates/weapon-production.scar`).
- `scripts/export-weapon-icons.py`: the four lit page buttons and the four weapon icons from the
  Drop masters.
- The stand-ins stay out of the other squad layers. The veterancy scope leaves out their
  `hedgefire_weapons` folder, and they pick nothing up, so the squad weapons layer skips them.

## Measured before the build relies on it

The feature's first cases of the [runtime harness](runtime-testing.md) measure these:

1. **Layout.** For each shop building: the free cells of its main mode; that a hidden button leaves
   its cell to a weapon that asks for it; that every weapon shows in its own cell.
2. **Making.** For each shop building, including the two that have never made units: that it makes a
   stand-in; where the stand-in appears; that it is unseen and silent and costs no population; that a
   queue of five works.
3. **The rule.** Which SCAR call removes a squad without a death; that a queue of five puts five
   separate weapons on the ground.
4. **New ground versions.** How each lies on the ground (screenshot), and that a squad that picks it
   up holds the weapon's slot item (the slot items are stock and unchanged).
5. **British trucks.** That weapons can be made only while the truck is set up, and that a page can be
   closed while it is packed.

## Verification

- `weapon_production_pages`, all four armies: the page buttons; each page shows its weapons and hides
  the building's own buttons; returning restores them. Screenshots of every page are read.
- `weapon_production_make`, all four armies, every weapon: the price is taken; the weapon is on the
  ground in front of the building within its time plus a second, as its ground entity; five queued
  weapons of one kind are five separate weapons; a cancelled weapon is refunded; a squad picks weapons
  up to its capacity; an enemy squad picks one up.
- One AI-against-AI skirmish: no AI makes a stand-in.
- The start-up check (`--boots 20`, since building files change). The regression cases of veterancy,
  base reinforcement and squad weapons.
- A manual scene for the owner, `tests/runtime/play/weapon_production.scar`.
- Campaign and LAN: by hand.

## Non-goals

- The AI does not use the shops.
- No Drop button and no drop on death for the weapons that get a new ground version.
- The stock weapon packages do not change.

## Calls made here (the owner may change them)

1. **Two pages by role** instead of one submenu, because twelve weapons do not fit one page. If
   wrong: a third level ("Weapons", then the page).
2. **Prices** are the stock per-weapon prices, and times follow the price (section 2). If wrong: the
   table in the configuration.
3. **No doctrine or research** is needed for any weapon. If wrong: requirements per weapon.
4. **The British shop is open from the start**, because the HQ truck is the British first building.
   If wrong: a requirement, for example the Field Support Truck.
5. **One Panzerschreck per Axis shop**, each army's own version.
6. **One MP44** for both Axis shops, at the dearer stock price of 40.
7. **The ring.** Weapons lie on a ring at the building's exit: 2 m, then 4 m.
8. **The Tommies' rifle grenade is in the Allied list.** It is a hand-held weapon that a squad buys,
   and the owner asked for all of them. It was missing from the first draft; the builder check found
   it.
