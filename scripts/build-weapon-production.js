'use strict';
// Weapon production (docs/weapon-production.md): four shop buildings make hand-held infantry weapons
// like units, on three submenu pages by kind (docs/blitzkrieg-weapons.md); a SCAR rule turns each
// finished stand-in into its weapon on the ground in front of the building; the production buildings of
// each kind make Blitzkrieg's crewed teams (config teams), gated by the shops' unlock steps. Settings:
// config/weapon-production.json; the layer: scripts/lib/weapon-production.js. In-game tests:
// tests/runtime/cases/weapon_production_*.scar.
//
//   node scripts/build-weapon-production.js --write   build marks, page buttons, Back, stand-ins, grounds, shops, own buttons, strings, SCAR
//   node scripts/build-weapon-production.js --check   verify the mod source matches the plan
//
// Writes:
// - a mark per page and the open mark (copies of upgrade/ability_lock_out); the page buttons, one per
//   side, page and cell, each adding its page's mark and the open mark, shown in the main mode only;
//   and Back, shown on every page at config.back_cell, which removes them (abilities on
//   abilities/repair_ability, garrison repair's structure ability, made instant: owner, 2026-12-07);
// - per shop army and weapon, a stand-in squad and entity: invisible, silent, no population, the
//   weapon's price and time, shown on its page in its cell;
// - the new ground versions (a stock ground weapon with another model, pick-up item and name);
// - every shop building, own button and team building that no other build writes, each the stock file
//   with the layer (the others carry it from their own builds; --check verifies all);
// - the `weapon-production` strings, Data/scar/hedgefire_weapon_production.scar from
//   scripts/templates/weapon-production.scar, the mod's scarutil.scar, and
//   reports/weapon-production-verification.json (with --write).
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./lib/rgd-edit');
const localization = require('./lib/localization');
const scarutil = require('./lib/scarutil');
const squadWeapons = require('./lib/squad-weapons');
const veterancy = require('./lib/veterancy');
const layer = require('./lib/weapon-production');
const blitzkriegVehicles = require('./lib/blitzkrieg-vehicles');
const forwardHqs = require('./lib/forward-hqs');
const garrisonOccupants = require('./lib/garrison-occupants');
const aiScripts = require('./lib/ai-scripts');

const args = process.argv.slice(2);
assert(args.length === 1 && ['--write', '--check'].includes(args[0]), 'Use --write or --check');
const write = args[0] === '--write';
const {config, PAGES, STEPS, toRef, toRelative} = layer;
const get = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const tables = table => (table?.entries ?? []).filter(entry => entry.value?.entries);
const strings = table => (table?.entries ?? []).filter(e => e.name !== '$REF' && typeof e.value === 'string');
const vanillaData = relative => lib.parse(lib.readVanilla(relative)).gameData;
const sourceOrVanilla = relative => fs.existsSync(path.join(lib.source, relative)) ? lib.parse(lib.readSource(relative)).gameData : vanillaData(relative);
const luaPath = relative => relative.replace(/\.rgd$/, '.lua');
const round5 = value => Math.round(value / 5) * 5;
const NO_ABILITY_ACTION = 'action\\ability_action\\no_action.lua';
const UPGRADE_ADD = 'action\\ability_action\\upgrade_add.lua';
const UPGRADE_REMOVE = 'action\\ability_action\\upgrade_remove.lua';
const SLOT_ITEM_ADD = 'action\\upgrade_action\\slot_item_add.lua';
const SLOT_ITEM_REPLACE = 'action\\upgrade_action\\slot_item_replace.lua';
const firstId = localization.firstId('weapon-production');

// The weapons a stand-in makes, and the crewed teams the production buildings make (config teams:
// Blitzkrieg's copies, written by scripts/build-blitzkrieg-weapons.js with this layer's applyTeamGate;
// their names, prices, times and population are their own).
const items = config.weapons;
const teams = config.teams;

// A team's cell is free in each of its building's blueprints: no squad of the building's own (another
// build's too: the elite mortar section in the Weapon Support Center's cell 4), no command-panel upgrade
// and no ability it shows stands there (cells 1 to 11; 12 is the rally point), and no other team of the
// building takes it (scratch survey of the seven buildings, 2026-12-07). The squads and buttons the
// Blitzkrieg vehicles layer places (scripts/lib/blitzkrieg-vehicles.js) leave the teams their cells by
// its own layout, page by page, so they are not counted here.
const teamSquads = new Set(teams.map(team => team.squad));
const vehiclePlaces = blitzkriegVehicles.places();
function ownCells(relative) {
  const data = sourceOrVanilla(relative);
  const cells = new Map();
  const put = (cell, what) => { if (cell > 0 && !vehiclePlaces.has(what)) cells.set(cell, [...(cells.get(cell) ?? []), what]); };
  for (const squad of strings(get(get(data, 'spawner_ext'), 'squad_table')).filter(e => e.value).map(e => toRelative(e.value))
    .filter(squad => !teamSquads.has(squad))) {
    put(get(get(sourceOrVanilla(squad), 'squad_ui_ext'), 'ui_group_position'), squad);
  }
  for (const upgrade of strings(get(get(data, 'upgrade_ext'), 'standard_upgrades')).filter(e => e.value).map(e => toRelative(e.value))) {
    const bag = get(sourceOrVanilla(upgrade), 'upgrade_bag');
    if (get(bag, 'ui_group') === 'command_panel') put(get(bag, 'ui_group_position'), upgrade);
  }
  for (const ability of strings(get(get(data, 'ability_ext'), 'abilities')).filter(e => e.value).map(e => toRelative(e.value))) {
    const bag = get(sourceOrVanilla(ability), 'ability_bag');
    if (get(bag, 'activation') !== 'always_on') put(get(bag, 'ui_group_position'), ability);
  }
  return cells;
}
for (const [key, building] of Object.entries(config.team_buildings)) {
  const placed = teams.filter(team => team.building === key);
  assert(placed.length, `config team_buildings.${key}: no team`);
  assert.equal(new Set(placed.map(team => team.cell)).size, placed.length, `config team_buildings.${key}: two teams share a cell`);
  for (const relative of building.entities) {
    const taken = ownCells(relative);
    for (const team of placed) {
      assert(team.cell >= 1 && team.cell <= 11, `${team.id}: cell ${team.cell} is no command cell`);
      assert(!taken.has(team.cell), `${team.id}: cell ${team.cell} of ${relative} holds ${taken.get(team.cell)?.join(', ')}`);
    }
  }
}

