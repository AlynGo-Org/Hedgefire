'use strict';
// Blitzkrieg's vehicles in Hedgefire's production buildings: the building and squad layer
// (docs/blitzkrieg-vehicles.md, "Design (2026-12-09)", item 4; settings: config/blitzkrieg-vehicles.json,
// whose inventory scripts/inventory-blitzkrieg-vehicles.js reads from Blitzkrieg's buildings).
//
// layout(building, data): the building's command panel with this layer. Cells 1 to 11 on two pages, the
// main page and Blitzkrieg's submenu (cell 12 is the rally point); an upgrade or ability shows on both.
// Placed in this order, each where what comes before leaves its cell free:
//   1. the building's own upgrades and abilities (stock and other features'), and the teams the weapon
//      production layer puts there (their cells are the owner's, 2026-12-07), which never move;
//   2. Blitzkrieg's: its submenu toggle, its research, and its squads of the inventory, at Blitzkrieg's
//      cell and page (squads Blitzkrieg gives one cell are a doctrine's or a reward's alternatives);
//   3. the building's own squads, at their stock cell (the cell weapon production gives the British HQ
//      truck's command trucks, its menu_cells) on the main page, or on the submenu in a building Hedgefire
//      gives the submenu Blitzkrieg's lacks (config added_submenus: the Wehrmacht Sturm Armory, whose own
//      squads and Blitzkrieg's need more than one page), so that each page is one game's panel.
// A weapon shop's building (the British HQ truck) has the shop's pages beside the submenu, and the two
// never show together (config/weapon-production.json shops[].page_mark): its page buttons show on the main
// page only, Back on neither (only on a shop page), and its weapon stand-ins belong to the shop's pages,
// which this layer leaves alone; build-blitzkrieg-vehicles.js hides the toggle while a page is open.
// A squad or button whose cell is taken moves, with the squads that share its cell, to the first cell
// free on its page, else on the other page (a squad, where the building has the submenu); a button to the
// first cell free on both pages, or, where none is and the building has the submenu, a research to the
// first cell free on the submenu once every squad stands, shown there alone (the Panzer Elite Logistik
// Kompanie: the stock anti-tank grenade upgrade holds Blitzkrieg's cell 9, its own squads and the shop's
// page buttons the main page's other cells). The build fails where none is free. `data`: the building as a
// writer holds it, its other layers applied; without it, the mod source's file, else the stock one.
//
// apply(relative, data): one file in place, or null for a file the layer does not touch:
// - a building of a layout: Blitzkrieg's squads in its production list, its research in its upgrade
//   table, the submenu toggle in its abilities;
// - a squad of a layout (not a team, whose page the weapon production layer gives: config
//   weapon-production.json team_buildings[].page_mark): its cell, and in a building with the submenu its
//   page, one requirement on the submenu mark, reason display (absent for the main page, present for the
//   submenu), as Blitzkrieg gates its squads; any other requirement on the mark goes; on the main page of a
//   weapon shop's building (the Panzer Elite Logistik Kompanie), one requirement on the weapon production
//   layer's open mark, absent, reason display, so that it hides while a shop page is open as the shop's own
//   buttons do (which carry it from that layer); and a stock squad Blitzkrieg makes buildable, the
//   structure Blitzkrieg requires that the stock file does not (config stock_requirements: the CCKW
//   truck's Barracks), in its first free slot unless it is there already;
// - a research or submenu toggle of a layout: its cell; a research placed on the submenu alone, one
//   requirement on the submenu mark, present, reason display (the mark hides upgrades on a building as it
//   hides squads: docs/blitzkrieg-architecture.md, "Measured in game").
// strip(data, building): the data without the layer's strings and mark requirements (cells are set by apply); a squad
// the named stock building makes itself stays.
// Every build that writes one of these files applies it before encoding (beside the weapon production
// layer): build-weapon-production.js (the Motor Pool), build-garrison-repair.js (the HQ),
// build-elite-mortar.js (the Weapon Support Center), build-veterancy.js and build-squad-weapons.js (the
// stock squads), scripts/build-blitzkrieg-vehicles.js the rest (the Tank Depot, the copies); its --check
// verifies every one in the mod source.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./rgd-edit');
const production = require('./weapon-production');
const garrisonOccupants = require('./garrison-occupants');
const tankCommander = require('./tank-commander');
const companyCommanders = require('./company-commanders');
const forwardHqs = require('./forward-hqs');
const {hash} = require(path.join(lib.places.tools, 'rgd-suite/bundled/rgd-tools/dist/hash'));

