# Blitzkrieg weapons

Blitzkrieg's infantry and crew-served weapons join Hedgefire's weapon shops: its hand-held weapons on
the shops' pages beside the stock ones, and its team weapons on a page of their own, heavy weapons,
which makes the crewed team. Every shop then has four pages by kind. Request 3 of the owner's batch of 2026-12-05
([roadmap](roadmap.md#batch-of-2026-12-05)). The shops and their pages:
[weapon-production.md](weapon-production.md).

Status: **designed and approved by the owner on 2026-12-05** (after the agent's review and the owner's). The inventory is final (2026-12-06, below), and the shops' four pages are built and verified (2026-12-06, [weapon-production.md](weapon-production.md#1-pages)); the copies are being built. The plan: [plans/2026-12-05-request-batch.md](plans/2026-12-05-request-batch.md).

## Decisions (owner, 2026-12-05)

- Every distinct Blitzkrieg hand-held and team weapon, each for the army that has it in Blitzkrieg;
  variants of one weapon count once; not the guns of Blitzkrieg's own vehicles.
- Hand-held weapons join the infantry and anti-tank pages of the weapon shops, with the same unlock
  steps; squads pick them up and drop them as today; the AI buys them.
- Team weapons get a page of their own, heavy weapons, in each army's shop, which makes the crewed
  team; it opens with the second unlock step; the AI builds them.
- The agent's call: grenades, rifle grenades, mines, barrages and other thrown or fired abilities are
  abilities, not weapons, and stay out.

Answers to the design review (owner, 2026-12-05):

- A page holds at most ten weapons (the British HQ truck nine), and the allied infantry page alone
  would reach about fifteen, so every shop gets **four pages by kind**: anti-tank, rifles and
  submachine guns, machine guns, and heavy weapons. The rifles and machine gun pages open with the
  first unlock step, the anti-tank and heavy weapons pages with the second. The stock infantry page
  is split into the rifles and machine gun pages.
- Hand-held weapons stay **shared** between the two armies of a side, as today (the US shop also
  sells British weapons); **heavy weapons** are sold only by the shop of the army that has them in
  Blitzkrieg.
- **Statistics on the stock scale:** each weapon takes the range of the stock weapon of its class
  (a Blitzkrieg MG34 the MG42's 40 m, not 60 m), and keeps Blitzkrieg's differences in damage and
  accuracy relative to that weapon. The owner withdrew Hedgefire's own range increases on 2026-11-26
  ([changes.md](changes.md)).

## What Blitzkrieg has

Read in `reference/blitzkrieg` (5.3.6, base and patch layers) against the stock data: 464 weapon
files, 210 slot items and 69 team weapon entities that the stock game lacks.
`scripts/inventory-blitzkrieg-weapons.js` narrows them to the list below and writes it, with every
item's weapon, squads, makers, folded variants and the reasons each other file stays out, to
[`config/blitzkrieg-weapons.json`](../config/blitzkrieg-weapons.json) (`--check` verifies it against
the reference data). Final on 2026-12-06: 11 hand-held and 24 team weapons.

**What counts** (the script's rules):

- A **hand-held** weapon is a Blitzkrieg-only slot item a squad holds as its own weapon (owner
  squad, weapon type squad, hardpoint 1, not a vehicle's or a position's mount) that a Blitzkrieg
  upgrade or squad gives; its army is that upgrade's or squad's folder. Out: abilities (accessory
  and player items: grenades, mines, barrages, the scoped Kar98 the Grenadiers fire by ability, the
  Panzerfaust 100), markers, items on a weapon a stock item already carries (the Fallschirmjäger
  Panzerschreck, the Gebirgsjäger G43, the Brandtrupp flamethrower), the line infantry's own rifles
  (the Rangers' Garand, the SAS Lee-Enfield), items no upgrade or squad gives (the commandos' Boys and
  Lee-Enfield sniper rifle, the M1903 HEAT launcher), and the stormtroopers' carried 50 mm mortar,
  which is the Granatwerfer 36 team's weapon.
- A **team** weapon is a Blitzkrieg-only entity with `team_weapon_ext` whose squad an army's
  building, gun position or call-in makes; Blitzkrieg makes several from positions an engineer
  builds (the .50 cal, the 107 mm mortar, the Maxson, the Flak 38 and 43), and a position's gun folds
  into the mobile version of its weapon. Out: entities whose main weapon a stock team fires (the
  commandos' 3-inch mortar, the Fallschirmjäger mortar, the single 25-pounder, 88, Bofors and
  howitzer), positions without a mobile version, and weapons no army makes in play (the MG34 team
  and the 1897 howitzer, which only their own files name).
- **Variants count once:** the suffixes `_single`, `_starting`, `_stellung`, `_fhq`, `_nest`,
  `_gunnest`, `_bunker`, `_emplacement`, `_mobile`, `_securement`, `_folded`, `_dummy`, unit names
  (`_commandos`, `_fsj`, `_82nd`, `_gebirgs`), `copy of`, one weapon file, or equal statistics.

| Army | Hand-held | Team (the heavy weapons page) |
| --- | --- | --- |
| US | M1919A6 and M1941 Johnson light machine guns, M3 grease gun, M12 shotgun, M9 bazooka with M6A3C rockets (also British) | M1919A4 and M2HB machine guns, M55 Maxson, M1 81 mm and M2 107 mm mortars, M3 37 mm and M5 76 mm anti-tank guns, M1A1 75 mm pack howitzer |
| British | Sten | 2-inch and 4.2-inch mortars, 75 mm Mle 1897 gun, M1A1 75 mm pack howitzer |
| Wehrmacht | MG34 (also Panzer Elite), StG44 with ZF4 scope, Panzerbüchse 39, Granatbüchse 39 | Pak 36, Pak 40, Pak 43, LeIG 18, Flak 38 |
| Panzer Elite | G43 with scope | Granatwerfer 36 (50 mm) and 42 (120 mm), Pak 36, Pak 40, Flak 38, Flak 43 (37 mm), 300 mm Nebelwerfer |

The hand-held weapons are shared by the two armies of a side, as today; each team belongs to the
army that makes it in Blitzkrieg, so a weapon both armies make (the Pak 36 and 40, the Flak 38) is on
both shops' heavy pages.

**Pages** (weapons, stock + Blitzkrieg, against the cells): the allied anti-tank page 4 + 1 of 9,
machine guns 4 + 2 of 9, rifles 4 + 3 of 9 (the flamethrower and the rifle grenade with the rifles);
the axis anti-tank page 2 + 2 of 10, machine guns 2 + 1, rifles 5 + 2; the heavy pages US 8 of 10,
British 4 of 9, Wehrmacht 5 of 10, Panzer Elite 7 of 10. The script fails if a page overflows.

**Scale.** Each weapon takes the ranges of the stock weapon of its class, by army or side, and keeps
Blitzkrieg's damage, accuracy and rate of fire relative to Blitzkrieg's own version of that stock
weapon (each entry's `reference`; Blitzkrieg overrides all but the Wehrmacht howitzer's, which it
inherits):

| Class | Allied reference | Axis reference |
| --- | --- | --- |
| Light machine gun | BAR | MG42 |
| Submachine gun, shotgun | Thompson | MP40 |
| Assault rifle | | MP44 |
| Scoped rifle | sharpshooter rifle | sharpshooter rifle |
| Anti-tank launcher | bazooka | Panzerschreck |
| Anti-tank rifle | Boys rifle | Boys rifle |
| Grenade launcher | rifle grenade | rifle grenade |
| Heavy machine gun (the Maxson too) | .30 cal M1917 | MG42 |
| Mortar | US 60 mm; British 3-inch | GrW 34 81 mm |
| Anti-tank gun | 57 mm (the 6-pounder's) | Pak 38 |
| Howitzer, infantry gun | US 105 mm; British 25-pounder | the Wehrmacht 105 mm |
| Anti-aircraft gun | Bofors | Flakvierling |
| Rocket launcher | | 150 mm Nebelwerfer |

## Design

### Copies

Every weapon is copied by `scripts/build-blitzkrieg-weapons.js` from `reference/blitzkrieg` (patch
layer first) following the checklist in
[blitzkrieg-architecture.md](blitzkrieg-architecture.md#copying-from-blitzkrieg): its slot item,
weapon, upgrade or squad and entity blueprints, criticals, models, animations, textures, icons, sounds
and strings, recursively, under `hedgefire_bk_` names where a stock file of the same path exists,
with every reference moved to the copies and every gate on Blitzkrieg-only state removed. Art comes
from Blitzkrieg's archives at build time (`BKArt.sga`, `BKSound.sga`), never at run time; a headless
check fails the build if any reference resolves only to Blitzkrieg.

**Scaling.** For every copied weapon the build names the stock weapon of its class (a light machine
gun the MG42 or the BAR, a submachine gun the MP40 or the Thompson, a scoped rifle the sharpshooter
rifle, an anti-tank gun the Pak 38 or the 57 mm, and so on; the table is recorded here with the
inventory), sets the copy's ranges to that weapon's, and scales its damage, accuracy and rate of fire
by Blitzkrieg's ratio to Blitzkrieg's own version of that stock weapon, so a weapon that is stronger
in Blitzkrieg stays stronger by the same proportion.

### Hand-held weapons

Each joins `config/weapon-production.json` like the stock weapons: its side's list, page (anti-tank
for rockets and anti-tank rifles, machine guns, or rifles and submachine guns), price and time
(Blitzkrieg's upgrade cost
where it sells the weapon, else the stock weapon of its class), a ground version, a held model for
every soldier who can hold it ([held-weapon-models.md](held-weapon-models.md)), its icon, and an AI
preference. Squads hold it within their item slots
([squad-weapons.md](squad-weapons.md)), and its Drop button joins the others.

### Team weapons

Each shop's two page toggles become four (anti-tank, rifles and submachine guns, machine guns, heavy
weapons), with the same submenu pattern and icons in the same family. The four fit the main view's
free cells of every shop (stock cells read in the data): the US Supply Yard uses 1 and 2, so 8 to 11
are free; the Kampfkraft Centre uses 1 to 4; the Logistik Kompanie uses 1 to 3, 6, 9 and 10, so 5, 7,
8 and 11; the British HQ truck uses 1 to 4, 6 and 9 and shows its build menu at 5, so 7, 8, 10 and 11.
The layout probe confirmed the cells (built 2026-12-06; the Logistik's first choice, 4, has no
ability button: [weapon-production.md](weapon-production.md#1-pages)). On a page, the truck has nine
cells for weapons; the build fails if any page holds more weapons than its shop's cells. The heavy weapons page
lists the army's Blitzkrieg team weapons; each makes the crewed team at the building's spawner with
the price, time and population of its Blitzkrieg squad; the page needs the second unlock step.

The stock infantry page's weapons move to the rifles and machine gun pages, so the weapon production
cases (`weapon_production_ui`, `weapon_production_locks`, `weapon_production_delivery`, the AI cases)
and the manual scene follow the four pages; the AI module chooses its page as before, anti-tank
while the enemy has vehicles, and otherwise a rifle or a machine gun by its preference list. Each team follows crew flight
([crew-flight.md](crew-flight.md)) when its weapon needs two men. The AI module that buys weapons
([weapon-production.md](weapon-production.md#8-the-ai)) gains a heavy weapons budget: one team at a
time, preferring anti-tank guns while the enemy has vehicles.

### Size and credit

The art adds to the release; its size is measured and reported with the build. The release notes and
the README name the Blitzkrieg Mod team as the source of the copied weapons, as they are of the held
machine guns' models.

## Approaches considered

| Approach | Verdict |
| --- | --- |
| Hand-held weapons in the shops' pages, team weapons on a third page (chosen) | Uses the shops, unlocks, pick-up and AI that exist |
| As Blitzkrieg: squad upgrades on its squads | Most of those squads do not exist in Hedgefire |
| Team weapons from each army's support building | Spreads the new weapons over buildings the shops already gather |

## Verification

- Data: the inventory script's list (recorded here); every copy self-contained (headless check);
  every build's `--check`; `verify-toolchain.js`; the start-up check (`--boots 20`) after the copies.
- `blitzkrieg_weapons` (new case, each army, in batches): every hand-held weapon is bought on its page
  (posted clicks), lies at the shop, is picked up, shows in the soldier's hands (screenshots), fires
  and deals damage; every team weapon is made on the heavy page, sets up, fires, and its last man
  flees. The page stays locked without its step. The art log names no missing model, texture or
  animation.
- AI: the opponent buys hand-held weapons and builds a heavy weapon in a twenty-minute game.
- By hand: the manual scene `blitzkrieg_weapons`.