// --- Strings: name and help per stand-in weapon, then name and help per page ----------------------
const texts = [
  ...items.flatMap(w => [w.name, `Makes one ${w.name}. It is placed on the ground in front of the building, where any infantry squad with room can pick it up.`]),
  ...PAGES.flatMap(page => [config.pages[page].name, config.pages[page].help]),
  config.back.name, config.back.help,
];
const weaponString = (weapon, field) => firstId + items.findIndex(w => w.id === weapon.id) * 2 + field;
const pageString = (page, field) => firstId + items.length * 2 + PAGES.indexOf(page) * 2 + field;
const backString = field => firstId + items.length * 2 + PAGES.length * 2 + field;

// --- The price and time rules ---------------------------------------------------------------------
// A Blitzkrieg weapon's packages are Blitzkrieg's (docs/blitzkrieg-weapons.md, "Hand-held weapons":
// "Blitzkrieg's upgrade cost where it sells the weapon"), read from its attribute layers.
const blitzkriegLayers = lib.readConfig('blitzkrieg-copies.json').layers.map(layer => path.join(lib.kit, layer));
const packageData = (weapon, relative) => {
  if (!weapon.blitzkrieg) return vanillaData(relative);
  const file = blitzkriegLayers.map(root => path.join(root, relative)).find(candidate => fs.existsSync(candidate));
  assert(file, `${weapon.id}: ${relative} is not in Blitzkrieg's attribute layers`);
  return lib.parse(fs.readFileSync(file)).gameData;
};
for (const weapon of items) {
  const gave = ref => weapon.items.includes(toRelative(ref ?? '').toLowerCase());
  const perWeapon = weapon.packages.map(pkg => {
    const bag = lib.field(packageData(weapon, pkg), 'upgrade_bag').value;
    const gives = tables(lib.field(bag, 'actions').value).map(e => e.value).filter(node =>
      (node.reference === SLOT_ITEM_ADD && gave(get(node, 'slot_item'))) ||
      (node.reference === SLOT_ITEM_REPLACE && gave(get(node, 'new_slot_item')))).length;
    assert(gives > 0, `${pkg}: gives no ${weapon.id}`);
    const cost = lib.fieldAt(bag, ['time_cost', 'cost']).value;
    return {manpower: get(cost, 'manpower') / gives, munition: get(cost, 'munition') / gives};
  });
  assert.equal(weapon.manpower ?? 0, round5(Math.max(...perWeapon.map(p => p.manpower))), `${weapon.id}: manpower breaks the price rule`);
  assert.equal(weapon.munition, round5(Math.max(...perWeapon.map(p => p.munition))), `${weapon.id}: munitions break the price rule`);
  assert.equal(weapon.seconds, Math.min(45, round5(10 + weapon.munition / 5)), `${weapon.id}: time breaks the time rule`);
}

// --- Unlocks (section 7): each shop's two steps, and the steps each page needs ------------------------
for (const shop of config.shops) for (const name of STEPS) {
  const step = shop.unlocks?.[name];
  assert(step, `${shop.army}: no ${name} unlock step`);
  const named = [step.upgrade, step.structure, ...(step.entities ?? [])].filter(Boolean);
  assert(named.length > 0, `${shop.army}: the ${name} unlock step names nothing`);
  for (const relative of named) assert(fs.existsSync(path.join(lib.vanilla, relative)), `${shop.army}: ${relative} does not exist`);
}
// Every page needs the first step, so the light weapons always come first (owner, 2026-12-03); the
// rifles and machine gun pages need it alone, the anti-tank page both (owner, 2026-12-05), as the teams
// in their buildings (owner, 2026-12-07).
for (const page of PAGES) {
  const steps = config.pages[page].steps;
  assert(Array.isArray(steps) && steps[0] === 'first' && steps.every(step => STEPS.includes(step)) && new Set(steps).size === steps.length,
    `config pages.${page}.steps: the first step, then the second or nothing`);
}
const describeStep = step => step.requirement === 'player_upgrade' ? `player upgrade ${toRef(step.upgrade)}`
  : step.requirement === 'structure' ? `structure ${toRef(step.structure)}` : `entity ${step.entities.map(toRef).join(' or ')}`;
const wantedUnlocks = (shop, page) => config.pages[page].steps.map(step => describeStep(shop.unlocks[step])).sort();
// What a requirement node unlocks by, in describeStep's words; null for any other node.
function describeNode(node) {
  const value = name => get(node, name);
  if (node.reference === 'requirements\\required_player_upgrade.lua') return `player upgrade ${value('upgrade_name')}`;
  if (node.reference === 'requirements\\required_structure.lua') return `structure ${value('structure_name')}`;
  if (node.reference === 'requirements\\required_entity.lua') return `entity ${value('entity_blueprint_name')}`;
  if (node.reference === 'requirements\\required_binary_expr.lua' && value('operation') === 'or') {
    return `entity ${[1, 2].map(i => get(get(value(`requirement_table_${i}`), 'required_1'), 'entity_blueprint_name')).join(' or ')}`;
  }
  return null;
}

// --- Icons: the package's own icon, or the exported one ---------------------------------------------
const iconOf = weapon => weapon.icon ?? get(get(lib.field(vanillaData(weapon.packages[0]), 'upgrade_bag').value, 'ui_info'), 'icon_name');
for (const weapon of items) assert(iconOf(weapon), `${weapon.id}: no icon`);

// --- Teams: their price, time and population, the sums of their loadouts' entities (as the engine
// charges a squad), read from the mod source ---------------------------------------------------------
const teamFile = relative => {
  assert(fs.existsSync(path.join(lib.source, relative)), `${relative}: not in the mod source; run scripts/build-blitzkrieg-weapons.js --write`);
  return lib.parse(lib.readSource(relative)).gameData;
};
function teamCost(team) {
  const total = {manpower: 0, munition: 0, fuel: 0, seconds: 0, population: 0};
  for (const row of tables(get(get(teamFile(team.squad), 'squad_loadout_ext'), 'unit_list'))) {
    const type = get(get(row.value, 'type'), 'type');
    const count = get(row.value, 'num');
    if (!type || !count) continue;
    const entity = sourceOrVanilla(toRelative(type).toLowerCase());
    const cost = get(get(entity, 'cost_ext'), 'time_cost');
    for (const name of ['manpower', 'munition', 'fuel']) total[name] += (get(get(cost, 'cost'), name) ?? 0) * count;
    total.seconds += (get(cost, 'time_seconds') ?? 0) * count;
    total.population += (get(get(entity, 'population_ext'), 'personnel_pop') ?? 0) * count;
  }
  for (const name of Object.keys(total)) total[name] = Math.round(total[name] * 100) / 100;
  return total;
}
const teamCosts = new Map(teams.map(team => [team.id, teamCost(team)]));
// Which teams are anti-tank guns, for the AI's team budget (the inventory's class).
const inventoryTeams = lib.readConfig('blitzkrieg-weapons.json').team;
const antiTank = team => inventoryTeams.find(entry => `${entry.army}:${entry.id}` === team.team)?.class === 'anti_tank_gun';
// A page button shows its page's exported "enter" icon; Back the stock back icon. Config icons.enter_note.
const enterIcon = (list, page) => `abilities\\hedgefire_weapons_page_${list}_${page}`;