const config = lib.readConfig('blitzkrieg-vehicles.json');
const MARK = config.submenu_mark;
const MAIN_PAGE_OWN_BUTTONS = new Set(Object.keys(config.main_page_own_buttons ?? {}));
const CELLS = Array.from({length: 11}, (_, i) => i + 1);
const REQUIRED_NONE = 'requirements\\required_none.lua';
const ENTITY_UPGRADE = 'requirements\\required_entity_upgrade.lua';
const get = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const tables = table => (table?.entries ?? []).filter(entry => entry.value?.entries);
const toRef = relative => relative.replace(/\.rgd$/, '.lua').replaceAll('/', '\\');
const toRelative = ref => ref.replaceAll('\\', '/').replace(/\.lua$/, '.rgd').toLowerCase();
const strings = table => (table?.entries ?? []).filter(entry => entry.name !== '$REF' && typeof entry.value === 'string' && entry.value.endsWith('.lua'))
  .map(entry => toRelative(entry.value));

const vanilla = relative => fs.existsSync(path.join(lib.vanilla, relative)) ? lib.parse(lib.readVanilla(relative)).gameData : null;
const current = relative => fs.existsSync(path.join(lib.source, relative)) ? lib.parse(lib.readSource(relative)).gameData : vanilla(relative);

// The buildings of the layer, each with Blitzkrieg's squads (the inventory's), its research and its toggle.
const buildings = new Map();
// What a stock building makes itself (the US Barracks makes the jeep, which this layer places in the HQ).
const stockLists = new Map();
const stockMakes = (building, squad) => {
  if (!stockLists.has(building)) stockLists.set(building, new Set(strings(get(get(vanilla(building), 'spawner_ext'), 'squad_table'))));
  return stockLists.get(building).has(squad);
};
const entryOf = relative => {
  if (!buildings.has(relative)) buildings.set(relative, {building: relative, squads: [], research: [], submenu: []});
  return buildings.get(relative);
};
for (const entry of config.inventory) {
  const building = entryOf(entry.building);
  building.army = entry.army;
  building.squads.push(...entry.squads);
  building.research.push(...entry.research);
  building.submenu.push(...entry.submenu);
}
for (const [upgrade, sellers] of [...Object.entries(config.research_elsewhere ?? {}), ...Object.entries(config.research_more ?? {})]) {
  for (const seller of sellers) entryOf(seller).research.push(upgrade);
}
for (const building of buildings.values()) assert(building.submenu.length <= 1, `${building.building}: two submenu toggles`);
// Every string the layer puts in a building, by kind of table.
const OWN = {
  squads: new Set([...buildings.values()].flatMap(b => b.squads.map(s => s.file))),
  upgrades: new Set([...buildings.values()].flatMap(b => b.research)),
  abilities: new Set([...buildings.values()].flatMap(b => b.submenu)),
};
const cellOf = relative => {
  assert(Number.isInteger(config.panel_cells?.[relative]), `${relative}: no cell in config panel_cells (run scripts/inventory-blitzkrieg-vehicles.js)`);
  return config.panel_cells[relative];
};

// The weapon production layer's teams in a building (config/weapon-production.json).
const teamsIn = relative => production.config.teams.filter(team => production.config.team_buildings[team.building].entities.includes(relative));

