# Stonewall Implementation Plan

> **For agentic workers:** run every task to the end in one go with `running-a-plan`; the Execution protocol
> below is the complete list of stops.

**Goal:** Stonewall under Hedgefire, on five maps, with merged armies, about sixty units a side, composed waves,
lobby settings, an AI teammate, and the owner's and agent's ideas.

**Architecture:** Maps in Hedgefire's own data; one data-driven SCAR mode; a build that writes the
headquarters, the squads, the unlocks and the script's tables from one config; the lobby rows through the engine
module's option table and the executable's panel.

**Spec:** [stonewall.md](../stonewall.md).

## Execution protocol

None. Run the whole plan, then report. (The owner, 2026-12-26: everything in one delivery.)

**Tests:** headless first. `scripts/test-stonewall.py` runs the mode's script against a mock engine; the builds check
every name they write. The game runs only at the milestones below, each run with many checks, in the background.

## Tasks

- [x] 1. **Data:** `config/stonewall.json`, `scripts/build-stonewall.js`: two headquarters, the squads, unlocks, capacity,
  rewards, roles, recon; strings; the taskbar's pages; the script's generated tables; the Operations module's AI files.
- [x] 2. **Maps:** `config/stonewall-maps.json`, `scripts/build-stonewall-maps.py`: the five maps with places, paths and options.
- [x] 3. **Script:** `hedgefire_stonewall*.scar`: setup, economy, waves, enemy, bosses, events, missions, rewards, roles,
  recon, finale, teammate.
- [x] 4. **Headless test** of 3 with every setting, 1 to 4 players, both sides, 40 waves.
- [x] 5. **Milestone 1 in the game:** a map of each kind starts, pages and unlocks shown, a unit of every kind made,
  prices, first waves.
- [x] 6. **Lobby:** eight options in the engine module, eight more rows in the executable, the screen.
- [x] 7. **Milestone 2 in the game:** a whole fast game with bosses, events, missions, rewards, teammate; both sides;
  the lobby driven by posted clicks.
- [x] 8. Fixes from 5 and 7, documents, `changes.md`, commit, deploy.

## Rulings

Made during the run, for the owner to review; each says what it costs to undo.

1. **Six pages of eleven units a side** (the two stock pages, longer, and four more): 66 units where the stock mode sells 17. The lists, unlocks
   and prices are `config/stonewall.json`; a unit moves by one line there.
2. **A role is chosen first, free, and then the unlocks appear in its place**, because the headquarters' card is full: six pages, four lines, capacity,
   rally point. Without a role no line can be bought.
3. **Capacity:** twelve steps alone, eight, six and five with two, three and four players, so that a full team stays near what the game carries
   smoothly. Numbers in the same file.
4. **Prices and incomes follow the stock mode's scale** (Riflemen 30, Sherman 200, Tiger 400; about one manpower a second), not the normal game's, with
   small steady incomes of munitions and fuel that the stock mode did not have.
5. **The Wehrmacht's veterancy comes with the unlock steps** (one to five for the line's class), as nobody can build the Kampfkraft Centre.
6. **A special building converts at once and free** when a squad enters, and sells two infantry squads, as in the stock mode.
7. **A boss every fourth wave and in the last; missions after waves 2, 6, 10, ...; events in about half of the other waves from the third on.**
8. **The rescued squad and the supply truck cannot be destroyed until they are reached or set off**, or their besiegers end the mission in seconds.
9. **Computer teammates buy by the mode's own rules** and not by the stock AI's, which knows nothing of this headquarters; the AI leads them in the field.
10. **The headquarters itself cannot be entered**, as in the stock mode: its card has no cell left for Unload and Repair. Repair from inside is in
    the four special buildings.
11. **The company commanders' orders and packages stay locked**, as the trees stay closed.
12. **The Castle War loses the 118 guns its author left in the castles to be crewed**, and two garrisons of statues: they would arm whoever comes first.
13. **The list shows one Boucamps, Hedgefire's.** The stock map is taken off the list: it runs in the Operations module with that module's older balance, and
    the lobby's settings do not reach its script. Deleting two files (`stonewall_boucamps.info` and `.options` in the mod's data) brings it back.
14. **The maps' ground and pictures are not tracked by Git** (100 MB of other people's work); the build writes them again from `downloads/`, and before a
    public release each needs its author's permission or name.
15. **A match counts as lost** when no player has a headquarters and no special building is left, as in the stock mode.
16. **A computer teammate counts as 0.6 of a person** in the enemy's numbers: in a trial match two computers alone were beaten in the middle of the
    waves made for two people (run `20261226T035755Z`). `budget.computer` in `config/stonewall-waves.json`.
17. **The Castle War is played by day.** Its own weather runs through 124 states, many of them a night in which nothing can be made out; the mode loads one overcast day,
    and the night comes as an event (`day` in `config/stonewall-maps.json`).
18. **Barricades were cleared in the city**, and one house that the game itself never finished: its author had closed the square in the middle, and the house kept
    everybody out of half the town.
19. **No weapon shop:** the weapons Hedgefire sells stand in base buildings, and this mode has none. The weapons squads carry, find and pick up work as always.
20. **The Tiger Ace costs no upkeep here.** In the normal game he lowers his owner's income by 100 manpower a minute; here that was more than the whole
    base income. The script gives it back while he lives.
21. **Two keys on the headquarters' card** (D soldiers, V vehicles), as in the stock mode; the four new pages have none.
22. **A person whose connection ends is replaced by a computer teammate**, for whom the mode buys from then on; the engine alone leaves his army standing
    (`SW.WatchPeople`). He cannot come back into the match, as in the whole game.
23. **One whose headquarters has fallen counts no more** in the enemy's numbers, as in the stock mode, though he may still hold a special building.