// --- Marks, page buttons and Back ------------------------------------------------------------------
const markFiles = [...PAGES.map(layer.markRelative), layer.OPEN_MARK].map(relative => ({relative, candidate: lib.readVanilla(config.mark_template)}));
function clearActions(bag) {
  const list = lib.field(bag, 'action_list').value;
  for (const group of tables(list)) for (const action of tables(group.value)) lib.replaceNode(group.value, action.name, lib.instance(NO_ABILITY_ACTION));
  return list;
}
const onlyRequirements = layer.onlyRequirements;
// An instant ability on the shop (activation timed for no time, as the stock off-map abilities of a
// building are): no cost, no recharge, usable while a squad is inside, at `cell`; `actions` are
// [action, mark] pairs run when pressed; `gates` its requirements. A button hidden by a mark is gated
// usage_and_display: an ability's display-only gate did not hide it (probe run 20261202T104827Z), as
// for every ability this project hides by a mark (docs/blitzkrieg-architecture.md, pattern 2).
function instantButton(relative, cell, actions, gates, icon, name, help) {
  const original = lib.readVanilla(config.button_template);
  const data = structuredClone(lib.parse(original).gameData);
  const bag = lib.field(data, 'ability_bag').value;
  for (const [field, value] of Object.entries({
    activation: 'timed', enable_in_hold: true, casters_can_evacuate: false, garrison_target: false,
    squad_caster: 'one_entity', target: 'tp_any', range: 0, range_ignore: true, chase_target: false,
    is_default_action: false, disable_combat: false, duration_time: 0, ui_usage_txt: 0,
    validate_actions: false, has_speech_code: false, recharge_time: 0,
    toggled_recharge_time_on: 0, toggled_recharge_time_off: 0, ui_group: 'command_panel',
    ui_group_position: cell, ui_alternate_icon: '',
  })) lib.setField(bag, field, value);
  const cost = lib.field(bag, 'cost').value;
  for (const entry of cost.entries.filter(e => e.name !== '$REF')) lib.setField(cost, entry.name, 0);
  onlyRequirements(lib.field(bag, 'requirements').value, gates, relative);
  const list = clearActions(bag);
  actions.forEach(([action, mark], i) => {
    lib.setField(lib.replaceNode(lib.field(list, 'start_self_actions').value, `action_0${i + 1}`, lib.instance(action)), 'upgrade', toRef(mark));
  });
  const ui = lib.field(bag, 'ui_info').value;
  lib.setField(ui, 'icon_name', icon);
  lib.setField(ui, 'hotkey_name', '');
  lib.setField(ui, 'screen_name', name);
  lib.setField(ui, 'help_text', help);
  lib.setField(ui, 'extra_text', 0);
  return {relative, candidate: lib.rebuild(original, data)};
}
const buttonFiles = [];
for (const shop of config.shops) {
  for (const page of PAGES) {
    const relative = layer.pageButtonRelative(shop.list, page, shop.cells[page]);
    if (buttonFiles.some(file => file.relative === relative)) continue;
    // In the main mode only: it adds its page's mark, which shows the page's weapons, and the open
    // mark, which hides the shop's own buttons and every page button. A shop whose building has a
    // submenu of its own (shops[].page_mark: Blitzkrieg's vehicles, scripts/lib/blitzkrieg-vehicles.js)
    // hides its page buttons while that is open too, as the building's own buttons hide on a page; a
    // button file another shop shares (the same list and cell) carries that gate too, harmless in a
    // building where the mark never comes.
    const submenus = [...new Set(config.shops.filter(other => PAGES.some(p => layer.pageButtonRelative(other.list, p, other.cells[p]) === relative))
      .map(other => other.page_mark).filter(Boolean))].sort();
    buttonFiles.push(instantButton(relative, shop.cells[page], [[UPGRADE_ADD, layer.markRelative(page)], [UPGRADE_ADD, layer.OPEN_MARK]],
      [layer.entityUpgrade(layer.OPEN_MARK, false, 'usage_and_display'), ...submenus.map(mark => layer.entityUpgrade(mark, false, 'usage_and_display'))],
      enterIcon(shop.list, page), pageString(page, 0), pageString(page, 1)));
  }
}
// On every page: it removes every page's mark and the open mark, back to the main mode.
assert(PAGES.length + 1 <= 5, 'Back removes every mark in the five action slots of the template');
buttonFiles.push(instantButton(layer.BACK, config.back_cell, [...PAGES.map(page => [UPGRADE_REMOVE, layer.markRelative(page)]), [UPGRADE_REMOVE, layer.OPEN_MARK]],
  [layer.entityUpgrade(layer.OPEN_MARK, true, 'usage_and_display')], config.icons.back_icon, backString(0), backString(1)));
// The page buttons share the main mode with the shop's own buttons, so each takes a cell of its own
// that no own button, fixed control (skip_cells) or the rally point (12) uses (docs/blitzkrieg-weapons.md,
// "Team weapons": the cells read in the data). A page button and Back are abilities, and the command
// panel has ability buttons for cells 5 to 12 only (the stock art/ui/screens/taskbar*.screen define
// command_ability_button_05 to _12): the Panzer Elite's anti-tank page button at 4 never showed (run
// 20261206T063331Z), so they take cells from 5 to 11.
const ABILITY_CELLS = [5, 6, 7, 8, 9, 10, 11];
assert(ABILITY_CELLS.includes(config.back_cell), `back_cell ${config.back_cell}: no ability button there (cells 5 to 11)`);
const ownCell = (shop, relative) => {
  if (shop.menu_cells?.[relative] !== undefined) return shop.menu_cells[relative];
  // An own squad Blitzkrieg's vehicles displace onto their submenu (the Panzer Elite Logistik Kompanie's:
  // scripts/lib/blitzkrieg-vehicles.js) stands in no cell of the main mode.
  if (vehiclePlaces.get(relative)?.page === 'sub') return null;
  const data = sourceOrVanilla(relative);
  if (relative.startsWith('sbps/')) return get(get(data, 'squad_ui_ext'), 'ui_group_position');
  if (relative.startsWith('upgrade/')) return get(get(data, 'upgrade_bag'), 'ui_group_position');
  return get(get(data, 'ability_bag'), 'ui_group_position');
};
for (const shop of config.shops) {
  assert.deepEqual(Object.keys(shop.cells).sort(), [...PAGES].sort(), `${shop.army}: a cell for each page`);
  const buttons = PAGES.map(page => shop.cells[page]);
  const owned = new Set(shop.own.map(relative => ownCell(shop, relative)));
  for (const [relative, cell] of Object.entries(shop.menu_cells ?? {})) {
    assert(shop.own.includes(relative) && relative.startsWith('sbps/'), `${shop.army}: menu_cells names ${relative}, not one of its own squads`);
    const sharing = shop.own.filter(other => other !== relative && ownCell(shop, other) === cell && !(other in (shop.never_shown ?? {})));
    assert.deepEqual(sharing, [], `${shop.army}: ${relative}'s cell ${cell} is shared in the main mode`);
  }
  assert.equal(new Set(buttons).size, buttons.length, `${shop.army}: two page buttons share a cell`);
  for (const page of PAGES) {
    const cell = shop.cells[page];
    assert(ABILITY_CELLS.includes(cell), `${shop.army}: the ${page} button's cell ${cell} has no ability button (cells 5 to 11)`);
    assert(!(shop.skip_cells ?? []).includes(cell) && !owned.has(cell), `${shop.army}: the ${page} button's cell ${cell} is taken in the main mode`);
    const onPage = layer.weaponsOf(shop).filter(weapon => weapon.page === page).map(weapon => weapon.cell);
    assert(!onPage.includes(config.back_cell) && !onPage.includes(12), `${shop.army}: a ${page} weapon takes Back's cell or the rally point`);
  }
}