function buttonCell(relative, bagName) {
  const bag = get(current(relative), bagName);
  if (bagName === 'upgrade_bag' && get(bag, 'ui_group') !== 'command_panel') return 0;
  if (bagName === 'ability_bag' && get(bag, 'activation') === 'always_on') return 0;
  return get(bag, 'ui_group_position') ?? 0;
}

const layouts = new Map();
function layout(building, data = null) {
  const key = building;
  if (!data && layouts.has(key)) return layouts.get(key);
  const spec = buildings.get(building);
  assert(spec, `${building}: no building of the layer`);
  const source = data ?? current(building);
  // Per page, per cell, what stands there: {what, by}: 'layer' (this layer's), 'team', or 'building' (the
  // building's own squads and buttons).
  const pages = {main: new Map(), sub: new Map()};
  const holders = (cell, page) => (pages[page].get(cell) ?? []).map(holder => holder.what);
  const take = (cell, page, what, by = 'layer') => {
    for (const p of page === 'both' ? ['main', 'sub'] : [page]) pages[p].set(cell, [...(pages[p].get(cell) ?? []), {what, by}]);
  };
  const free = (cell, page) => (page === 'both' ? ['main', 'sub'] : [page]).every(p => !holders(cell, p).length);
  // A cell no item of this layer and no team takes: where the building's own squads stay (a stock squad and
  // a stock button may share a cell, as the US HQ's Eselschreck and Airborne engineers do).
  const freeOfLayer = (cell, page) => (page === 'both' ? ['main', 'sub'] : [page])
    .every(p => !(pages[p].get(cell) ?? []).some(holder => holder.by !== 'building'));
  const hasSubmenu = spec.submenu.length > 0;
  const squads = new Map();
  const buttons = new Map();
  const shop = production.shopOf(building);
  if (shop && hasSubmenu) {
    assert.equal(shop.page_mark, MARK, `${building}: config/weapon-production.json shops[].page_mark must be ${MARK}, so that the shop's page buttons hide on the submenu`);
  }
  const pageButtons = new Set(shop ? production.PAGES.map(page => production.pageButtonRelative(shop.list, page, shop.cells[page])) : []);
  const standins = new Set(shop ? production.weaponsOf(shop).map(weapon => production.madeSquad(shop, weapon)) : []);
  // A building whose own buttons show on its main page only (config main_page_own_buttons): its submenu
  // holds Blitzkrieg's squads, the building's own squads it displaces and the research alone.
  const ownButtonsMainOnly = MAIN_PAGE_OWN_BUTTONS.has(building);
  assert(!ownButtonsMainOnly || hasSubmenu, `${building}: config main_page_own_buttons names it, and it has no submenu`);
  const ownButtonPage = ownButtonsMainOnly ? 'main' : 'both';
  const ownButtons = new Map();

  // 1. The building's own upgrades and abilities, and the teams.
  for (const upgrade of tables(get(source, 'upgrade_ext')).flatMap(table => strings(table.value)).filter(u => !OWN.upgrades.has(u))) {
    const cell = buttonCell(upgrade, 'upgrade_bag');
    if (cell > 0) {
      take(cell, ownButtonPage, upgrade, 'building');
      if (ownButtonsMainOnly) ownButtons.set(upgrade, {cell, page: 'main', kind: 'own-button', moved: false});
    }
  }
  for (const ability of strings(get(get(source, 'ability_ext'), 'abilities')).filter(a => !OWN.abilities.has(a) && a !== production.BACK)) {
    const cell = buttonCell(ability, 'ability_bag');
    if (cell > 0) {
      take(cell, pageButtons.has(ability) ? 'main' : ownButtonPage, ability, 'building');
      if (ownButtonsMainOnly && !pageButtons.has(ability)) ownButtons.set(ability, {cell, page: 'main', kind: 'own-button', moved: false});
    }
  }
  // A structure infantry enter shows the stock Unload button at its unload cell while a squad is inside, which
  // would hide a production button there (config/garrison-occupants.json unload_cell; owner, 2026-12-11).
  if (garrisonOccupants.isStructure(source)) take(garrisonOccupants.config.unload_cell, 'both', 'unload', 'building');
  const teams = teamsIn(building);
  for (const team of teams) {
    // A team in a building with the submenu stays on its main page by the weapon production layer's own
    // requirement (config/weapon-production.json team_buildings[].page_mark).
    if (hasSubmenu) {
      assert.equal(production.config.team_buildings[team.building].page_mark, MARK,
        `${team.building}: config/weapon-production.json page_mark must be ${MARK}, the submenu mark of ${building}`);
    }
    assert(free(team.cell, 'main'), `${building}: team ${team.squad} in cell ${team.cell}, which ${holders(team.cell, 'main').join(', ')} takes`);
    take(team.cell, 'main', team.squad, 'team');
    squads.set(team.squad, {cell: team.cell, page: 'main', kind: 'team', moved: false});
  }

  const displaced = [];
  // 2. Blitzkrieg's toggle and research (buttons), then its squads by cell.
  for (const ability of spec.submenu) {
    const cell = cellOf(ability);
    assert(free(cell, 'both'), `${building}: the submenu toggle's cell ${cell} is taken by ${[...holders(cell, 'main'), ...holders(cell, 'sub')].join(', ')}`);
    take(cell, 'both', ability);
    buttons.set(ability, {cell, kind: 'submenu', moved: false});
  }
  const byCell = (items, cellFn) => {
    const groups = new Map();
    for (const item of items) groups.set(cellFn(item), [...(groups.get(cellFn(item)) ?? []), item]);
    return [...groups.entries()].sort((a, b) => a[0] - b[0]);
  };
  // Research Blitzkrieg gives one cell (the Tank Depot's two steps, the second shown once the first is
  // bought) shares it, as in Blitzkrieg, and moves together.
  // Research config submenu_research names stands on the submenu alone (the British Commando glider's two switches).
  const onSubmenu = new Set(config.submenu_research ?? []);
  for (const [cell, group] of byCell([...new Set(spec.research)], cellOf)) {
    if (group.every(upgrade => onSubmenu.has(upgrade))) displaced.push({members: group, button: true, submenu: true, from: cell});
    else if (free(cell, 'both')) {
      for (const upgrade of group) {
        take(cell, 'both', upgrade);
        buttons.set(upgrade, {cell, kind: 'research', moved: false});
      }
    } else displaced.push({members: group, button: true, from: cell});
  }
  // A Tank Commander (config crew_squads) is no vehicle's alternative: he is a group of his own (Blitzkrieg gives the
  // British one the cell of the Tetrarchs, who stand on the Field Support truck's submenu and he on its main page).
  const apart = group => [group.filter(squad => !squad.crew), group.filter(squad => squad.crew)].filter(part => part.length);
  for (const [cell, group] of byCell(spec.squads, squad => squad.cell).flatMap(([cell, group]) => apart(group).map(part => [cell, part]))) {
    if (group.every(squad => free(cell, squad.page))) {
      for (const squad of group) {
        take(cell, squad.page, squad.file);
        squads.set(squad.file, {cell, page: squad.page, kind: 'blitzkrieg', moved: false});
      }
    } else displaced.push({members: group.map(squad => squad.file), pages: group.map(squad => squad.page), from: cell, kind: 'blitzkrieg'});
  }
  // 3. The building's own squads, at their stock cell (a Hedgefire squad's own; the cell weapon production
  // gives a shop's squad out of the build menu) on the main page; on the submenu where Hedgefire adds the
  // submenu to the building (config added_submenus: Blitzkrieg's squads keep its only page, the main one).
  const teamSquads = new Set(teams.map(team => team.squad));
  const own = strings(get(get(source, 'spawner_ext'), 'squad_table')).filter(s => !teamSquads.has(s) && !standins.has(s)
    && (!OWN.squads.has(s) || (stockMakes(building, s) && !spec.squads.some(squad => squad.file === s))));
  const ownCell = squad => production.ownerOf(squad)?.menu_cells?.[squad] ?? get(get(vanilla(squad) ?? current(squad), 'squad_ui_ext'), 'ui_group_position');
  // (The Panzer Elite Kampfgruppe Kompanie, whose added submenu holds the new squads, keeps its own on the main page: config new_squads_page.)
  const ownPage = config.added_submenus?.[building] && !config.new_squads_page?.[building] ? 'sub' : 'main';
  assert(ownPage === 'main' || hasSubmenu, `${building}: config added_submenus names it, and the inventory gave it no submenu toggle`);
  for (const [cell, group] of byCell(own, ownCell)) {
    if (freeOfLayer(cell, ownPage)) {
      for (const squad of group) {
        take(cell, ownPage, squad, 'building');
        squads.set(squad, {cell, page: ownPage, kind: 'own', moved: false});
      }
    } else {
      for (const squad of group) assert(vanilla(squad), `${building}: ${squad}, no stock squad, would move`);
      displaced.push({members: group, pages: group.map(() => ownPage), from: cell, kind: 'own'});
    }
  }

  // The displaced, in order: buttons, the building's own squads (familiar ones keep the main page where
  // a cell is free there), Blitzkrieg's, each by its cell; then the research that found no cell free on
  // both pages, on the submenu.
  const rank = item => (item.button ? 0 : item.kind === 'own' ? 1 : 2);
  const submenuOnly = [];
  for (const item of displaced.sort((a, b) => rank(a) - rank(b) || a.from - b.from)) {
    if (item.button) {
      const cell = item.submenu ? undefined : CELLS.find(c => free(c, 'both'));
      if (!cell && hasSubmenu) {
        submenuOnly.push(item);
        continue;
      }
      assert(cell, `${building}: no cell free on both pages for ${item.members.join(', ')}`);
      for (const member of item.members) {
        take(cell, 'both', member);
        buttons.set(member, {cell, kind: 'research', moved: true, from: item.from});
      }
      continue;
    }
    // A group keeps its pages if it can: the first page it holds, then the other (with the submenu).
    const wanted = item.pages.includes('sub') ? ['sub', 'main'] : ['main', 'sub'];
    let placed = null;
    for (const page of wanted.filter(p => p === 'main' || hasSubmenu)) {
      const cell = CELLS.find(c => item.members.every((member, i) => free(c, item.pages[i] === 'both' ? 'both' : page)));
      if (cell) { placed = {cell, page}; break; }
    }
    assert(placed, `${building}: no free cell for ${item.members.join(', ')} (cell ${item.from} taken)`);
    item.members.forEach((member, i) => {
      const page = item.pages[i] === 'both' ? 'both' : placed.page;
      take(placed.cell, page, member);
      squads.set(member, {cell: placed.cell, page, kind: item.kind, moved: true, from: item.from});
    });
  }
  for (const item of submenuOnly) {
    // Research one cell of two buildings holds (config research_cells: the repair engineers of both Panzer Elite Kommands).
    const wanted = item.members.map(member => config.research_cells?.[member]).find(Boolean);
    assert(!wanted || free(wanted, 'sub'), `${building}: ${item.members.join(', ')}: cell ${wanted} is taken by ${holders(wanted, 'sub').join(', ')}`);
    const cell = wanted ?? CELLS.find(c => free(c, 'sub'));
    assert(cell, `${building}: no cell free on both pages or on the submenu for ${item.members.join(', ')}`);
    for (const member of item.members) {
      take(cell, 'sub', member);
      buttons.set(member, {cell, page: 'sub', kind: 'research', moved: true, from: item.from});
    }
  }
  const result = {building, army: spec.army, submenu: hasSubmenu, squads, buttons, ownButtons,
    added: {squads: spec.squads.map(squad => squad.file), upgrades: spec.research, abilities: spec.submenu}};
  if (!data) layouts.set(key, result);
  return result;
}

