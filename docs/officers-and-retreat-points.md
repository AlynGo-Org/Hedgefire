# Officers, retreat points and forward headquarters

Group 4 of [what Blitzkrieg has and Hedgefire does not](blitzkrieg-remaining.md#4-officers-and-retreat-points), with the forward Airborne HQ and the HQ
glider that groups 3 and 5 left for it, designed together with [smart retreat](smart-retreat.md).

Status: **proposed on 2026-12-23, approved by the owner on 2026-12-24** with all three recommendations below, and **[built](#as-built-2026-12-24) the same day**
([plan and runs](plans/2026-12-24-officers-and-forward-hqs.md)).

## What Blitzkrieg has

Read from `reference/blitzkrieg` on 2026-12-23 (the patch layer first).

### Officers

One of each at a time.

| Army | Squad | Made in, after | Price (manpower, fuel) | In Hedgefire today |
| --- | --- | --- | --- | --- |
| US | Ranger Captain with two Rangers | Barracks, after the Weapons Support Center; a forward HQ of the Infantry Company | 250, 0 | nothing (the Airborne Company's HQ squad came with its tree) |
| British | Lieutenant with two guards | HQ truck | 150, 15 | the stock Lieutenant alone (250, 15), up to three |
| British | Captain | Field Support Truck | 200, 20 | the stock Captain (300, 35) |
| Wehrmacht | Officer | Quarters, after the Krieg Barracks: Defensive and Blitzkrieg Doctrines | 260, 0 | the stock Officer (260, 0) in the Sturm Armory |
| Wehrmacht | Officer with two guards | Quarters, after the Krieg Barracks: Terror Doctrine, in his place | 260, 0 | nothing |
| Panzer Elite | Hauptsturmführer with two Stormtroopers | Kampfgruppe Kompanie, after the Logistik Kompanie's upgrade | 400, 0 | nothing (the Luftwaffe's command squad came with its tree) |

What they do, beside Hold Position, Sprint, binoculars and following a squad at a distance:

- **Strengthen the player's infantry within 40 m.** At once: accuracy +12.5 %, sight +25 %, suppression taken halved (US) or 15 % less (German). With the
  second rank: damage taken 15 % less, reload and cooldown 10 % faster, a quarter more experience. With the fourth: damage +15 %, and four more population for
  the player. The Defensive Doctrine's Officer strengthens the infantry and structures of the sector he stands in instead (health +25 %, healing).
  The British officers keep the stock game's own auras, stronger with rank.
- **Call men:** the Ranger Captain a squad of seven Riflemen with a BAR (300 manpower, every 2 minutes), the Hauptsturmführer seven Brandenburgers (450, every 3), the
  Captain a Vickers squad of seven (475, every 2).
- **Direct fire:** every mortar emplacement (US, British; 50 and 0 munitions) or every gun of the player (German; 75) at one place, whatever its range, every 4
  to 4.5 minutes; the Wehrmacht's an observed mortar strike (100). The Captain of the Rangers has smoke dropped (30).
- **Set a retreat point:** 50 munitions, one at a time, 200 health, which the enemy can destroy.

### The retreat to an officer

The Retreat button leads to the headquarters, as in the stock game. Beside it Blitzkrieg gives every infantry squad an order of its own (cell 12, for most on the second page):
**to the officer**, wherever he stands, or, while the player has a retreat point, **to that point** instead. The Airborne squads go to their captain or the forward
Airborne HQ, the Commandos to their glider, the Stormtroopers to their half-track, the paratroopers of the Panzer Elite to their command squad or its point.
The stock game has one such order already, the British squads' "Withdraw to Captain's Position".

**Neither an officer nor a retreat point reinforces** (none has a reinforce radius): a squad gathers there, out of the fire, and goes on.

### Forward headquarters

- **A converted house** (260 manpower) makes more than the stock one. US: Riflemen, engineers of all three kinds, both mortars, the machine gun, the 57 mm,
  the 76 mm and the pack howitzer, Rangers, two jeeps and the Ranger Captain with the Infantry Company; faster with that company's first node. Wehrmacht: Stormtroopers, Volkssturm, the
  Pak 40 and the le.IG 18 more. Panzer Elite: Assault Grenadiers, Tank Busters, Assault Pioneers, Luftwaffe pioneers, the MG42 and both anti-tank guns, by doctrine.
  Stock: engineers, Riflemen, machine gun, mortar and 57 mm; Pioneers to the Knight's Cross Holders and the Pak 38; Panzer Grenadiers alone.
- **The forward Airborne HQ**, a building of the 82nd (150 manpower, 15 fuel, one): reinforces within 20 m, makes the 57 mm, the 76 mm and the armoured jeep, and calls the 101st's
  engineers, sniper and medics, smoke and air reconnaissance.
- **The HQ glider**, which the Lieutenant or the Captain calls (250 manpower): reinforces, and makes Sappers, Infantry Sections, Vickers, the 2-inch mortar, the 6- and the 17-pounder.

## What it meets in Hedgefire

- **Smart retreat** sends a squad to the nearest place that **reinforces** it, its own or a teammate's (owner, 2026-12-05). Officers and retreat points reinforce nobody, so
  a retreat that led there on its own would leave the squad short of men. The two forward headquarters do reinforce: they join the list by themselves, for
  `scripts/build-smart-retreat.js` takes every building with a reinforce radius.
- **Two retreat points are in the mod already and lead nowhere:** the Command Stormtroopers' and the Lehr command squad's order to set one came with their trees; the
  squads' orders to go there wait for this group.
- **Stock officers exist** for the Wehrmacht and the British, with prices, health and orders the owner keeps (group 2's rule: Blitzkrieg's orders go onto the stock unit, its own numbers stay).

## Proposal

1. **The Retreat button does not change:** the nearest place that reinforces, with the engine's choice from the first moment.
2. **Going to the officer or the point is an order of its own,** as in Blitzkrieg, on the squad's second page. It takes the same way as the British one: the engine's
   retreat action with a target of its own, which smart retreat's choice never sees. It shows only while there is an officer or a point.
3. **New officers:** the Ranger Captain, the Terror Doctrine's Officer and the Hauptsturmführer, copied with what they call, on the stock scale, in the building Blitzkrieg
   makes them in, or another where it is full.
4. **The stock Officer, Lieutenant and Captain** keep their price, health and orders and gain Blitzkrieg's: the retreat point, the fire direction, the calls, following, and for the
   Officer the auras, which the stock one lacks.
5. **Forward headquarters:** the converted houses make Blitzkrieg's list, with the squads Hedgefire's buildings make (Blitzkrieg's own copies for them differ only in the panel); the forward Airborne HQ and the
   HQ glider come as they are.
6. **The AI** makes one officer, keeps him behind its infantry, sets a point where its fighting is, and sends squads there that are hurt but not short of men.

Cases before anything is reported: each officer's aura read on a squad inside and outside 40 m; each order; a squad's retreat to the officer, to the point once one stands, and by the Retreat button to the
nearest reinforcing place all the same; the forward headquarters as smart retreat's target.

## Decided (owner, 2026-12-24)

The recommended answer to each question.

| Question | Options | Decided |
| --- | --- | --- |
| What the Retreat button does when an officer or a retreat point is nearer than a place that reinforces | unchanged; or the retreat point too counts as a target | unchanged: a squad that retreats wants men, and the order beside it is for gathering |
| The stock officers | gain Blitzkrieg's orders and auras, own numbers stay; or stay stock | gain them, as the stock tanks and infantry did |
| Converted houses | Blitzkrieg's longer lists; or the stock ones | Blitzkrieg's |

## As built (2026-12-24)

Settings: [config/officers.json](../config/officers.json), joined to the commander trees' as the last groups' are (`scripts/lib/company-commanders.js`), for the officers,
their orders, the points and the squads' orders to gather; [config/forward-hqs.json](../config/forward-hqs.json) with `scripts/lib/forward-hqs.js` for the houses, the Airborne
HQ and the glider; the cells in [config/command-cards.json](../config/command-cards.json). Only what differs from Blitzkrieg's description above is told here.

### Officers

| Army | Officer | Men | Manpower, seconds | Made in | Waits for |
| --- | --- | --- | --- | --- | --- |
| US | Ranger Captain | 3 | 250, 19 | Barracks (7); a converted house of the Infantry Company | the Weapons Support Center; one |
| Wehrmacht | Officer of the Terror Doctrine | 3 | 260, 25 | Quarters (9), in the stock Officer's place, whose button hides with that doctrine | the Krieg Barracks; one |
| Panzer Elite | Hauptsturmführer | 3 | 400, 38 | Kampfgruppe Kompanie, second page (3) | the Logistik Kompanie's upgrade; one |

- **Numbers.** Prices are Blitzkrieg's, times on the stock scale (the stock Officer's over Blitzkrieg's); an officer has the stock Officer's 140 hit points, his guards those of their kind.
- **The stock Officer** gains the auras (the Defensive Doctrine's for his sector), Hold Position, Sprint, following and a retreat point, with a second page for what his first has no
  room for. The orders the Terror tree gave him on 2026-12-17 (binoculars, "Get up and fight", more experience) went to the man they belong to. The stock **Captain** and
  **Lieutenant** gain the HQ glider, the Captain his Heavy Weapon Squad and a retreat point too.
- **Ranks.** The new officers earn theirs by fighting; the stock Officer's come with the Kampfkraft Centre's purchases, as every Wehrmacht squad's.
- **Called squads** pay and count as the stock ones: the Captain's seven Riflemen are stock Riflemen (45 manpower a man, where the stock file of Blitzkrieg's name asks 1), the
  seven Brandenburgers have 95 hit points, the Heavy Weapon Squad its Vickers.

### Gathering

- **One cell for all of a squad's orders to gather**, for only one shows: the point's while a point stands, else the officer's (glider's, half-track's) while he does. Blitzkrieg greys what
  has no target; here it hides. Cell 12: on the second page where the squad has one, else on its only page. Where 12 of the second page is taken: 6 there, over the build menu the first
  page has. The Drop buttons of some sixty squads went to other cells for it; the builders with a full card (US and Combat Engineers, Luftwaffe and Assault Pioneers) have both in one cell, where the
  order to gather shows once the squad holds nothing it could drop.
- **On the way** the squad runs in the retreat state, out of Hold Position too, and stops 2 to 16 m from its officer (measured); the Retreat button beside it leads to the nearest place that reinforces, as before.
- **The British "Withdraw to Captain's Position"** stays the stock order (60 seconds' recharge), hides while a point stands and ends Hold Position.
- **Left out:** Blitzkrieg's `retreat` item and `suppression_break_ability_retreat`, which do what the stock retreat does.

### Forward headquarters

- **A converted house** has two pages, turned by the button at cell 8 (it closes when the house is left: [menu-reset.md](menu-reset.md)). It makes, in this order, what the player's company allows:

| Army | First page | Second page |
| --- | --- | --- |
| US | Engineers, Riflemen, machine gun, both mortars | Rangers, Combat and Repair Engineers, 57 mm, 76 mm, pack howitzer, .50 cal jeep, Ranger Captain |
| Wehrmacht | Pioneers, Volksgrenadiers, Grenadiers, Knight's Cross Holders, MG42 | mortar, Stormtroopers, Volkssturm, Pak 38, Pak 40, le.IG 18 |
| Panzer Elite | Panzer Grenadiers, both Tank Busters, MG42, Assault Pioneers | Luftwaffe pioneers, Pak 40, Pak 38 |

  At most five stand on the first page (cells 1, 2, 3, 4, 6) and six on the second (7 too), for a squad inside a house shows its own orders there, its page button and grenades in cells 9 to 11 and Unload in 5; garrison repair's
  button stands in 7 of the first page alone. `scripts/check-building-panels.js` counts them for every company.

  The Panzer Elite convert a house to it beside their own medical house, whose button moved to cell 2; a house has one conversion. With the Infantry Company's first node it produces half as fast again.
- **The Airborne Company** converts a house to a headquarters of its own too (400 manpower, 45 s) and builds the **forward Airborne HQ** (the 82nd: 160 manpower, 15 fuel, one). Both make the 57 mm, the 76 mm and the armoured
  jeep and carry the same orders: engineers, a sniper and medics by parachute (cells 9 to 11), inspiration (6), a strafing run (7, garrison repair's while engineers who can repair are inside a house), smoke (8). With a squad inside
  whose own orders have the same cells (its page button, its grenades), the house's are the ones that show and are pressed, for every kind of US squad; the squad's stay on its own panel, a click on its badge away.
- **The HQ glider** is called by the Lieutenant or the Captain (250 manpower, every 75 s) onto the player's own or neutral ground, and makes Sappers, Infantry Sections, the 2-inch mortar, the 6- and the 17-pounder and the walking
  Vickers. It reinforces, and draws a retreat, only while it stands on its player's ground.

### Mended with it

- **Guns were missing from the converted houses** since 2026-12-09 (the US 57 mm, the Wehrmacht's mortar and Pak 38; [measured](blitzkrieg-architecture.md#measured-in-game)).
- **A copied squad's other men were not on the stock scale**, only the first kind: prices and health of five squads changed ([group 3](blitzkrieg-remaining.md#as-built-2026-12-23)).
- **The P-47s' armour-piercing research** (US Supply Yard, 100 munitions, Airborne Company) and the strafing run it opens were forgotten in group 6.
- **Buttons under others**, found by a new check of every building's panel (`scripts/check-building-panels.js`): the Panzer Elite HQ's butterfly bombs hid the Panther Battlegroup (now cell 6), the 234/4 and the 253
  observation half-track shared a cell of the Logistik Kompanie (the 253 now 9 of the second page). For the Captain the Barracks' Repair Engineers went from 7 to 6.
- **The thrown mine** showed to nobody: a slit trench gave its men the item it asks for only within 1 m of the trench's middle, in Blitzkrieg too. It comes with being inside now, in the British trench as well.
- **Blitzkrieg's own errors:** its Airborne house left a mark on every squad that passed within 40 m, which hid the squad's grenades for as long as the house stood; the Luftwaffe command squad could set
  one retreat point after another, for its order asked about the other company's; a retreat point was called Exit Point and told of tank traps (the British one of radio detectors), its button told the player to throw a grenade, the Heavy Weapon Squad's counted Waffen-SS Stormtroopers, and the
  Airborne HQ's strafing run was called Air Recon.
- **Squads of one or two men stopped half way** on a retreat to a reinforcement point, at a gap in a fence, since 2026-12-11: found here by a hurt Panzer Elite squad 27 m from its house
  ([smart-retreat.md](smart-retreat.md#verification)).

### The AI

One officer at a time, once there is infantry to lead, who follows a fighting squad; he sets a point behind a fight, 60 m or more from the base, while none stands; a squad that is shot at, hurt and has every man goes there, or to him
([ai-usage.md](ai-usage.md)). The calls and the fire directions come by the engine's own tactics (the calls since these name the classes Blitzkrieg left out). The HQ glider comes by the rule, one at a time, beside an officer who stands on his player's ground 60 m or more from the base,
while the player has more than 500 manpower. The Airborne HQ stands in the list of what the AI builds, and its orders are given by rule. Houses the stock AI converts by itself.

### Cases

`officers` (each army: auras, learning, calls, orders, gathering, points), `forward_hqs` (`--part panel`: every button of every place pressed; `--part convert`: the houses' own buttons; `--part call`: the glider by its button and two clicks, for
no script's order to a squad carries a direction; `--part serves`: reinforcement, retreat, the Airborne orders),
`trench_mine`, `ai_officer_calls` (each army's officers call their squads, the British the glider, one at a time), `ai_orders --part officers`, `ai_defences --part 3` (US), `infantry_squads --part officers`, `probe_shared_cell`.