// --- Grounds ---------------------------------------------------------------------------------------
const pickupOf = data => {
  const action = lib.fieldAt(data, ['slotitem_ext', 'on_pickup_actions', 'action_01']).value;
  assert.equal(action.reference, SLOT_ITEM_ADD, 'A ground weapon gives its item with its first pick-up action');
  return toRelative(get(action, 'slot_item'));
};
const groundFiles = [];
for (const weapon of config.weapons.filter(w => w.new_ground)) {
  const template = weapon.new_ground.template ?? config.ground_template;
  const original = lib.readVanilla(template);
  const data = structuredClone(lib.parse(original).gameData);
  layer.layDown(data, weapon.new_ground.animator);
  lib.setField(lib.fieldAt(data, ['slotitem_ext', 'on_pickup_actions', 'action_01']).value, 'slot_item', toRef(weapon.items[0]));
  lib.setField(lib.field(data, 'ui_ext').value, 'screen_name', weaponString(weapon, 0));
  groundFiles.push({relative: layer.groundRelative(weapon), weapon: weapon.id, candidate: lib.rebuild(original, data), data});
}
// Stock ground versions whose model no archive holds get a model that exists (config ground_fixes).
for (const fix of config.ground_fixes) {
  const original = lib.readVanilla(fix.ground);
  const data = structuredClone(lib.parse(original).gameData);
  layer.layDown(data, fix.animator);
  groundFiles.push({relative: fix.ground, weapon: null, candidate: lib.rebuild(original, data), data});
}
// A ground version this build writes, a copy another build wrote (Blitzkrieg's, scripts/build-blitzkrieg-weapons.js), or stock.
const groundData = weapon => groundFiles.find(file => file.weapon === weapon.id || (file.weapon === null && file.relative === weapon.ground))?.data ?? sourceOrVanilla(layer.groundRelative(weapon));
for (const weapon of items) {
  const item = pickupOf(groundData(weapon));
  assert(weapon.items.includes(item), `${weapon.id}: its ground gives ${item}`);
  // Every weapon a shop sells takes one item slot (docs/squad-weapons.md, "Capacity").
  const size = get(lib.field(sourceOrVanilla(item), 'slot_item_bag').value, 'slot_size');
  assert.equal(size, squadWeapons.config.capacity.weapon_slot_size, `${item}: slot size ${size}; build-squad-weapons.js must give it one slot`);
}
// No two weapons lie on the ground alike, but for one weapon under two names (config same_looks).
const looks = new Map();
for (const weapon of items) {
  const model = get(lib.field(groundData(weapon), 'entity_blueprint_ext').value, 'animator').toLowerCase();
  const other = looks.get(model);
  assert(!other || config.same_looks.weapons.some(group => group.includes(weapon.id) && group.includes(other)), `${weapon.id} lies on the ground as ${other} does: ${model}`);
  if (!other) looks.set(model, weapon.id);
}

// --- Stand-ins -------------------------------------------------------------------------------------
const standinFiles = [];
// A false flag alone still leaves the template's ready call on the queue entry.
// Clear the codes on both the hidden soldier and its squad, including fallback speakers.
function silenceStandin(ui) {
  lib.setField(ui, 'has_speech_code', false);
  for (const entry of ui.entries) {
    if (entry.value?.reference !== 'tables\\speech_code.lua') continue;
    for (const code of entry.value.entries) {
      if (/^code_\d+$/.test(code.name)) lib.setField(entry.value, code.name, '');
    }
  }
}
// The weapons an entity's hardpoints name (combat_ext.hardpoints.<n>.weapon_table.<n>.weapon).
function weaponsOfEntity(entity) {
  return tables(get(get(entity, 'combat_ext'), 'hardpoints'))
    .flatMap(hardpoint => tables(get(hardpoint.value, 'weapon_table')).map(slot => get(slot.value, 'weapon')))
    .filter(Boolean);
}
for (const shop of config.shops) {
  const template = config.standin.templates[shop.army];
  for (const weapon of layer.weaponsOf(shop).filter(w => !w.squad)) {
    const entityRelative = layer.standinEntity(shop.army, weapon.id);
    const entityOriginal = lib.readVanilla(template.entity);
    const entity = structuredClone(lib.parse(entityOriginal).gameData);
    lib.setField(lib.field(entity, 'entity_blueprint_ext').value, 'is_visible_in_game', false);
    const ui = lib.field(entity, 'ui_ext').value;
    silenceStandin(ui);
    for (const [name, value] of Object.entries({speech_directory: '', minimap_enable: false, sloppy_selectable: false,
      obb_selectable: false, screen_name: weaponString(weapon, 0)})) lib.setField(ui, name, value);
    lib.setField(lib.field(entity, 'population_ext').value, 'personnel_pop', 0);
    const timeCost = lib.fieldAt(entity, ['cost_ext', 'time_cost']).value;
    lib.setField(timeCost, 'time_seconds', weapon.seconds);
    const cost = lib.field(timeCost, 'cost').value;
    for (const entry of cost.entries.filter(e => e.name !== '$REF')) lib.setField(cost, entry.name, 0);
    lib.setField(cost, 'manpower', weapon.manpower ?? 0);
    lib.setField(cost, 'munition', weapon.munition);
    lib.setField(lib.fieldAt(entity, ['sight_ext', 'sight_package']).value, 'outer_radius', 0);
    for (const entry of strings(lib.fieldAt(entity, ['ability_ext', 'abilities']).value)) entry.value = '';
    // No weapon, so the AI derives no anti-class rating from it (config standin.ai_note).
    assert.equal(config.standin.ai.weapons, false, 'the stand-ins carry no weapon');
    for (const hardpoint of tables(lib.fieldAt(entity, ['combat_ext', 'hardpoints']).value)) {
      for (const slot of tables(get(hardpoint.value, 'weapon_table'))) lib.setField(slot.value, 'weapon', '');
    }
    assert.deepEqual(weaponsOfEntity(entity), [], `${entityRelative}: a weapon is left`);
    standinFiles.push({relative: entityRelative, candidate: lib.rebuild(entityOriginal, entity)});

    const squadRelative = layer.standinSquad(shop.army, weapon.id);
    const squadOriginal = lib.readVanilla(template.squad);
    const squad = structuredClone(lib.parse(squadOriginal).gameData);
    for (const row of tables(lib.fieldAt(squad, ['squad_loadout_ext', 'unit_list']).value)) {
      const type = lib.field(row.value, 'type').value;
      if (row.name !== 'unit_01') { assert.equal(get(type, 'type'), '', `${template.squad}: ${row.name} must be empty`); continue; }
      lib.setField(type, 'type', toRef(entityRelative));
      lib.setField(row.value, 'num', 1);
      lib.setField(row.value, 'max', 1);
    }
    const squadUi = lib.field(squad, 'squad_ui_ext').value;
    silenceStandin(squadUi);
    for (const [name, value] of Object.entries({icon_name: iconOf(weapon), screen_name: weaponString(weapon, 0), help_text: weaponString(weapon, 1),
      extra_text: 0, hotkey_name: '', ui_group_position: weapon.cell})) lib.setField(squadUi, name, value);
    layer.onlyRequirements(lib.fieldAt(squad, ['squad_requirement_ext', 'requirement_table']).value, layer.weaponNodes(shop, weapon), squadRelative);
    for (const route of [['squad_ability_ext', 'abilities'], ['squad_upgrade_ext', 'upgrades']]) {
      for (const entry of strings(get(get(squad, route[0]), route[1]))) entry.value = '';
    }
    const slots = lib.field(squad, 'squad_item_slot_ext').value;
    lib.setField(slots, 'can_pick_up', false);
    lib.setField(slots, 'num_slots', 0);
    const ai = lib.field(squad, 'squad_ai_ext').value;
    lib.setField(ai, 'class_rating', config.standin.ai.class_rating);
    lib.setField(ai, 'special_unit_type', config.standin.ai.special_unit_type);
    assert(!squadWeapons.inScope(squadRelative, squad) && !veterancy.inScopePath(squadRelative), `${squadRelative}: a squad layer would take it`);
    standinFiles.push({relative: squadRelative, candidate: lib.rebuild(squadOriginal, squad)});
  }
}