// The place of every file the layer touches outside its buildings: squad or button -> {building, ...}. A
// file holds one cell (and a squad one page), so a file placed in two buildings (the submenu toggle in the
// Motor Pool and the Tank Depot) must stand in the same cell, on the same page, of a building with or
// without the submenu alike.
function places() {
  const found = new Map();
  for (const building of buildings.keys()) {
    const placed = layout(building);
    for (const [relative, place] of [...placed.squads, ...placed.buttons, ...placed.ownButtons]) {
      if (place.kind === 'team') continue;
      const earlier = found.get(relative);
      assert(!earlier || (earlier.cell === place.cell && earlier.page === place.page && earlier.submenu === placed.submenu),
        `${relative}: placed in ${earlier?.building} (cell ${earlier?.cell}) and ${building} (cell ${place.cell}) apart`);
      if (!earlier) found.set(relative, {building, submenu: placed.submenu, ...place});
    }
  }
  return found;
}

function markNode(present, reason = 'display') {
  const node = lib.instance(ENTITY_UPGRADE);
  lib.setField(node, 'upgrade_name', toRef(MARK));
  lib.setField(node, 'is_present', present);
  lib.setField(node, 'reason', reason);
  return node;
}
const isMarkNode = node => node.reference === ENTITY_UPGRADE && toRelative(get(node, 'upgrade_name') ?? '') === MARK;
// A requirement by what it asks, its help text (ui_name) aside.
const askedOf = node => JSON.stringify([node.reference, (node.entries ?? []).filter(entry => entry.name !== '$REF' && entry.name !== 'ui_name')
  .map(entry => [entry.name, entry.value?.entries ? askedOf(entry.value) : entry.value]).sort((a, b) => (a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : 0))]);
