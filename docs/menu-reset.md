# Menu reset

A building left with a submenu or a weapon page open shows its main page the next time it is selected. Asked for
by the owner on 2026-12-07 for the weapon shops and again on 2026-12-16 ("when I had chosen a submenu in the Supply
Yard, deselected the building and selected it again, I expect to see the root menu, not the submenu I had chosen;
the other teams probably have this problem too").

Status: **built and verified in game on 2026-12-16**, all four armies ([Verification](#verification)).

## What it covers

Every building with a page of its own, in every army:

| Army | Weapon pages ([weapon-production.md](weapon-production.md#1-pages)) | Blitzkrieg's vehicle submenu ([blitzkrieg-vehicles.md](blitzkrieg-vehicles.md)) |
| --- | --- | --- |
| US | Supply Yard | Motor Pool, Tank Depot; a converted house (its second page of guns and jeeps) |
| British | HQ truck | HQ truck, Field Support truck, Armoured Command truck |
| Wehrmacht | Kampfkraft Centre | Krieg Barracks, Sturm Armory; a converted house |
| Panzer Elite | Logistik Kompanie | Logistik Kompanie, Panzer Artillerie Kommand, Panzerjäger Kommand; a converted house |

Not squads with a submenu of their own (two of Blitzkrieg's, called in by abilities). What the pages queued goes on
being made: only the page closes.

## Why it needed the engine

An open page is an upgrade mark on the building: game state, the same on every machine of a network game. The
selection is not: only its player's machine knows it. A script that read the selection and took the mark away would
do so on one machine and break the game for all, which is why the request of 2026-12-07 was first answered with "the
game cannot". What does carry one player's act to every machine is a player's command, which is what a click on the
Back button sends; and no stock script function sends one: `Command_EntityAbility` runs its command at once, on
this machine only.

So Hedgefire's engine module has a new function, `Hedgefire_PressAbility(entity, ability, flag)`
(`scripts/templates/press-ability.asm`), that does what the command panel's click does (0x101A45F0): the same
command, the same custom data, handed to the interface's own command sender, whose object the module notes when the
interface makes it (0x101AAC7E). `flag` is false, as for a click. A script may call it for the local player alone.

## The rule

`Data/scar/hedgefire_menu_reset.scar` (template `scripts/templates/menu-reset.scar`, settings
`config/menu-reset.json`, built by `scripts/build-menu-reset.js` after the builds that write the buildings): for
the local player's buildings that carry a page, once a building is no longer selected and a page is open on it, the
button that closes the page is pressed: Back for the weapon pages, the submenu's own toggle for the vehicles.

- Asked every simulation step (0.125 s), so that a quick deselect and reselect is seen. In a network game the
  command takes as long as a click: a player who selects the building again within that moment sees the page close
  in front of them.
- A page whose button was pressed just before the building was left opens after it was left; it is closed for up
  to 5 s after.
- After a press the next one on the same building waits 2 s: the vehicles' button is a toggle, which a second press
  would open again while the first is on its way.
- An error stops this rule only. With an engine module without the function the rule does not start, and says so
  in the SCAR log.

## Verification

- `menu_reset` (`tests/runtime/cases/menu_reset.scar`), each menu of the buildings it places: the page stays open
  while its building is selected, is closed after it is left, shows the main page at the next selection (captured),
  a building left on its main page stays on it, and a page opened and left at once ends closed. Before: US, 7 of 13
  checks failed (`20261216T115543Z`). After: US 13 (`20261216T115842Z`), British 19 (`20261216T121012Z`), Wehrmacht
  13 (`20261216T120255Z`), Panzer Elite 13 (`20261216T120513Z`), no failure; the captures show the main page. (The
  British run `20261216T120042Z` failed by the case's own fault: `Misc_SelectSquad` adds to a selection, so the
  truck had never been left.)
- `tests/scripts/test_build_engine_dll.py`: the function is registered, builds the click's command and sends it through
  the sender's slot; `node scripts/build-menu-reset.js --check`.

- Between two copies of the game (2026-12-27, `run-runtime-test.py --lan plain --options`, `20261226T230507Z`): each person opens a page of his
  weapon shop by a click. The one who leaves his sees it closed, on both machines, and the other's stays open until he leaves it; the first
  person selecting and leaving the other's shop closes nothing. No sync error.
- The recording of that match played back (`20261226T231323Z`): the pages open and close as they did, also when the viewer selects and leaves a shop
  whose page is open. A playback has a local player too, the one who recorded, so the rule presses there as well; the game takes no order
  from a viewer: pressed twice within four seconds, the page stayed open until its owner left it in the recording (`20261226T233954Z`).