// --- Shop buildings and own buttons ------------------------------------------------------------------
// The buttons a shop offers itself, from its file without this layer: its squads, its command-panel
// upgrades and its abilities with a cell. The settings list them; this keeps the list true.
function ownButtons(building) {
  // Without this layer and Blitzkrieg's vehicles' (the British HQ truck's submenu and vehicles).
  const data = blitzkriegVehicles.strip(layer.strip(sourceOrVanilla(building)), building);
  const refs = table => strings(table).filter(e => e.value.endsWith('.lua')).map(e => toRelative(e.value));
  const squads = refs(get(get(data, 'spawner_ext'), 'squad_table'));
  const upgrades = refs(get(get(data, 'upgrade_ext'), 'standard_upgrades')).filter(u => get(get(sourceOrVanilla(u), 'upgrade_bag'), 'ui_group') === 'command_panel');
  const abilities = refs(get(get(data, 'ability_ext'), 'abilities')).filter(a => {
    const bag = get(sourceOrVanilla(a), 'ability_bag');
    return get(bag, 'ui_group_position') > 0 && get(bag, 'activation') !== 'always_on';
  });
  return [...squads, ...upgrades, ...abilities].sort();
}
for (const shop of config.shops) for (const building of shop.buildings) {
  assert.deepEqual(ownButtons(building), [...shop.own].sort(), `${building}: its own buttons differ from the settings`);
}
const reportPath = path.join(lib.kit, 'reports/weapon-production-verification.json');
const previousReport = fs.existsSync(reportPath) ? JSON.parse(fs.readFileSync(reportPath, 'utf8')) : null;
const previousFiles = new Map((previousReport?.files ?? []).map(item => [item.file, item.sha256]));
// A layer file is this build's when the mod source holds no file for it, the stock bytes, or this
// build's earlier output; any other file belongs to the build that wrote it, which applies the layer.
function writtenHere(relative) {
  if (!fs.existsSync(path.join(lib.vanilla, relative))) return false;
  const filename = path.join(lib.source, relative);
  if (!fs.existsSync(filename)) return true;
  const current = fs.readFileSync(filename);
  return current.equals(lib.readVanilla(relative)) || previousFiles.get(relative) === lib.sha(current);
}
const layerFiles = layer.layerFiles();
const shopFiles = layerFiles.filter(writtenHere).map(relative => {
  const original = lib.readVanilla(relative);
  const data = structuredClone(lib.parse(original).gameData);
  if (relative.startsWith('sbps/')) assert(!squadWeapons.inScope(relative, data) && !veterancy.plan(relative, data), `${relative}: a squad layer applies, so its build must write it`);
  layer.apply(relative, data);
  blitzkriegVehicles.apply(relative, data);
  garrisonOccupants.applySquad(relative, data);
  return {relative, candidate: lib.rebuild(original, data)};
});

// --- Receivers (section 8): the squads a weapon made for an AI player is handed to ------------------
for (const shop of config.shops) for (const tier of ['first', 'second']) {
  for (const squad of config.ai.receivers[shop.army][tier]) assert(fs.existsSync(path.join(lib.vanilla, squad)), `${squad}: no such squad`);
}
const receiverTiers = shop => ['first', 'second'].map(tier => `{${config.ai.receivers[shop.army][tier].map(squad => `BP_GetSquadBlueprint("${luaPath(squad)}")`).join(', ')}}`).join(', ');

// --- SCAR ------------------------------------------------------------------------------------------
const offsets =config.scar.rings.flatMap(({radius, slots}) => Array.from({length: slots}, (_, step) =>
  [Math.cos(2 * Math.PI * step / slots), Math.sin(2 * Math.PI * step / slots)].map(value => Number((value * radius).toFixed(4)))));