// The mark requirement in the first free slot. A table without one (the stock table holds seven slots) first
// empties a requirement that another of the table repeats, keeping the first: the Panzer Elite Jagdpanther's and
// Jagdtiger's tree node, which stood for the doctrine the table already requires until the Panzer Elite's trees came
// (2026-12-10 to 2026-12-18).
function putMark(requirements, node, relative) {
  const slots = tables(requirements);
  if (!slots.some(entry => entry.value.reference === REQUIRED_NONE)) {
    const seen = new Set();
    for (const entry of slots.sort((a, b) => Number(a.name.replace(/\D/g, '')) - Number(b.name.replace(/\D/g, '')))) {
      const asked = askedOf(entry.value);
      if (seen.has(asked)) lib.replaceNode(requirements, entry.name, lib.instance(REQUIRED_NONE));
      seen.add(asked);
    }
  }
  // Still none (the Panzer Elite Jagdpanther's, whose node stays a node once its army's trees are built, 2026-12-18): a requirement
  // that the player lack another company of the army goes where the table requires one of its companies, which excludes the others.
  if (!tables(requirements).some(entry => entry.value.reference === REQUIRED_NONE)) {
    const named = entry => toRelative(get(entry.value, 'upgrade_name') ?? '');
    const asked = entry => tables(get(entry.value, 'requirement_table')).filter(inner => inner.value.reference !== REQUIRED_NONE);
    const army = Object.values(companyCommanders.config.armies).map(spec => new Set(spec.companies.map(company => `upgrade/${company}.rgd`)))
      .find(companies => tables(requirements).some(entry => get(entry.value, 'is_present') === true && companies.has(named(entry))));
    const excluded = army && tables(requirements).find(entry => entry.value.reference === 'requirements\\required_unary_expr.lua'
      && get(entry.value, 'operation') === 'not' && asked(entry).length === 1 && army.has(named(asked(entry)[0])));
    if (excluded) lib.replaceNode(requirements, excluded.name, lib.instance(REQUIRED_NONE));
  }
  production.putRequirement(requirements, node, relative);
}
// The structures a requirement table requires (required_structure nodes, nested ones too), as paths.
function structuresIn(table) {
  const found = [];
  for (const entry of table?.entries ?? []) {
    if (!entry.value?.entries) continue;
    if (entry.value.reference === 'requirements\\required_structure.lua') found.push(toRelative(get(entry.value, 'structure_name') ?? ''));
    else found.push(...structuresIn(entry.value));
  }
  return found.sort();
}
function stripMarks(table, isMark = isMarkNode) {
  for (const entry of table.entries ?? []) {
    if (!entry.value?.entries) continue;
    if (isMark(entry.value)) entry.value = lib.instance(REQUIRED_NONE);
    else stripMarks(entry.value, isMark);
  }
}
// A requirement on the weapon production layer's open mark (some shop page is open).
const isOpenMarkNode = node => node.reference === ENTITY_UPGRADE && toRelative(get(node, 'upgrade_name') ?? '') === production.OPEN_MARK;
// The squads of this layer that stand on the main page of a weapon shop's building, the shop's own aside
// (the weapon production layer gates those): the Panzer Elite Logistik Kompanie's Blitzkrieg half-tracks.
// Without the open mark a shop page showed them in every cell its weapons leave free (Blitzkrieg's 250
// mortar half-track at cell 4 of the anti-tank and machine gun pages: runs 20261210T142125Z, 153043Z).
function shopMainPageSquads() {
  const found = new Set();
  for (const building of buildings.keys()) {
    if (!production.shopOf(building)) continue;
    for (const [relative, place] of layout(building).squads) {
      if (place.kind !== 'team' && place.page !== 'sub' && !production.ownerOf(relative)) found.add(relative);
    }
  }
  return found;
}
// The table a building's upgrades go in; a building without an upgrade extension gets the stock one.
function upgradeTable(data) {
  if (!data.entries.some(entry => entry.name === 'upgrade_ext')) {
    data.entries.push({name: 'upgrade_ext', hash: hash('upgrade_ext'), type: 100, value: lib.instance('ebpextensions\\upgrade_ext.lua')});
  }
  return lib.fieldAt(data, ['upgrade_ext', 'standard_upgrades']).value;
}

