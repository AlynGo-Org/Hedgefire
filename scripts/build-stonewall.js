'use strict';
// The Stonewall mode's data (docs/stonewall.md; settings: config/stonewall.json): what the two headquarters sell and open.
//
//   node scripts/build-stonewall.js --write   write the attribute files, the strings, the icons, the script's tables and the report
//   node scripts/build-stonewall.js --check   verify the mod source holds them as they would be written now
//
// Written:
// - two headquarters (sides.*.headquarters.file): the stock Stonewall buildings of the Operations archive, which carry the engine's eleven
//   unit pages (spawner_ext.squad_table_submenu_01 to 11, texts in squad_table_submenu_ui_01 to 11). Eight pages of nine units in two menus, and
//   the two menus' own buttons (scripts/build-command-card.py shows only those on the first page);
// - the units: copies of the squads of the mod as their builds wrote them (every layer on them), each with its cell on its page and one
//   condition, its unlock (sbps/races/<army>/<kind>/hedgefire_sw_<squad>.rgd). A unit's own limit on how many a player owns stays;
// - the upgrades of the first page, each with steps: the unlocks, the capacity, the arsenal, the supply line, the drill school and the field
//   services, and the roles (upgrade/hedgefire_sw_*.rgd), from the stock mode's own upgrades;
// - the auras of the headquarters' field services (abilities/hedgefire_sw_hq_*.rgd), from the stock mode's own;
// - the researches that name the squads they are for, once more for the copies (upgrade/hedgefire_sw_<army>_<research>.rgd);
// - the buttons that call the script (abilities/hedgefire_sw_<button>_<seat>.rgd): the engine's scar_function_call names a function and tells
//   it nothing, so that every seat has its own button;
// - the town's four special buildings: the mod's own houses (hit points and all) with one conversion, no units, and the stock mode's auras;
// - the levels of the units (scripts/lib/stonewall-levels.js): the copies' ranks, the upgrades a unit's points are spent on, and the gifts past the ranks;
// - Data/scar/hedgefire_stonewall_data.scar: the tables the script reads (scripts by hand: Data/scar/hedgefire_stonewall*.scar);
// - Ops/Data/ai/: the three stock AI files that Hedgefire replaces, for the Operations module (mod/HedgefireOps.module names the folder), in
//   which Hedgefire's do not load and leave the stock maps black (docs/stonewall.md, "The Operations module").
//
// It runs after every build that writes a squad copied, and before those that list the squads of the mod (crew flight, smart retreat, game options).
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./lib/rgd-edit');
const localization = require('./lib/localization');
const unitVoices = require('./lib/unit-voices');
const {SgaArchive} = require(path.join(lib.places.tools, 'rgd-suite/bundled/rgd-tools/dist/sga'));

const args = process.argv.slice(2);
assert(args.length === 1 && ['--write', '--check'].includes(args[0]), 'Use --write or --check');
const write = args[0] === '--write';
const config = lib.readConfig('stonewall.json');
const REPORT = path.join(lib.kit, 'reports/stonewall-verification.json');
const previous = fs.existsSync(REPORT) ? JSON.parse(fs.readFileSync(REPORT, 'utf8')) : null;
const earlier = new Map((previous?.files ?? []).map(item => [item.file, item.sha256]));
const MOD = path.join(lib.places.source, 'Hedgefire');
const FEATURE = 'stonewall';
const OVERLAY = 0x87A3807A; // the overlay icon of a ui_info, which only the Operations files carry

const get = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const at = (table, route) => route.split('.').reduce((value, name) => get(value, name), table);
const toFileKey = reference => reference.replaceAll('\\', '/').toLowerCase();
const toRef = relative => relative.replace(/\.rgd$/, '.lua').replaceAll('/', '\\');
const pad = number => String(number).padStart(2, '0');
const NONE = 'requirements\\required_none.lua';
const numbered = (table, name) => table.entries.filter(entry => new RegExp(`^${name}_\\d+$`).test(entry.name)).sort((a, b) => Number(a.name.replace(/\D/g, '')) - Number(b.name.replace(/\D/g, '')));

// --- Sources ---------------------------------------------------------------------------------------------------
const archive = name => { const sga = new SgaArchive(path.join(lib.places.game, name)); const files = new Map(sga.listFiles().map(file => [file.path.replaceAll('\\', '/').toLowerCase(), file.path])); return relative => { const file = files.get(relative.toLowerCase()); assert(file, `${name}: no ${relative}`); return sga.extractFile(file); }; };
const operations = archive('CoH/OPS/Archives/OPSAttribArchive.sga');
const stockData = archive('WW2/Archives/WW2Data.sga');
const fromOperations = relative => operations('data/attrib/' + relative);
const fromMod = relative => { const own = path.join(lib.source, relative); return fs.readFileSync(fs.existsSync(own) ? own : path.join(lib.vanilla, relative)); };