// No slot of the ring may lie inside the building: the push-out margin exceeds the widest ring.
assert(config.scar.front_margin > Math.max(...config.scar.rings.map(ring => ring.radius)), 'front_margin must exceed the widest ring');
assert(Number.isFinite(config.scar.edge_inset) && config.scar.edge_inset > 0, 'config scar.edge_inset: metres inside the playable area');
const pickupRelative = weapon => pickupOf(groundData(weapon));
const scarData = [
  `\tinterval = ${config.scar.interval},`,
  `\tfront_margin = ${config.scar.front_margin},`,
  `\tedge_inset = ${config.scar.edge_inset},`,
  `\toffsets = {${offsets.map(([x, z]) => `{${x}, ${z}}`).join(', ')}},`,
  '\t-- The pages in their order, the unlock steps each needs, their marks and the open mark (read by the',
  '\t-- tests and the harness).',
  `\tpages = {${PAGES.map(page => `"${page}"`).join(', ')}},`,
  `\tsteps = {${PAGES.map(page => `${page} = {${config.pages[page].steps.map(step => `"${step}"`).join(', ')}}`).join(', ')}},`,
  '\tmarks = {',
  ...PAGES.map(page => `\t\t${page} = BP_GetUpgradeBlueprint("${luaPath(layer.markRelative(page))}"),`),
  '\t},',
  `\topen_mark = BP_GetUpgradeBlueprint("${luaPath(layer.OPEN_MARK)}"),`,
  '\t-- Back, on every page of every shop, and its cell.',
  `\tback = BP_GetAbilityBlueprint("${luaPath(layer.BACK)}"),`,
  `\tback_cell = ${config.back_cell},`,
  '\t-- Per army (Player_GetRaceName): its shop buildings, page buttons and their cells, and weapons; and',
  '\t-- its crewed teams, each made by its production building in its cell, which the rule leaves alone.',
  '\tarmies = {',
  ...config.shops.map(shop => [
    `\t\t${shop.army} = {`,
    `\t\t\tshops = {${shop.buildings.map(b => `BP_GetEntityBlueprint("${luaPath(b)}")`).join(', ')}},`,
    `\t\t\tpage_buttons = {${PAGES.map(page => `${page} = BP_GetAbilityBlueprint("${luaPath(layer.pageButtonRelative(shop.list, page, shop.cells[page]))}")`).join(', ')}},`,
    `\t\t\tpage_cells = {${PAGES.map(page => `${page} = ${shop.cells[page]}`).join(', ')}},`,
    `\t\t\treceivers = {${receiverTiers(shop)}},`,
    '\t\t\tweapons = {',
    ...layer.weaponsOf(shop).map(w => `\t\t\t\t{id = "${w.id}", page = "${w.page}", cell = ${w.cell}, manpower = ${w.manpower ?? 0}, munition = ${w.munition}, seconds = ${w.seconds}, ` +
      `squad = BP_GetSquadBlueprint("${luaPath(layer.standinSquad(shop.army, w.id))}"), ground = BP_GetEntityBlueprint("${luaPath(layer.groundRelative(w))}"), ` +
      `item = BP_GetSlotItemBlueprint("${luaPath(pickupRelative(w))}")},`),
    '\t\t\t},',
    '\t\t\tteams = {',
    ...teams.filter(team => team.army === shop.army).map(team => `\t\t\t\t{id = "${team.id}", building = "${team.building}", cell = ${team.cell}, ` +
      `buildings = {${config.team_buildings[team.building].entities.map(b => `BP_GetEntityBlueprint("${luaPath(b)}")`).join(', ')}}, ` +
      `manpower = ${teamCosts.get(team.id).manpower}, munition = ${teamCosts.get(team.id).munition}, fuel = ${teamCosts.get(team.id).fuel}, ` +
      `seconds = ${teamCosts.get(team.id).seconds}, population = ${teamCosts.get(team.id).population}, squad = BP_GetSquadBlueprint("${luaPath(team.squad)}")},`),
    '\t\t\t},',
    '\t\t},',
  ].join('\n')),
  '\t},',
].join('\n') + '\n';
const DATA_MARK = '--@DATA@--\n';
const scarTemplate = fs.readFileSync(path.join(lib.kit, config.scar.template), 'latin1');
assert.equal(scarTemplate.split(DATA_MARK).length, 2, `${config.scar.template}: one ${DATA_MARK.trim()} line`);
assert(!scarTemplate.includes('\r'), `${config.scar.template}: LF line endings`);
const importLine = `import("${path.basename(config.scar.module)}")`;
assert(scarutil.imports(importLine), `config/scarutil.json lacks ${importLine}`);

// --- The AI's weapon purchases (section 8): the module and Hedgefire's copies of the stock AI scripts --
const LEVELS = ['easy', 'standard', 'hard', 'hardest'];
for (const level of LEVELS) for (const key of ['weight', 'reserve', 'interval']) {
  assert(Number.isFinite(config.ai.levels[level]?.[key]) && config.ai.levels[level][key] > 0, `config ai.levels.${level}.${key}`);
  assert(Number.isFinite(config.ai.heavy?.levels?.[level]?.[key]) && config.ai.heavy.levels[level][key] >= 0, `config ai.heavy.levels.${level}.${key}`);
}
assert(typeof config.ai.heavy?.budget === 'string', 'config ai.heavy.budget: the heavy weapons budget name');
for (const weapon of [...config.weapons, ...config.teams]) assert(Number.isFinite(config.ai.preference[weapon.id]), `config ai.preference lacks ${weapon.id}`);
assert(Number.isFinite(config.ai.anti_tank_wait) && config.ai.anti_tank_wait > 0, 'config ai.anti_tank_wait');
assert(Number.isFinite(config.ai.heavy.saving_weight) && config.ai.heavy.saving_weight > 0, 'config ai.heavy.saving_weight');
// How the AI module groups the pages (config pages[].ai_kind): anti-tank weapons and infantry weapons
// (the rifles and machine gun pages); the teams are kind heavy, which the team budget buys.
const AI_KINDS = ['anti_tank', 'infantry'];
for (const page of PAGES) assert(AI_KINDS.includes(config.pages[page].ai_kind), `config pages.${page}.ai_kind: one of ${AI_KINDS.join(', ')}`);
const aiData = [
  `\tbudget = "${config.ai.budget}",`,
  `\tgroup = ${config.ai.group},`,
  `\tpriority = ${config.ai.priority},`,
  `\tanti_tank_wait = ${config.ai.anti_tank_wait},`,
  '\t-- Per difficulty: budget weight, munitions kept after a price, seconds between two requests.',
  '\tlevels = {',
  ...LEVELS.map(level => `\t\t${level} = {weight = ${config.ai.levels[level].weight}, reserve = ${config.ai.levels[level].reserve}, interval = ${config.ai.levels[level].interval}},`),
  '\t},',
  '\t-- The heavy weapons budget (manpower, beside the stock unit budget): its name, its weight while it',
  '\t-- saves for a team, and per difficulty its weight, the manpower kept after a price and the seconds',
  '\t-- between two requests.',
  `\theavy_budget = "${config.ai.heavy.budget}",`,
  `\theavy_saving_weight = ${config.ai.heavy.saving_weight},`,
  '\theavy_levels = {',
  ...LEVELS.map(level => `\t\t${level} = {weight = ${config.ai.heavy.levels[level].weight}, reserve = ${config.ai.heavy.levels[level].reserve}, interval = ${config.ai.heavy.levels[level].interval}},`),
  '\t},',
  '\t-- Per army: the stand-ins its shops make and the teams its production buildings make (kind heavy, an',
  '\t-- anti-tank gun marked), and the squads its weapons are handed to.',
  '\tarmies = {',
  ...config.shops.map(shop => [
    `\t\t${shop.army} = {`,
    '\t\t\tweapons = {',
    ...layer.weaponsOf(shop).map(w => `\t\t\t\t{id = "${w.id}", kind = "${config.pages[w.page].ai_kind}", preference = ${config.ai.preference[w.id]}, ` +
      `path = "${luaPath(layer.madeSquad(shop, w))}"},`),
    ...teams.filter(team => team.army === shop.army).map(team => `\t\t\t\t{id = "${team.id}", kind = "heavy", preference = ${config.ai.preference[team.id]}, ` +
      `path = "${luaPath(team.squad)}"${antiTank(team) ? ', anti_tank = true' : ''}},`),
    '\t\t\t},',
    `\t\t\treceivers = {${[...config.ai.receivers[shop.army].first, ...config.ai.receivers[shop.army].second].map(squad => `"${luaPath(squad)}"`).join(', ')}},`,
    '\t\t},',
  ].join('\n')),
  '\t},',
].join('\n') + '\n';
const aiTemplate = fs.readFileSync(path.join(lib.kit, config.ai.template), 'latin1');
assert.equal(aiTemplate.split(DATA_MARK).length, 2, `${config.ai.template}: one ${DATA_MARK.trim()} line`);
assert(!aiTemplate.includes('\r'), `${config.ai.template}: LF line endings`);
const aiImport = `import( '${path.basename(config.ai.module)}' )`;
assert(aiScripts.imports(aiImport), `config/ai-scripts.json lacks ${aiImport}`);
const dataFiles = [{relative: config.scar.module, text: scarTemplate.replace(DATA_MARK, scarData)}, {relative: scarutil.path, text: scarutil.build()},
  {relative: config.ai.module, text: aiTemplate.replace(DATA_MARK, aiData)}, ...aiScripts.build()];