// The Tank Commander's layer (scripts/lib/tank-commander.js: his seat, the experience shared with him) and the gates of
// the commander trees on stock squads (scripts/lib/company-commanders.js) come first; a file only they touch returns
// their entry. What a forward headquarters asks (scripts/lib/forward-hqs.js) is built on the squad's place in its own building.
function apply(relative, data) {
  forwardHqs.strip(relative, data);
  const commander = tankCommander.apply(relative, data) ?? companyCommanders.gateSquad(relative, data);
  if (commander) companyCommanders.gateSquad(relative, data);
  const placed = place(relative, data);
  const forward = forwardHqs.apply(relative, data);
  return companyCommanders.regate(relative, data) ?? placed ?? commander ?? forward;
}
function place(relative, data) {
  if (buildings.has(relative)) {
    strip(data, relative);
    const placed = layout(relative, data);
    const squadTable = lib.fieldAt(data, ['spawner_ext', 'squad_table']).value;
    const listed = new Set(strings(squadTable));
    const squads = placed.added.squads.filter(squad => !listed.has(squad)).map(squad => production.putString(squadTable, 'squad_', toRef(squad), relative));
    const upgrades = placed.added.upgrades.map(upgrade => production.putString(upgradeTable(data), 'upgrade_', toRef(upgrade), relative));
    const abilities = placed.submenu ? placed.added.abilities.map(ability => production.putString(production.abilityTable(data), 'ability_', toRef(ability), relative)) : [];
    return {relative, kind: 'building', squads, upgrades, abilities};
  }
  const placed = places().get(relative);
  if (!placed) return null;
  return putInPlace(relative, data, placed);
}
function putInPlace(relative, data, place) {
  if (relative.startsWith('sbps/')) {
    const ui = lib.field(data, 'squad_ui_ext').value;
    // A squad in a production build menu shows at the menu's button (the British HQ truck's cell 5), not in
    // its own cell: weapon production takes the truck's two command trucks out of it, applied before this.
    assert(!get(ui, 'use_production_build_menu'), `${relative}: in a production build menu, where its cell ${place.cell} would not show`);
    lib.setField(ui, 'ui_group_position', place.cell);
    const requirements = production.requirementsOf(relative, data);
    stripMarks(requirements);
    if (place.submenu && place.page !== 'both') putMark(requirements, markNode(place.page === 'sub'), relative);
    if (!production.ownerOf(relative)) {
      stripMarks(requirements, isOpenMarkNode);
      if (shopMainPageSquads().has(relative)) {
        putMark(requirements, production.entityUpgrade(production.OPEN_MARK, false, production.gateReason(relative)), relative);
      }
    }
    const structure = config.stock_requirements?.[relative]?.structure;
    if (structure && !structuresIn(requirements).includes(structure)) {
      production.putRequirement(requirements, production.unlockNode({requirement: 'structure', structure}), relative);
    }
    return {relative, kind: 'squad', building: place.building, cell: place.cell, page: place.page, ...(structure ? {structure} : {})};
  }
  const bag = lib.field(data, relative.startsWith('abilities/') ? 'ability_bag' : 'upgrade_bag').value;
  if (place.kind === 'own-button') {
    // The building's own button, at its own cell, shown while the submenu is closed: an upgrade hides by a
    // display requirement, an ability only by one of usage_and_display (docs/blitzkrieg-architecture.md,
    // "Measured in game").
    const requirements = production.requirementsOf(relative, data);
    stripMarks(requirements);
    putMark(requirements, markNode(false, relative.startsWith('abilities/') ? 'usage_and_display' : 'display'), relative);
    return {relative, kind: place.kind, building: place.building, cell: place.cell, page: place.page};
  }
  lib.setField(bag, 'ui_group_position', place.cell);
  if (relative.startsWith('upgrade/')) {
    const marks = get(bag, 'requirements');
    if (marks) stripMarks(marks);
    if (place.page === 'sub') putMark(production.requirementsOf(relative, data), markNode(true), relative);
    // Research in a weapon shop's building (the US Supply Yard, the Kampfkraft Centre) hides while a page of weapons is open.
    if (production.shopOf(place.building) && config.research_more?.[relative]) {
      const requirements = production.requirementsOf(relative, data);
      stripMarks(requirements, isOpenMarkNode);
      putMark(requirements, production.entityUpgrade(production.OPEN_MARK, false, 'display'), relative);
    }
  }
  return {relative, kind: place.kind, building: place.building, cell: place.cell, ...(place.page ? {page: place.page} : {})};
}