// --- Strings ---------------------------------------------------------------------------------------------------
// One list in a fixed order; an id is asked for by its text, so that a text used twice is written once. A string the script names has
// an even id: Lua's numbers are 32-bit floats in this engine, and an odd id above 2^24 becomes its even neighbour (2026-12-26: "Supplies
// are dropped" for "The Bank is yours").
const strings = [];
const text = value => { let index = strings.indexOf(value); if (index < 0) { index = strings.length; strings.push(value); } return localization.firstId(FEATURE) + index; };
// Strings of the script stand first, each with a name of its own (texts.* in the script's tables).
const scriptTexts = {};
for (const [name, value] of Object.entries(lib.readConfig('stonewall-texts.json').texts)) {
  scriptTexts[name] = localization.firstId(FEATURE) + strings.length;
  strings.push(value, null);
}
const names = new Map([...localization.readEntries()]);
for (const file of ['CoH/Engine/Locale/English/RelicCOH.English.ucs', 'WW2/Locale/English/RelicCOH.English.ucs'].map(name => path.join(lib.places.game, name))) {
  if (!fs.existsSync(file)) continue;
  for (const line of fs.readFileSync(file).subarray(2).toString('utf16le').split(/\r?\n/)) { const match = /^(\d+)\t(.*)$/.exec(line); if (match && !names.has(Number(match[1]))) names.set(Number(match[1]), match[2]); }
}
// A squad's name is a string id or, in a few files, the word itself.
const nameOf = value => names.get(Number(value)) ?? (Number.isNaN(Number(value)) ? value : undefined);
const short = name => name.replace(/\s*\((?:Sd|Sd\.).*$/, '').replace(/^Research: /, '').replace(/\s+/g, ' ').trim();

// --- Nodes ----------------------------------------------------------------------------------------------------
function playerUpgrade(relative, present, reason) {
  const node = lib.instance('requirements\\required_player_upgrade.lua');
  lib.setField(node, 'upgrade_name', toRef(relative));
  lib.setField(node, 'is_present', present);
  lib.setField(node, 'reason', reason);
  return node;
}
function either(nodes, reason) {
  if (nodes.length === 1) return nodes[0];
  const both = lib.instance('requirements\\required_binary_expr.lua');
  lib.setField(both, 'operation', 'or');
  lib.setField(both, 'reason', reason);
  lib.replaceNode(lib.field(both, 'requirement_table_1').value, 'required_1', nodes[0]);
  lib.replaceNode(lib.field(both, 'requirement_table_2').value, 'required_1', either(nodes.slice(1), reason));
  return both;
}
function ask(table, nodes, relative) {
  const slots = numbered(table, 'required');
  assert(nodes.length <= slots.length, `${relative}: ${nodes.length} conditions for ${slots.length} slots`);
  slots.forEach((entry, i) => { entry.value = nodes[i] ?? lib.instance(NONE); });
}
const icons = new Set(); // the mode's own pictures that are asked for
function describe(info, {title, help, extra, icon}, idOf = text) {
  lib.setField(info, 'screen_name', title ? idOf(title) : 0);
  lib.setField(info, 'help_text', help ? idOf(help) : 0);
  lib.setField(info, 'extra_text', extra ? idOf(extra) : 0);
  if (icon !== undefined) { lib.setField(info, 'icon_name', icon.replaceAll('/', '\\')); if (icon.startsWith('stonewall/')) icons.add(icon); }
  const layer = info.entries.find(entry => entry.hash === OVERLAY);
  if (layer) layer.value = '';
}

const files = new Map(); // relative -> bytes
const put = (relative, original, data) => { assert(!files.has(relative), `${relative}: written twice`); files.set(relative, data ? lib.rebuild(original, data) : original); };

// --- The units ------------------------------------------------------------------------------------------------
const upgradeFile = (side, line, step) => `upgrade/hedgefire_sw_${side}_${line}_${step}.rgd`;
const roleFile = (side, role) => `upgrade/hedgefire_sw_${side}_role_${role}.rgd`;
const copyFile = squad => { const parts = squad.split('/'); return `sbps/races/${parts.slice(0, -1).join('/')}/hedgefire_sw_${parts.at(-1)}.rgd`; };
const LIMITS = /^requirements\\(required_cap|required_squad|required_unary_expr)\.lua$/;
const CREW = /(^|_)(crew|gunner|weapon_crew|loader)|mortar_gunner|machine_gun_crew|machine_gunner|commando_mg$|panzer_grenadier_mg$|mortar_(ranger|officer|assault_ranger|bar_ranger)$/;
const CREW_PRICE = 5;
const marks = lib.readConfig('stonewall-icons.json').marks.units;
const tables = {};
const levels = require('./lib/stonewall-levels')({put, describe, fromMod, nameOf});
levels.writeUpgrades();

// A voice code of a unit may name its army with a third letter (Hedgefire's engine module, docs/unit-voices.md): the units of the side's other army get it, so
// that a Commando speaks British English and a Panzer Elite grenadier with his own army's voice, whichever headquarters sells them.
const knownVoices = unitVoices.lists();
function voiceOf(ui, squad, own) {
  const army = squad.split('/')[0];
  let named = 0;
  for (const key of ['speaker_specific', 'speaker_generic']) for (const entry of get(ui, key).entries.filter(item => /^code_\d$/.test(item.name) && item.value)) {
    const code = entry.value.toLowerCase().slice(0, 2);
    assert.equal(entry.value.length, 2, `${squad}: the voice code ${entry.value} already has a third letter`);
    const speaks = unitVoices.speaks(knownVoices, army, code);
    assert(speaks, `${squad}: no army of its side has the voice ${entry.value}`);
    if (speaks !== own) { entry.value += unitVoices.LETTERS[speaks]; named++; }
  }
  return named;
}

assert.deepEqual(config.menus.flatMap(menu => menu.pages), config.pages.map(page => page.id), 'the pages stand in the order of the menus');
for (const [side, spec] of Object.entries(config.sides)) {
  const units = [];
  const added = new Map(); // entity -> {manpower, fuel, munition} added to its own price
  const report = [];
  for (const page of config.pages) {
    const list = spec.units[page.id];
    assert(list.length > 0 && list.length <= config.cells.length, `${side} ${page.id}: ${list.length} units for ${config.cells.length} cells`);
    list.forEach(([squad, unlock, manpower, fuel], index) => {
      const origin = `sbps/races/${squad}.rgd`;
      const original = fromMod(origin);
      const data = structuredClone(lib.parse(original).gameData);
      const relative = copyFile(squad);
      lib.setField(lib.field(data, 'squad_ui_ext').value, 'ui_group_position', index + 1);
      voiceOf(lib.field(data, 'squad_ui_ext').value, squad, spec.race);
      if (marks[squad]) { const icon = `stonewall/unit_${squad.split('/').at(-1)}`; icons.add(icon); lib.setField(lib.field(data, 'squad_ui_ext').value, 'icon_name', icon.replaceAll('/', '\\')); } // two units of a page had one picture
      const requirements = lib.fieldAt(data, ['squad_requirement_ext', 'requirement_table']).value;
      // The limits a unit has of its own: how many a player may own. The rest asks for buildings, phases and companies.
      const limits = numbered(requirements, 'required').map(entry => entry.value).filter(node => LIMITS.test(node.reference ?? '') && at(node, 'requirement_table') === undefined);
      for (const node of limits) if (/required_squad\.lua$/.test(node.reference)) for (const entry of node.entries) if (typeof entry.value === 'string' && /^sbps\\/i.test(entry.value) && entry.value.toLowerCase() === toRef(origin).toLowerCase()) entry.value = toRef(relative);
      const [line, step] = unlock ? unlock.split(':') : [];
      if (unlock) assert(config.lines[line]?.prices[step - 1] !== undefined, `${squad}: no unlock ${unlock}`);
      ask(requirements, [...(unlock ? [playerUpgrade(upgradeFile(side, line, step), true, 'usage')] : []), ...limits.filter(node => !/required_unary/.test(node.reference))], relative);
      const gifts = levels.prepare(data, squad); // what its ranks give, in words
      put(relative, original, data);
      // Its price: what each soldier and vehicle of it costs more or less in this mode.
      const loadout = (get(at(data, 'squad_loadout_ext.unit_list'), 'unit_01') ? at(data, 'squad_loadout_ext.unit_list').entries : []).map(entry => ({type: at(entry.value, 'type.type'), number: get(entry.value, 'num')})).filter(entry => entry.type && entry.number);
      assert(loadout.length, `${squad}: no soldiers`);
      const paying = new Set(); // an entity without a cost of its own (the 60 mm mortar beside its gunners) cannot be given one: the others carry the price
      const members = loadout.map(({type, number}) => { const entity = lib.parse(fromMod(type.replaceAll('\\', '/').replace(/\.lua$/i, '.rgd').toLowerCase())).gameData; const cost = at(entity, 'cost_ext.time_cost.cost'); if (cost) paying.add(type.replaceAll('\\', '/').toLowerCase()); return {type: type.replaceAll('\\', '/').toLowerCase(), number, manpower: get(cost, 'manpower') ?? 0, fuel: get(cost, 'fuel') ?? 0, munition: get(cost, 'munition') ?? 0, population: at(entity, 'population_ext.personnel_pop') ?? 0, crew: CREW.test(type.replace(/\.lua$/i, '').split('\\').pop()) && loadout.length > 1}; });
      const wanted = new Map();
      const settled = members.filter(member => added.has(member.type));
      const open = members.filter(member => !added.has(member.type) && paying.has(member.type));
      let left = manpower - settled.reduce((sum, member) => sum + member.number * (member.manpower + added.get(member.type).manpower), 0);
      let leftFuel = fuel - settled.reduce((sum, member) => sum + member.number * (member.fuel + added.get(member.type).fuel), 0);
      const crews = open.filter(member => member.crew);
      const others = open.filter(member => !member.crew);
      if (others.length) for (const member of crews) { wanted.set(member.type, CREW_PRICE); left -= member.number * CREW_PRICE; }
      const share = others.length ? others : crews;
      const heads = share.reduce((sum, member) => sum + member.number, 0);
      for (const member of share) wanted.set(member.type, Math.ceil(left / heads * 1000 - 1e-6) / 1000); // up, so that the panel's whole number is the price
      for (const member of open) added.set(member.type, {manpower: wanted.get(member.type) - member.manpower, fuel: (share.includes(member) ? leftFuel / heads : 0) - member.fuel, munition: -member.munition});
      const payers = members.filter(member => paying.has(member.type));
      const price = payers.reduce((sum, member) => sum + member.number * (member.manpower + added.get(member.type).manpower), 0);
      const priceFuel = payers.reduce((sum, member) => sum + member.number * (member.fuel + added.get(member.type).fuel), 0);
      assert(payers.length, `${squad}: nothing of it has a price`);
      assert(wanted.size === 0 || [...wanted.values()].every(value => value > 0), `${squad}: a price below zero`);
      const population = members.reduce((sum, member) => sum + member.number * member.population, 0);
      const kind = squad.split('/')[1];
      units.push({id: squad.split('/').at(-1), squad: relative, origin, page: page.id, cell: index + 1, line: line ?? null, step: step ? Number(step) : 0, manpower: Math.round(price * 100) / 100, fuel: Math.round(priceFuel * 100) / 100, population, kind, gifts, members: members.map(member => [member.type, member.number]), name: short(nameOf(at(data, 'squad_ui_ext.screen_name')) ?? squad.split('/').at(-1))});
      if (Math.abs(price - manpower) > 0.01 || Math.abs(priceFuel - fuel) > 0.01) report.push(`${squad}: ${price}/${priceFuel} for ${manpower}/${fuel} (a soldier shared with a unit above)`);
    });
  }
  tables[side] = {units, added, report};
}

// --- The upkeep a unit brings itself ------------------------------------------------------------------------------------
// The Tiger Ace lowers his owner's income by 100 manpower a minute (income_manpower_player_modifier in his own file), meant for the normal game's income:
// here it took all of it (stonewall_units, run 20261226T061234Z: "+0"). The mode has no upkeep, so the script gives it back while he lives.
for (const {units} of Object.values(tables)) for (const unit of units) {
  let income = 0;
  const add = (node, number) => { if (/^modifiers\\income_manpower_player_modifier\.lua$/.test(node?.reference ?? '') && get(node, 'usage_type') === 'addition') income += number * get(node, 'value'); for (const entry of node?.entries ?? []) if (entry.value?.entries) add(entry.value, number); };
  for (const {value} of at(lib.parse(fromMod(unit.origin)).gameData, 'squad_loadout_ext.unit_list').entries) {
    const type = at(value, 'type.type');
    if (type) add(lib.parse(fromMod(type.replaceAll('\\', '/').replace(/\.lua$/i, '.rgd').toLowerCase())).gameData, get(value, 'num'));
  }
  unit.income = Math.round(income * 10000) / 10000;
}

// --- The researches that go by the kind of squad -----------------------------------------------------------------------
// The Wehrmacht's veterancy, the Riflemen's BAR, the Rangers' rockets, the Panzer Elite's sergeants and repairs name the squads they are for (a filter's
// squad_type). Those are the normal game's, so that they passed over the mode's copies: a Volksgrenadier squad had 300 hit points where the normal one had 360
// (stonewall_units, run 20261226T060131Z). Each such research has a copy for the mode's squads, completed right after it; the original stays, for what asks for
// it and for the squads that are no copies (the special buildings', the rewards').
const NO_UPGRADE_ACTION = 'action\\upgrade_action\\no_action.lua';
const twinFile = name => `upgrade/hedgefire_sw_${name.replaceAll('/', '_')}.rgd`;
const twins = new Map(); // side -> the researches that have a copy
const researchOf = spec => new Set([...spec.research, ...spec.arsenal.flatMap(step => step.research)]);
for (const [side, spec] of Object.entries(config.sides)) {
  const copies = new Map(tables[side].units.map(unit => [toRef(unit.origin).toLowerCase(), toRef(unit.squad)]));
  twins.set(side, new Set());
  for (const name of researchOf(spec)) {
    const original = fromMod(`upgrade/${name}.rgd`);
    const data = structuredClone(lib.parse(original).gameData);
    const actions = lib.fieldAt(data, ['upgrade_bag', 'actions']).value;
    let named = 0;
    for (const action of actions.entries.filter(entry => entry.value?.entries && entry.value.reference !== NO_UPGRADE_ACTION)) {
      const copy = copies.get(String(get(action.value, 'squad_type') ?? '').toLowerCase());
      if (copy) { lib.setField(action.value, 'squad_type', copy); named++; } else lib.replaceNode(actions, action.name, lib.instance(NO_UPGRADE_ACTION));
    }
    if (!named) continue;
    put(twinFile(name), original, data);
    twins.get(side).add(name);
  }
}
const researchFiles = (side, names) => names.flatMap(name => [`upgrade/${name}.lua`, ...(twins.get(side).has(name) ? [scarPath(twinFile(name))] : [])]);

// No research of the mode may bring a price below nothing: the panel then shows "??" (the M16's fuel, 2026-12-26).
for (const [side, spec] of Object.entries(config.sides)) {
  const cheaper = new Map();
  const walk = node => {
    const kind = /^modifiers\\cost_(manpower|fuel)_modifier\.lua$/.exec(node?.reference ?? '')?.[1];
    if (kind && get(node, 'usage_type') === 'addition') { const key = `${kind} ${toFileKey(get(node, 'target_type_name') ?? '')}`; cheaper.set(key, (cheaper.get(key) ?? 0) + get(node, 'value')); }
    for (const entry of node?.entries ?? []) if (entry.value?.entries) walk(entry.value);
  };
  for (const name of researchOf(spec)) walk(lib.parse(fromMod(`upgrade/${name}.rgd`)).gameData);
  for (const [type, change] of tables[side].added) for (const kind of ['manpower', 'fuel']) {
    const less = cheaper.get(`${kind} ${type}`) ?? 0;
    const cost = at(lib.parse(fromMod(type.replace(/\.lua$/, '.rgd'))).gameData, `cost_ext.time_cost.cost.${kind}`) ?? 0;
    assert(cost + change[kind] + less >= -0.001, `${type}: its ${kind} falls to ${cost + change[kind] + less} with the mode's research`);
  }
}

const special = lib.readConfig('stonewall-texts.json').buildings;

// --- The upgrades of the first page ----------------------------------------------------------------------------
// Each has steps, bought one after the other in its cell: the four unlocks open units, the others are what the skirmish game's other buildings give (its
// supply yard, its armory) and what a headquarters under siege needs. The first step of each asks for a role.
const UPGRADE = 'upgrade/allied_soldier_unlock3.rgd';
const iconOf = (kind, side, name) => `stonewall/${kind}_${side}_${name}`; // scripts/export-stonewall-icons.py
function upgradeFrom(template, relative, {price, cell, info, requires, change}) {
  const original = fromOperations(template);
  const data = structuredClone(lib.parse(original).gameData);
  const bag = lib.field(data, 'upgrade_bag').value;
  describe(lib.field(bag, 'ui_info').value, info);
  lib.setField(lib.fieldAt(bag, ['time_cost', 'cost']).value, 'manpower', price);
  lib.setField(lib.field(bag, 'time_cost').value, 'time_seconds', price ? config.unlock_seconds : 1);
  lib.setField(bag, 'ui_group_position', cell);
  lib.setField(bag, 'owner_type', 'player');
  change?.(bag);
  ask(lib.field(bag, 'requirements').value, requires, relative);
  put(relative, original, data);
}
function laddersOf(side, spec) {
  const {supply, academy, field} = config.ladders;
  const {title, add} = config.capacity;
  return {
    capacity: config.capacity.prices.map((price, i, all) => ({price, title: `${title} ${i + 1}`, help: `Raises your population cap by ${add}.`, extra: `Step ${i + 1} of ${all.length}; with more players there are fewer steps for each`})),
    ...Object.fromEntries(Object.entries(config.lines).map(([line, settings]) => [line, settings.prices.map((price, i) => {
      const opened = tables[side].units.filter(unit => unit.line === line && unit.step === i + 1).map(unit => unit.name);
      assert(opened.length, `${side}: ${line} ${i + 1} opens nothing`);
      return {price, title: `${settings.title} ${i + 1}`, help: `Opens ${opened.join(', ')}.`};
    })])),
    arsenal: spec.arsenal.map(step => ({price: step.price, title: `Arsenal: ${step.title}`, help: step.help})),
    supply: supply.prices.map((price, i) => ({price, title: `${supply.title} ${i + 1}`, help: `Brings ${supply.income.manpower} manpower, ${supply.income.munition} munitions and ${supply.income.fuel} fuel more a minute.`})),
    academy: academy.prices.map((price, i) => ({price, title: `${academy.title} ${i + 1}`, help: `Units bought from now on begin at level ${1 + academy.levels * (i + 1)}.`})),
    field: field.prices.map((price, i) => ({price, title: `${field.title} ${i + 1}`, help: field.help[i]})),
  };
}
const ladders = Object.fromEntries(Object.entries(config.sides).map(([side, spec]) => [side, laddersOf(side, spec)]));
for (const side of Object.keys(config.sides)) {
  const roles = config.roles.list.map(role => roleFile(side, role.id));
  for (const [line, steps] of Object.entries(ladders[side])) steps.forEach(({price, title, help, extra}, index) => {
    const step = index + 1;
    upgradeFrom(line === 'capacity' ? 'upgrade/universal_popcap_upgrade2.rgd' : UPGRADE, upgradeFile(side, line, step), {price, cell: config.line_cells[line],
      info: {title, help, extra: extra ?? `Step ${step} of ${steps.length}`, icon: iconOf('up', side, `${line}_${step}`)},
      requires: [step > 1 ? playerUpgrade(upgradeFile(side, line, step - 1), true, 'usage_and_display') : either(roles.map(file => playerUpgrade(file, true, 'usage_and_display')), 'usage_and_display')],
      change: line === 'capacity' ? bag => lib.setField(lib.fieldAt(bag, ['actions', 'action_01', 'modifiers', 'modifier_01']).value, 'value', config.capacity.add) : undefined});
  });
  for (const role of config.roles.list) {
    upgradeFrom(UPGRADE, roleFile(side, role.id), {price: 0, cell: role.cell,
      info: {title: role.title, help: `${role.help} A player has one role; the upgrades appear once it is chosen.`, extra: 'Choose one role', icon: iconOf('role', side, role.id)},
      requires: config.roles.list.filter(other => other !== role).map(other => playerUpgrade(roleFile(side, other.id), false, 'usage_and_display'))});
  }
}

// The field services: the auras the stock mode gives its church and its garage, for the headquarters. The third step doubles their reach.
const AREA = /^action\\ability_action\\target\.lua$/;
function serviceAbilities(side) {
  const field = step => upgradeFile(side, 'field', step);
  const services = [
    ['medics', special.church.aura, 1, [playerUpgrade(field(1), true, 'usage'), playerUpgrade(field(3), false, 'usage')]],
    ['mechanics', special.garage.aura, 1, [playerUpgrade(field(2), true, 'usage'), playerUpgrade(field(3), false, 'usage')]],
    ['medics_wide', special.church.aura, 2, [playerUpgrade(field(3), true, 'usage')]],
    ['mechanics_wide', special.garage.aura, 2, [playerUpgrade(field(3), true, 'usage')]],
  ];
  return services.map(([name, stock, reach, requires]) => {
    const relative = `abilities/hedgefire_sw_${side}_hq_${name}.rgd`;
    const original = fromOperations(stock);
    const data = structuredClone(lib.parse(original).gameData);
    const bag = lib.field(data, 'ability_bag').value;
    ask(lib.field(bag, 'requirements').value, requires, relative);
    let areas = 0;
    (function walk(node) { for (const entry of node.entries) if (entry.value?.entries) { if (AREA.test(entry.value.reference ?? '')) { const area = lib.field(entry.value, 'area_info').value; lib.setField(area, 'radius', get(area, 'radius') * reach); areas++; } walk(entry.value); } })(lib.field(bag, 'action_list').value);
    assert.equal(areas, 1, `${stock}: ${areas} areas`);
    put(relative, original, data);
    return toRef(relative);
  });
}

// --- The headquarters ------------------------------------------------------------------------------------------
for (const [side, spec] of Object.entries(config.sides)) {
  const {file, stock, title, help} = spec.headquarters;
  const original = fromOperations(stock);
  const data = structuredClone(lib.parse(original).gameData);
  const spawner = lib.field(data, 'spawner_ext').value;
  const model = structuredClone(lib.field(spawner, 'squad_table_submenu_ui_01').value);
  const sheet = (number, id, {hotkey, ...text_}) => {
    const slots = numbered(lib.field(spawner, `squad_table_submenu_${pad(number)}`).value, 'squad');
    const list = tables[side].units.filter(unit => unit.page === id);
    assert(list.length <= slots.length, `${file}: ${list.length} units for ${slots.length} slots`);
    slots.forEach((entry, i) => { entry.value = list[i] ? toRef(list[i].squad) : ''; });
    const info = structuredClone(model);
    describe(info, text_);
    lib.setField(info, 'hotkey_name', hotkey ?? ''); // the stock mode's two keys, one for each menu
    lib.field(spawner, `squad_table_submenu_ui_${pad(number)}`).value = info;
  };
  config.menus.forEach((menu, m) => {
    menu.pages.forEach((id, p) => {
      const number = config.pages.findIndex(page => page.id === id);
      sheet(number + 1, id, {title: config.pages[number].title, help: config.pages[number].help, extra: `Page ${p + 1} of ${menu.pages.length}`, icon: iconOf('page', side, p + 1)});
    });
    const count = tables[side].units.filter(unit => menu.pages.includes(unit.page)).length;
    sheet(config.pages.length + m + 1, menu.pages[0], {title: menu.title, help: menu.help, extra: `${count} units on ${menu.pages.length} pages`, icon: iconOf('menu', side, menu.id), hotkey: menu.hotkey});
  });
  const upgrades = [...config.roles.list.map(role => roleFile(side, role.id)), ...Object.entries(ladders[side]).flatMap(([line, steps]) => steps.map((step, index) => upgradeFile(side, line, index + 1)))];
  const list = lib.fieldAt(data, ['upgrade_ext', 'standard_upgrades']).value;
  const slots = numbered(list, 'upgrade');
  slots.forEach((entry, i) => { entry.value = upgrades[i] ? toRef(upgrades[i]) : ''; });
  for (let i = slots.length; i < upgrades.length; i++) lib.addEntry(list, `upgrade_${pad(i + 1)}`, slots[0], toRef(upgrades[i])); // the file has 43 places, the engine reads on
  if (!get(data, 'ability_ext')) lib.addEntry(data, 'ability_ext', lib.field(data, 'upgrade_ext'), lib.instance('ebpextensions\\ability_ext.lua'));
  const abilities = numbered(lib.fieldAt(data, ['ability_ext', 'abilities']).value, 'ability');
  serviceAbilities(side).forEach((ability, i) => { assert.equal(abilities[i].value, '', `${file}: its ability ${i + 1} is ${abilities[i].value}`); abilities[i].value = ability; });
  // Squads retreat to a building of the type hq; the stock mode's has none and they run to the start place.
  const types = lib.fieldAt(data, ['type_ext', 'unit_type_list']).value;
  // The Operations model was a heavy motor pool. F5 would select it as a second building.
  const heavy = types.entries.find(entry => entry.value === 'motor_pool_heavy');
  assert(heavy, `${file}: missing the inherited motor pool type`);
  heavy.value = 'hq';
  const ui = lib.field(data, 'ui_ext').value;
  lib.setField(ui, 'screen_name', text(title));
  lib.setField(ui, 'help_text', text(help));
  put(file, original, data);
}

// --- The buttons that call the script ----------------------------------------------------------------------------
const buttons = lib.readConfig('stonewall-texts.json').buttons;
const SEATS = 4;
for (const [id, button] of Object.entries(buttons)) for (let seat = 1; seat <= SEATS; seat++) {
  const relative = `abilities/hedgefire_sw_${id}_${seat}.rgd`;
  const stock = lib.readVanilla('abilities/for_the_fatherland.rgd');
  const data = structuredClone(lib.parse(stock).gameData);
  const call = structuredClone(lib.parse(lib.readVanilla('abilities/sp/sp_tut_exitbutton_basic.rgd')).gameData);
  const bag = lib.field(data, 'ability_bag').value;
  // Its actions and conditions are the calling button's: one call, no condition.
  for (const name of ['action_list', 'requirements']) lib.field(bag, name).value = structuredClone(lib.field(lib.field(call, 'ability_bag').value, name).value);
  lib.setField(lib.fieldAt(bag, ['action_list', 'start_self_actions', 'action_01']).value, 'function_name', `HedgefireSW_Press_${id}_${seat}`);
  describe(lib.field(bag, 'ui_info').value, {title: button.title, help: button.help, icon: button.icon});
  // The source's own key and its line "Left-click icon to use For the Fatherland" stay behind.
  lib.setField(lib.field(bag, 'ui_info').value, 'hotkey_name', '');
  lib.setField(bag, 'ui_usage_txt', 0);
  lib.setField(bag, 'duration_time', 1);
  lib.setField(bag, 'recharge_time', button.recharge ?? 0);
  lib.setField(lib.field(bag, 'cost').value, 'munition', button.munition ?? 0);
  lib.setField(lib.field(bag, 'cost').value, 'manpower', button.manpower ?? 0);
  put(relative, stock, data);
}

// --- The town's special buildings ---------------------------------------------------------------------------------
const HOUSES = 'ebps/environment/art_ambient/buildings/normandy_urban/buildings';
for (const [id, building] of Object.entries(special)) {
  const house = `${HOUSES}/${building.house}/${building.house}.rgd`;
  const relative = `${HOUSES}/${building.house}/hedgefire_sw_${id}.rgd`;
  const original = fromMod(house);
  const data = structuredClone(lib.parse(original).gameData);
  lib.setField(lib.field(data, 'field_support_ext').value, 'production_style_id', 6); // the style no army fills: a converted one makes no units
  const upgrades = numbered(lib.fieldAt(data, ['upgrade_ext', 'standard_upgrades']).value, 'upgrade');
  assert(upgrades[0].value === 'upgrade\\convert_ambient_building.lua', `${house}: its first upgrade is ${upgrades[0].value}`);
  upgrades.forEach((entry, i) => { if (i > 0) entry.value = ''; });
  const abilities = numbered(lib.fieldAt(data, ['ability_ext', 'abilities']).value, 'ability');
  const kept = abilities.map(entry => entry.value).filter(value => value && !/building_submenue_fhq|fhq|airborne|medical_aura/.test(value));
  const aura = building.aura ? [`abilities\\hedgefire_sw_${id}_aura.lua`] : [];
  abilities.forEach((entry, i) => { entry.value = [...aura, ...kept][i] ?? ''; });
  if (building.aura) put(`abilities/hedgefire_sw_${id}_aura.rgd`, fromOperations(building.aura));
  const ui = lib.field(data, 'ui_ext').value;
  lib.setField(ui, 'screen_name', text(building.title));
  lib.setField(ui, 'help_text', text(building.help));
  put(relative, original, data);
}

// --- The script's tables -----------------------------------------------------------------------------------------
const lua = value => typeof value === 'string' ? JSON.stringify(value) : value === null || value === undefined ? 'nil' : Array.isArray(value) ? `{${value.map(lua).join(', ')}}` : typeof value === 'object' ? `{${Object.entries(value).filter(([, item]) => item !== null && item !== undefined).map(([key, item]) => `${/^[a-z_]\w*$/i.test(key) ? key : `[${JSON.stringify(key)}]`} = ${lua(item)}`).join(', ')}}` : String(value);
const scarPath = relative => relative.replace(/\.rgd$/, '.lua');
const round = value => Math.round(value * 10000) / 10000;
const ENGINEERS = /engineer|sapper|pioneer/;
const ARTILLERY = /mortar|howitzer|nebelwerfer|leig18|calliope|priest|wespe|panzerwerfer|stuka|scott|sherman105|m21_|sturmtiger/;
// A gun with a crew, on whatever page it stands: the anti-tank guns count as guns for both roles that speak of them.
const GUN = /^(?:m3_37mm_at_squad|m1_57mm_at_squad|m5_76mm_at_squad|m1a1_75mm_howitzer_squad|cw_towed_at_gun_squad|hedgefire_bk_cw_6_pounder|\d+mm_(?:pak|leig|nebelwerfer)\w*)$/;
const TEAM = /machine_gun|hmg|mortar/;
function classOf(unit) {
  const out = [];
  const gun = GUN.test(unit.id);
  if (unit.kind === 'soldiers' && ENGINEERS.test(unit.id)) out.push('engineers');
  if (gun || ARTILLERY.test(unit.id)) out.push('artillery');
  if (gun || (unit.kind === 'soldiers' && TEAM.test(unit.id))) out.push('support');
  else if (unit.kind === 'soldiers') out.push('infantry');
  else out.push('vehicles');
  return out;
}
// The order by which engineers mend a vehicle or a building outside, from the squad's own abilities; the plain one where it has several.
function repairOf(unit) {
  const names = (at(lib.parse(fromMod(unit.origin)).gameData, 'squad_ability_ext.abilities')?.entries ?? []).map(entry => String(entry.value).split('\\').pop());
  const orders = names.filter(name => /^repair_ability(_re|_combat_engineer|_armor_engi)?\.lua$/.test(name)).sort((one, other) => one.length - other.length);
  return orders.length ? `abilities/${orders[0]}` : null;
}
// What a unit is for in a defence: where a computer teammate posts it (Data/scar/hedgefire_stonewall_defence.scar).
const JOBS = [
  ['engineer', /^(engineer_infantry|engineer_repair|sapper_squad|pioneer_squad)$/], ['sniper', /sniper/], ['officer', /lieutenant|captain|officer|hauptsturmfuehrer|command_platoon|feldarzt/],
  ['mg', /machine_gun|_hmg_/], ['howitzer', /pack_howitzer|howitzer_squad|leig18|^\d+mm_nebelwerfer/], ['gun', /^m\d\w*_at_squad|towed_at_gun|6_pounder|^\d+mm_pak/],
  ['artillery', /calliope|priest|wespe|panzerwerfer|stuka|^m21_|sherman105|scott|sturmtiger|avre|mortar_halftrack/],
  ['mortar', /mortar/], ['hunter', /m10_|m18_|m36_|marder|jagd|hetzer|pak40_squad|firefly|t48|stug/],
  ['light', /jeep|carrier|halftrack|greyhound|^m20_|staghound|motorcycle|schwimm|armou?red_car|puma/],
];
// Infantry that can hurt a tank: beside tanks, tank hunters and guns all that counts against one.
const AGAINST_TANKS = /_at$|_at_squad$|anti_tank|piat|panzerabwehr|^ranger_team/;
const jobOf = unit => JOBS.find(([, pattern]) => pattern.test(unit.id))?.[0] ?? (unit.kind === 'soldiers' ? 'line' : 'tank');
const lines = ['-- Generated by scripts/build-stonewall.js from config/stonewall.json and config/stonewall-texts.json. Do not edit.', '-- The tables of the Stonewall mode (docs/stonewall.md): what the headquarters sell, the unlocks, the prices, the texts.', '', 'HedgefireSW_Data = {'];
lines.push(`\ttexts = ${lua(scriptTexts)},`);
lines.push(`\tcapacity = {prices = ${lua(config.capacity.prices)}, steps = ${lua(config.capacity.steps_by_players)}, start = ${lua(config.capacity.start_by_players)}, add = ${config.capacity.add}},`);
lines.push(`\tbuttons = ${lua(Object.fromEntries(Object.keys(buttons).map(id => [id, Array.from({length: SEATS}, (item, i) => `abilities/hedgefire_sw_${id}_${i + 1}.lua`)])))},`);
// What a role's tool costs and how long it rests, for the computer teammates, who press no button.
lines.push(`\ttools = ${lua(Object.fromEntries(Object.entries(buttons).filter(([id]) => id.startsWith('tool_')).map(([id, button]) => [id.slice(5), {munition: button.munition, recharge: button.recharge}])))},`);
lines.push(`\tbuildings = ${lua(Object.fromEntries(Object.entries(special).map(([id, building]) => [id, {file: `${HOUSES}/${building.house}/hedgefire_sw_${id}.lua`, title: scriptTexts[`building_${id}`]}])))},`);
lines.push('\t-- The levels of a unit (config/stonewall-levels.json): the curve, the points, the paths and the gifts.', `\tlevels = ${lua(levels.script())},`);
lines.push('\tsides = {');
for (const [side, spec] of Object.entries(config.sides)) {
  const {units, added} = tables[side];
  lines.push(`\t\t[${JSON.stringify(spec.race)}] = {`, `\t\t\tid = ${JSON.stringify(side)}, headquarters = ${JSON.stringify(scarPath(spec.headquarters.file))},`);
  lines.push('\t\t\t-- The upgrades with steps: prices, files, and what a step brings besides units.', `\t\t\tlines = {`);
  const brings = {arsenal: {research: spec.arsenal.map(step => researchFiles(side, step.research))}, supply: {income: config.ladders.supply.income}, academy: {levels: config.ladders.academy.levels}};
  for (const [line, steps] of Object.entries(ladders[side])) lines.push(`\t\t\t\t${line} = ${lua({prices: steps.map(step => step.price), files: steps.map((step, i) => scarPath(upgradeFile(side, line, i + 1))), ...brings[line]})},`);
  lines.push('\t\t\t},', `\t\t\tresearch = ${lua(researchFiles(side, spec.research))},`);
  lines.push(`\t\t\troles = ${lua(Object.fromEntries(config.roles.list.map(role => [role.id, {file: scarPath(roleFile(side, role.id)), discount: role.discount, classes: role.for, tool: role.tool}])))},`);
  lines.push('\t\t\t-- What each soldier and vehicle costs more or less than in a normal match: {entity, manpower, fuel, munition, classes}.', '\t\t\tprices = {');
  const classes = new Map();
  for (const unit of units) for (const [type] of unit.members) classes.set(type, [...new Set([...(classes.get(type) ?? []), ...classOf(unit)])]);
  for (const [type, change] of added) lines.push(`\t\t\t\t{${JSON.stringify(type)}, ${round(change.manpower)}, ${round(change.fuel)}, ${round(change.munition)}, ${lua(classes.get(type))}},`);
  lines.push('\t\t\t},', '\t\t\t-- {id, squad, page, line, step, manpower, fuel, population, job, repair (the order of engineers for it), at (against tanks), classes, gifts: what its five ranks give, 0 for nothing}', '\t\t\tunits = {');
  for (const unit of units) lines.push(`\t\t\t\t{id = ${JSON.stringify(unit.id)}, squad = ${JSON.stringify(scarPath(unit.squad))}, origin = ${JSON.stringify(scarPath(unit.origin))}, page = ${JSON.stringify(unit.page)}, line = ${lua(unit.line)}, step = ${unit.step}, manpower = ${unit.manpower}, fuel = ${unit.fuel}, population = ${unit.population}${unit.income ? `, income = ${unit.income}` : ''}, job = ${JSON.stringify(jobOf(unit))}${jobOf(unit) === 'engineer' ? `, repair = ${JSON.stringify(repairOf(unit))}` : ''}${AGAINST_TANKS.test(unit.id) || ['tank', 'hunter', 'gun'].includes(jobOf(unit)) ? ', at = true' : ''}, classes = ${lua(classOf(unit))}, gifts = ${lua(unit.gifts)}},`);
  lines.push('\t\t\t},', '\t\t},');
}
lines.push('\t},');

// --- The enemy (config/stonewall-waves.json) -----------------------------------------------------------------------
// Every squad a wave, a boss or an event names, with its part in a fight and the throws, shots and barrages it can order: those of its own
// file and its soldiers' whose conditions the enemy meets with the researches the settings give him.
const waves = lib.readConfig('stonewall-waves.json');
const USES = [['area', /barrage|calliope|stuka_zu_fuss|rocket_halftrack/], ['vehicle', /panzerfaust|sticky|at_grenade|hhl3|heat_grenade/], ['building', /satchel/], ['men', /grenade|molotov|gammon/]];
const NOT_USED = /drop_|smoke|counter|overwatch|remove|creeping|flank|supercharge|incendiary_barrage|victor|submenue|sprint|suppress|butterfly|_test|takeover|place|plant/;
function atoms(table, out = []) {
  for (const entry of table?.entries ?? []) {
    const node = entry.value;
    if (!node?.reference || !/^requirements\\/.test(node.reference) || node.reference === NONE) continue;
    out.push(node);
  }
  return out;
}
function meets(node, research) {
  const kind = node.reference.replace(/^requirements\\required_|\.lua$/g, '');
  const present = get(node, 'is_present') !== false;
  if (kind === 'binary_expr') {
    const sides = ['requirement_table_1', 'requirement_table_2'].map(name => atoms(get(node, name)).every(one => meets(one, research)));
    return get(node, 'operation') === 'or' ? sides[0] || sides[1] : sides[0] && sides[1];
  }
  if (kind === 'unary_expr') return !atoms(get(node, 'requirement_table')).every(one => meets(one, research));
  if (kind === 'player_upgrade') return present === research.has((get(node, 'upgrade_name') ?? '').replace(/^upgrade\\|\.lua$/g, '').replaceAll('\\', '/').toLowerCase());
  if (['squad_upgrade', 'entity_upgrade', 'slot_item', 'critical'].includes(kind)) return kind === 'slot_item' ? false : !present;
  return !['entity', 'structure', 'race', 'cap', 'in_state', 'in_cover'].includes(kind);
}
function usesOf(squad, research) {
  const data = lib.parse(fromMod(squad)).gameData;
  const held = [];
  const collect = table => (function walk(node) { for (const entry of node?.entries ?? []) { if (entry.value?.entries) walk(entry.value); else if (typeof entry.value === 'string' && /^abilities\\/.test(entry.value)) held.push(entry.value.replaceAll('\\', '/').replace(/\.lua$/, '.rgd').toLowerCase()); } })(table);
  collect(at(data, 'squad_ability_ext'));
  for (const row of at(data, 'squad_loadout_ext.unit_list')?.entries ?? []) { const type = at(row.value, 'type.type'); if (type) collect(at(lib.parse(fromMod(type.replaceAll('\\', '/').replace(/\.lua$/i, '.rgd').toLowerCase())).gameData, 'ability_ext')); }
  const uses = [];
  const fired = waves.fires[squad.replace(/^sbps\/races\/|\.rgd$/g, '')];
  if (fired) {
    const file = `abilities/${fired}.rgd`;
    assert(held.includes(file), `${squad} has no ${fired}`);
    const bag = at(lib.parse(fromMod(file)).gameData, 'ability_bag');
    uses.push({use: 'area', file: scarPath(file), range: round(get(bag, 'range')), pause: Math.max(20, round(get(bag, 'recharge_time') ?? 0))});
  }
  for (const relative of new Set(held)) {
    const name = path.posix.basename(relative, '.rgd');
    const use = USES.find(([, pattern]) => pattern.test(name))?.[0];
    if (!use || NOT_USED.test(name)) continue;
    const bag = at(lib.parse(fromMod(relative)).gameData, 'ability_bag');
    if (get(bag, 'activation') !== 'targeted' || !atoms(get(bag, 'requirements')).every(node => meets(node, research))) continue;
    const range = get(bag, 'range');
    if (uses.some(other => other.use === use)) continue;
    uses.push({use, file: scarPath(relative), range: round(typeof range === 'number' ? range : 0), pause: Math.max(20, round(get(bag, 'recharge_time') ?? 0))});
  }
  return uses;
}
const kinds = new Map();
const soldiers = relative => relative.includes('/soldiers/');
for (const [race, side] of Object.entries(waves.sides)) {
  const research = new Set(side.research.map(name => name.toLowerCase()));
  for (const [squad, unitClass, role, cost] of side.units) kinds.set('sbps/races/' + squad + '.rgd', {class: unitClass, role, cost});
  (function walk(value) {
    if (typeof value === 'string') { if (/^(allies|axis)(_\w+)?\/(soldiers|vehicles)\//.test(value) && !kinds.has('sbps/races/' + value + '.rgd')) kinds.set('sbps/races/' + value + '.rgd', {class: soldiers(value) ? 'infantry' : 'medium', role: soldiers(value) ? (/mortar/.test(value) ? 'battery' : 'assault') : /howitzer|nebelwerfer/.test(value) ? 'battery' : 'drive', cost: soldiers(value) ? 2 : 5}); }
    else if (value && typeof value === 'object') Object.values(value).forEach(walk);
  })({bosses: side.bosses, paratroopers: side.paratroopers, saboteurs: side.saboteurs, rush: side.rush, besiegers: side.besiegers, position: side.position});
  for (const [relative, kind] of kinds) if (!kind.uses) kind.uses = usesOf(relative, research);
}
// Only squads made for it can be dropped: another ends the match ("Invalid SquadBP", run 20261226T023249Z).
for (const side of Object.values(waves.sides)) for (const squad of side.paratroopers) {
  const data = lib.parse(fromMod(`sbps/races/${squad}.rgd`)).gameData;
  const men = (at(data, 'squad_loadout_ext.unit_list')?.entries ?? []).map(entry => at(entry.value, 'type.type')).filter(Boolean);
  assert(get(data, 'squad_paradrop_ext') && men.length && men.every(type => get(lib.parse(fromMod(type.replaceAll('\\', '/').replace(/\.lua$/i, '.rgd').toLowerCase())).gameData, 'paradrop_ext')), `${squad} cannot be dropped by parachute`);
}
// What the script gives the defenders by itself are the mode's copies too, so that they have levels like the units bought.
const sold = new Map(Object.values(tables).flatMap(({units}) => units.map(unit => [scarPath(unit.origin), scarPath(unit.squad)])));
const own = value => typeof value === 'string' ? sold.get(value) ?? value : Array.isArray(value) ? value.map(own) : value && typeof value === 'object' ? Object.fromEntries(Object.entries(value).map(([key, item]) => [key, own(item)])) : value;
const named = value => typeof value === 'string' ? (/^(allies|axis)(_\w+)?\/(soldiers|vehicles)\//.test(value) ? 'sbps/races/' + value + '.lua' : value) : Array.isArray(value) ? value.map(named) : value && typeof value === 'object' ? Object.fromEntries(Object.entries(value).map(([key, item]) => [key, named(item)])) : value;
lines.push('\twaves = {', '\t\tbudget = ' + lua(waves.budget) + ',', '\t\tweights = ' + lua(Object.fromEntries(Object.entries(waves.class_weights).filter(([name]) => name !== 'note'))) + ',', '\t\t-- Every squad of the enemy: its class, its part in the fight, its cost, and what it throws and fires {use, file, range, pause}.', '\t\tkinds = {');
for (const [relative, kind] of kinds) lines.push('\t\t\t[' + JSON.stringify(scarPath(relative)) + '] = ' + lua({class: kind.class, role: kind.role, cost: kind.cost, uses: kind.uses}) + ',');
lines.push('\t\t},', '\t\tsides = {');
for (const [race, side] of Object.entries(waves.sides)) {
  lines.push('\t\t\t[' + JSON.stringify(race) + '] = {', '\t\t\t\tresearch = ' + lua(side.research.map(name => 'upgrade/' + name + '.lua')) + ',', '\t\t\t\t-- {squad, first wave, last wave, tags}', '\t\t\t\tunits = {');
  for (const [squad, , , , first, last, tags] of side.units) lines.push('\t\t\t\t\t{squad = ' + JSON.stringify('sbps/races/' + squad + '.lua') + ', first = ' + first + ', last = ' + last + ', tags = ' + lua(Object.fromEntries(tags.map(tag => [tag, true]))) + '},');
  lines.push('\t\t\t\t},');
  for (const name of ['bosses', 'paratroopers', 'saboteurs', 'rush', 'besiegers', 'position', 'shells', 'smoke']) lines.push('\t\t\t\t' + name + ' = ' + lua(named(side[name])) + ',');
  lines.push('\t\t\t},');
}
lines.push('\t\t},', '\t\tdefenders = ' + lua(own(named(Object.fromEntries(Object.entries(waves.defenders).filter(([name]) => name !== 'note'))))) + ',', '\t},', '}', '');
const others = new Map([['Data/scar/hedgefire_stonewall_data.scar', Buffer.from(lines.join('\r\n'), 'latin1')]]);

// --- The AI files of the Operations module -----------------------------------------------------------------------------
for (const name of ['default.ai', 'rules_tech_purchase.ai', 'strategy_unit_purchase.ai']) {
  assert(fs.existsSync(path.join(MOD, 'Data/ai', name)), `${name} is no longer replaced by the mod`);
  others.set(`Ops/Data/ai/${name}`, stockData(`data/ai/${name}`));
}
const operationsModule = fs.readFileSync(path.join(lib.places.source, 'HedgefireOps.module'), 'latin1');
assert(/\[data:common\]\r?\nfolder = Hedgefire\\Ops\\Data\r?\n/.test(operationsModule), 'HedgefireOps.module does not name Hedgefire\\Ops\\Data');

const failures = [];
const ownFile = relative => path.join(MOD, relative);
if (write) {
  for (const [relative, candidate] of files) {
    const filename = path.join(lib.source, relative);
    lib.writeSource(relative, candidate, fs.existsSync(filename) && lib.sha(fs.readFileSync(filename)) === earlier.get(relative) ? [fs.readFileSync(filename)] : []);
  }
  for (const old of earlier.keys()) if (!files.has(old) && fs.existsSync(path.join(lib.source, old))) {
    assert.equal(lib.sha(fs.readFileSync(path.join(lib.source, old))), earlier.get(old), `${old}: changed by hand, no longer written`);
    fs.rmSync(path.join(lib.source, old));
  }
  for (const [relative, bytes] of others) { fs.mkdirSync(path.dirname(ownFile(relative)), {recursive: true}); fs.writeFileSync(ownFile(relative), bytes); }
  localization.writeFeatureStrings(FEATURE, strings, previous?.strings ? [previous.strings] : []);
  localization.writeFeatureStrings(levels.FEATURE, levels.strings, previous?.level_strings ? [previous.level_strings] : []);
}
for (const [relative, candidate] of files) if (!fs.existsSync(path.join(lib.source, relative)) || !lib.readSource(relative).equals(candidate)) failures.push(`${relative} is not what it would be written as now: run --write`);
for (const [relative, bytes] of others) if (!fs.existsSync(ownFile(relative)) || !fs.readFileSync(ownFile(relative)).equals(bytes)) failures.push(`${relative} differs: run --write`);
for (const [feature, list] of [[FEATURE, strings], [levels.FEATURE, levels.strings]]) try { localization.checkFeatureStrings(feature, list); } catch (error) { failures.push(error.message); }

failures.push(...[...icons].filter(icon => !fs.existsSync(ownFile(`Data/art/ui/ingame/${icon}.rgt`))).map(icon => `no picture ${icon}: scripts/export-stonewall-icons.py`));

// Every blueprint the mode's scripts name exists in the mod or in the stock game.
const scripts = fs.readdirSync(path.join(MOD, 'Data/scar')).filter(name => /^hedgefire_stonewall.*\.scar$/.test(name));
const missing = new Set();
for (const name of scripts) for (const match of fs.readFileSync(path.join(MOD, 'Data/scar', name), 'latin1').matchAll(/"((?:sbps|ebps|upgrade|abilities|slot_item|critical)\/[^"%]+?)(?:\.lua)?"/g)) {
  const relative = `${match[1].toLowerCase()}.rgd`;
  if (![lib.source, lib.vanilla].some(root => fs.existsSync(path.join(root, relative)))) missing.add(`${name}: ${relative}`);
}
failures.push(...[...missing].map(item => `no such blueprint: ${item}`));

if (write) fs.writeFileSync(REPORT, JSON.stringify({ok: failures.length === 0, design: config.design, settings: 'config/stonewall.json',
  units: Object.fromEntries(Object.entries(tables).map(([side, table]) => [side, table.units.map(unit => `${unit.page} ${unit.cell}: ${unit.name} (${unit.id}) ${unit.manpower}/${unit.fuel}, ${unit.line ? `${unit.line} ${unit.step}` : 'from the start'}`)])),
  shared_prices: Object.fromEntries(Object.entries(tables).map(([side, table]) => [side, table.report])),
  strings: localization.featureEntries(FEATURE), level_strings: localization.featureEntries(levels.FEATURE), files: [...files].map(([file, bytes]) => ({file, sha256: lib.sha(bytes)})), failures}, null, 2) + '\n');
if (failures.length) {
  console.error(failures.slice(0, 40).map(failure => `FAIL ${failure}`).join('\n'));
  process.exit(1);
}
console.log(JSON.stringify({ok: true, mode: write ? 'source written' : 'source verified', files: files.size, units: Object.values(tables).map(table => table.units.length), strings: strings.length, scripts: scripts.length}));