const dataPath = relative => path.join(lib.places.source, 'Hedgefire', relative);

// --- Write or verify ---------------------------------------------------------------------------------
const files = [...markFiles, ...buttonFiles, ...groundFiles, ...standinFiles, ...shopFiles];
const otherReports = ['garrison-repair-verification.json', 'base-reinforcement-verification.json', 'squad-weapons-verification.json']
  .map(file => path.join(lib.kit, 'reports', file)).filter(file => fs.existsSync(file)).map(file => JSON.parse(fs.readFileSync(file, 'utf8')));
const knownData = new Set([...otherReports.flatMap(r => r.data_files ?? []), ...(previousReport?.data_files ?? [])].map(item => `${item.file}|${item.sha256}`));
if (write) {
  for (const file of files) {
    const filename = path.join(lib.source, file.relative);
    const earlier = fs.existsSync(filename) && lib.sha(fs.readFileSync(filename)) === previousFiles.get(file.relative) ? [fs.readFileSync(filename)] : [];
    lib.writeSource(file.relative, file.candidate, earlier);
  }
  const planned = new Set(files.map(file => file.relative));
  for (const [relative, sha] of previousFiles) {
    const filename = path.join(lib.source, relative);
    if (planned.has(relative) || !fs.existsSync(filename) || lib.sha(fs.readFileSync(filename)) !== sha) continue;
    fs.unlinkSync(filename);
  }
  localization.writeFeatureStrings('weapon-production', texts, previousReport?.strings ? [previousReport.strings] : []);
  for (const {relative, text} of dataFiles) {
    const filename = dataPath(relative);
    if (fs.existsSync(filename)) {
      const current = fs.readFileSync(filename);
      assert(current.toString('latin1') === text || knownData.has(`${relative}|${lib.sha(current)}`), `Review independently modified ${relative}`);
    }
    fs.mkdirSync(path.dirname(filename), {recursive: true});
    fs.writeFileSync(filename, text, 'latin1');
  }
}

const failures = [];
const verify = (ok, message) => { if (!ok) failures.push(message); };
for (const file of files) {
  const filename = path.join(lib.source, file.relative);
  verify(fs.existsSync(filename) && fs.readFileSync(filename).equals(file.candidate), `Source differs from the plan: ${file.relative}`);
}
// Every layer file in the mod source carries the layer, whoever wrote it.
for (const relative of layerFiles) {
  const filename = path.join(lib.source, relative);
  if (!fs.existsSync(filename)) { failures.push(`${relative}: not in the mod source`); continue; }
  const current = lib.parse(fs.readFileSync(filename)).gameData;
  const again = layer.strip(current);
  layer.apply(relative, again);
  verify(JSON.stringify(lib.canonical(again)) === JSON.stringify(lib.canonical(current)), `${relative} lacks the weapon production layer: rebuild the feature that writes it`);
}
// Every stand-in carries exactly its page's unlock, reason usage, read back from the mod source.
for (const shop of config.shops) for (const weapon of layer.weaponsOf(shop)) {
  const relative = layer.madeSquad(shop, weapon);
  const filename = path.join(lib.source, relative);
  if (!fs.existsSync(filename)) continue;
  const squadData = lib.parse(fs.readFileSync(filename)).gameData;
  const table = lib.fieldAt(squadData, ['squad_requirement_ext', 'requirement_table']).value;
  const found = tables(table).map(entry => entry.value).filter(node => describeNode(node) !== null);
  const has = found.map(describeNode).sort();
  verify(JSON.stringify(has) === JSON.stringify(wantedUnlocks(shop, weapon.page)) && found.every(node => get(node, 'reason') === 'usage'),
    `${relative} lacks its unlock: has [${has.join('; ')}], wants [${wantedUnlocks(shop, weapon.page).join('; ')}]`);
}
// Every team carries exactly the layer's team requirements (its building in supply, the building's own
// requirement, both unlock steps) and stands in its cell, not in a build menu, read back from the mod
// source (scripts/build-blitzkrieg-weapons.js writes it).
for (const team of teams) {
  const filename = path.join(lib.source, team.squad);
  if (!fs.existsSync(filename)) { failures.push(`${team.squad}: not in the mod source; run scripts/build-blitzkrieg-weapons.js --write`); continue; }
  // (What a forward headquarters asks beside them is scripts/lib/forward-hqs.js's.)
  const squadData = forwardHqs.without(team.squad, lib.parse(fs.readFileSync(filename)).gameData);
  const ui = get(squadData, 'squad_ui_ext');
  verify(get(ui, 'ui_group_position') === team.cell && get(ui, 'use_production_build_menu') === false, `${team.squad}: its button is not in cell ${team.cell}`);
  const table = lib.fieldAt(squadData, ['squad_requirement_ext', 'requirement_table']).value;
  const has = tables(table).map(entry => entry.value).filter(node => node.reference !== 'requirements\\required_none.lua').map(node => JSON.stringify(lib.canonical(node))).sort();
  const wanted = layer.teamNodes(team).map(node => JSON.stringify(lib.canonical(node))).sort();
  verify(JSON.stringify(has) === JSON.stringify(wanted), `${team.squad}: its requirements are not the team's (${has.length} found, ${wanted.length} wanted)`);
}
try { localization.checkFeatureStrings('weapon-production', texts); } catch (error) { failures.push(error.message); }
for (const {relative, text} of dataFiles) {
  verify(fs.existsSync(dataPath(relative)) && fs.readFileSync(dataPath(relative), 'latin1') === text, `${relative} differs from the plan`);
}
const iconFile = (root, icon) => path.join(lib.kit, root, `${icon.replaceAll('\\', '/')}.rgt`);
for (const shop of config.shops) for (const page of PAGES) {
  const icon = enterIcon(shop.list, page);
  verify(fs.existsSync(iconFile('mod/Hedgefire/Data/art/ui/ingame', icon)), `${icon}: run scripts/export-weapon-icons.py`);
}
// The stock back icon (icons.back_icon) is checked against WW2Art.sga by scripts/export-weapon-icons.py.
for (const weapon of items.filter(w => w.master)) {
  verify(fs.existsSync(path.join(lib.places.source, 'Hedgefire/Data/art/ui/ingame', `${weapon.icon.replaceAll('\\', '/')}.rgt`)), `${weapon.icon}: run scripts/export-weapon-icons.py`);
}