function strip(data, building = null) {
  if (building) forwardHqs.strip(building, data);
  for (const [ext, field, own] of [['spawner_ext', 'squad_table', OWN.squads], ['ability_ext', 'abilities', OWN.abilities]]) {
    for (const entry of get(get(data, ext), field)?.entries ?? []) {
      if (typeof entry.value !== 'string' || !own.has(toRelative(entry.value))) continue;
      if (!(building && ext === 'spawner_ext' && stockMakes(building, toRelative(entry.value)))) entry.value = '';
    }
  }
  for (const table of tables(get(data, 'upgrade_ext'))) {
    for (const entry of table.value.entries) if (typeof entry.value === 'string' && OWN.upgrades.has(toRelative(entry.value))) entry.value = '';
  }
  const requirements = get(get(data, 'squad_requirement_ext'), 'requirement_table');
  if (requirements) stripMarks(requirements);
  return data;
}

// Every file the layer touches: its buildings, the squads, research and toggles they place, and the stock files of
// the Tank Commander's layer.
const layerFiles = () => [...new Set([...buildings.keys(), ...places().keys(), ...tankCommander.files(), ...companyCommanders.nodeSquadFiles(),
  ...companyCommanders.regateFiles(), ...forwardHqs.files()])].sort();

module.exports = {config, MARK, buildings, layout, places, apply, strip, layerFiles, markNode, structuresIn};
