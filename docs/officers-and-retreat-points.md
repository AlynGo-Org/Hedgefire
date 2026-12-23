# Officers, retreat points and forward headquarters

Group 4 of [what Blitzkrieg has and Hedgefire does not](blitzkrieg-remaining.md#4-officers-and-retreat-points), with the forward Airborne HQ and the HQ
glider that groups 3 and 5 left for it, designed together with [smart retreat](smart-retreat.md).

Status: **proposed on 2026-12-23, approved by the owner on 2026-12-24** with all three recommendations below. Nothing of it is built yet.

## What Blitzkrieg has

Read from `reference/blitzkrieg` on 2026-12-23 (the patch layer first).

### Officers

One of each at a time.

| Army | Squad | Made in, after | Price (manpower, fuel) | In Hedgefire today |
| --- | --- | --- | --- | --- |
| US | Ranger Captain with two Rangers | Barracks, after the Weapons Support Center; a forward HQ of the Infantry Company | 250, 0 | nothing (the Airborne Company's HQ squad came with its tree) |
| British | Lieutenant with two guards | HQ truck | 150, 15 | the stock Lieutenant alone (250, 15), up to three |
| British | Captain | Field Support Truck | 200, 20 | the stock Captain (300, 35) |
| Wehrmacht | Officer | Quarters: Defensive and Blitzkrieg Doctrines | 260, 0 | the stock Officer (260, 0) in the Sturm Armory |
| Wehrmacht | Officer with two guards | Quarters: Terror Doctrine, in his place | 260, 0 | nothing |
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