if (write && !failures.length) {
  const report = {
    ok: true, design: 'docs/weapon-production.md', base: 'Original Tales of Valor 2.602',
    shops: config.shops.map(shop => ({army: shop.army, buildings: shop.buildings, cells: shop.cells,
      weapons: layer.weaponsOf(shop).map(w => `${w.page} ${w.cell}: ${w.id}`),
      written_here: shop.buildings.filter(b => shopFiles.some(file => file.relative === b))})),
    team_buildings: Object.entries(config.team_buildings).map(([key, building]) => ({building: key, entities: building.entities,
      teams: teams.filter(team => team.building === key).map(team => `${team.cell}: ${team.id}`),
      written_here: building.entities.filter(b => shopFiles.some(file => file.relative === b))})),
    unlocks: config.shops.map(shop => ({army: shop.army, ...Object.fromEntries(PAGES.map(page => [page, wantedUnlocks(shop, page)]))})),
    weapons: items.map(w => ({id: w.id, manpower: w.manpower ?? 0, munition: w.munition, seconds: w.seconds,
      ground: layer.groundRelative(w), gives: pickupRelative(w), icon: iconOf(w)})),
    teams: teams.map(team => ({id: team.id, army: team.army, building: team.building, cell: team.cell, squad: team.squad,
      anti_tank: antiTank(team), ...teamCosts.get(team.id)})),
    // The squad-panel icon of every item a sold weapon gives; scripts/export-weapon-icons.py checks
    // that each exists in what the game mounts for skirmish (config mounted_archives) or in the mod.
    item_icons: [...new Set(items.flatMap(w => w.items))].map(item => ({item,
      icon: get(get(lib.field(sourceOrVanilla(item), 'slot_item_bag').value, 'ui_info'), 'icon_name')})),
    own_buttons: layerFiles.filter(relative => layer.ownerOf(relative)).map(relative => ({file: relative,
      written_by: shopFiles.some(file => file.relative === relative) ? 'build-weapon-production.js' : 'another build (it applies scripts/lib/weapon-production.js)'})),
    scar: {module: config.scar.module, import: importLine, interval: config.scar.interval, front_margin: config.scar.front_margin, edge_inset: config.scar.edge_inset},
    ai: {module: config.ai.module, copies: aiScripts.config.files.map(file => file.path), levels: config.ai.levels, receivers: config.ai.receivers},
    files: files.map(({relative, candidate}) => ({file: relative, sha256: lib.sha(candidate)})),
    data_files: dataFiles.map(({relative, text}) => ({file: relative, sha256: lib.sha(Buffer.from(text, 'latin1'))})),
    strings: localization.featureEntries('weapon-production'),
    runtime_tests: ['python scripts/run-runtime-test.py weapon_production_pages --race <race>',
      'python scripts/run-runtime-test.py weapon_production_delivery --race <race>',
      'python scripts/run-runtime-test.py weapon_production_sound --race <race> --enemy-race <opponent> --speed 1 --timeout 1200',
      'python scripts/run-runtime-test.py --lan plain --weapon-delivery',
      'python scripts/run-runtime-test.py weapon_production_ui --race <race> --speed 1 --timeout 900 (buttons pressed by posted clicks)',
      'python scripts/run-runtime-test.py ai_weapon_production --race <race> --enemy-race <race> --timeout 1200',
      'python scripts/run-runtime-test.py weapon_production_locks --race <race> --speed 1 --timeout 1500 (posted clicks)',
      'python scripts/run-runtime-test.py weapon_production_ai_delivery --race allies --enemy-race <race>',
      'python scripts/run-runtime-test.py probe_held_weapons --race <race> --timeout 600 (captures read by eye)'],
  };
  fs.writeFileSync(reportPath, JSON.stringify(report, null, 2) + '\n');
}
// A write that fails verification has still written its files: they are recorded as this build's, so
// that the next run knows them (the US and Panzer Elite shops were taken for another build's after such
// a run on 2026-12-06, and the next run left them without its layer). Files that match the plan on disk
// are recorded; any other keeps its earlier record.
if (write && failures.length) {
  const records = new Map(previousFiles);
  for (const {relative, candidate} of files) {
    const filename = path.join(lib.source, relative);
    if (fs.existsSync(filename) && fs.readFileSync(filename).equals(candidate)) records.set(relative, lib.sha(candidate));
  }
  fs.writeFileSync(reportPath, JSON.stringify({...(previousReport ?? {}), files: [...records].map(([file, sha256]) => ({file, sha256}))}, null, 2) + '\n');
}
if (failures.length) {
  console.error(failures.map(failure => `FAIL ${failure}`).join('\n'));
  process.exit(1);
}
console.log(JSON.stringify({ok: true, mode: write ? 'source written' : 'source verified', marks: markFiles.length,
  buttons: buttonFiles.length, grounds: groundFiles.length, standins: standinFiles.length / 2,
  layer_files: {total: layerFiles.length, written_here: shopFiles.map(file => file.relative)}, data_files: dataFiles.length}, null, 2));
