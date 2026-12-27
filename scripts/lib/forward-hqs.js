'use strict';
// The forward headquarters (docs/officers-and-retreat-points.md; settings: config/forward-hqs.json): a converted house, the Airborne
// Company's own conversion and its forward HQ, the British HQ glider. They make the squads their buildings make, by the same files, where
// Blitzkrieg has a copy of each squad for them (_fhq).
//
// Why a squad's file needs this layer: one file holds one page mark and one page. A mark that shows a squad while its building's submenu is
// open (upgrade/ability_lock_out_submenue) never holds in a house, so that the 57 mm, the Wehrmacht's mortar and its Pak 38 were gone from the
// converted houses from 2026-12-09 to 24. And a house has two pages of its own (Blitzkrieg's button, abilities/building_submenue_fhq), as
// its panel has eight cells for squads.
//
// apply(relative, data): one file in place, null for a file the layer does not touch:
// - a squad of config squads: shown in a converted house on its page alone (`house`), not in another conversion that does not make it, and, beside
//   its own building's submenu, wherever a forward HQ makes it. `glider`: set up counts for the glider, which is no truck. `needs`: what a squad
//   no building makes asks;
// - the HQ glider: its list and its mark; the forward Airborne HQ: its list.
// strip(relative, data): the file without what apply put there (a single condition aside, which apply finds again); apply after strip gives the same again.
// without(relative, data): without any of it, for a check that counts a squad's conditions.
// applyHouse, stripHouse(data): a convertible house: the Airborne Company's conversion in its upgrades, the page button and the airborne orders in
//   its abilities (each shown by its conversion).
// applyConversion(relative, bag), stripConversion(relative, bag): the stock conversions: one per house, the forward HQ for the Panzer Elite too.
// applyToggle(data, icons): the page button, shown on a house of the normal conversion alone (the Airborne one has one page).
// applyRace(relative, data): what the houses of an army make, in the race blueprint.
// marks(): the empty upgrades of the layer's own, [{relative, template}]; twinData(relative): a squad of config twins (scripts/build-forward-hqs.js).
//
// scripts/lib/blitzkrieg-vehicles.js calls apply and strip in its own, which every build that writes a squad runs; build-garrison-repair.js, which writes
// the houses and the stock conversions, the house and conversion parts; build-blitzkrieg-vehicles.js the rest.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./rgd-edit');

const config = lib.readConfig('forward-hqs.json');
const garrisonRepair = lib.readConfig('garrison-repair.json');
const SUBMENU_MARK = lib.readConfig('blitzkrieg-vehicles.json').submenu_mark;
const {house: HOUSE, airborne: AIRBORNE, medical: MEDICAL} = config.conversions;
const PAGE_MARK = config.page_mark;
const {mark: GLIDER, set_up: SET_UP} = config.glider;
const NONE = 'requirements\\required_none.lua';
const UPGRADE_NO_ACTION = 'action\\upgrade_action\\no_action.lua';
const get = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const toRef = relative => relative.replace(/\.rgd$/, '.lua').replaceAll('/', '\\');
const same = (one, other) => JSON.stringify(lib.canonical(one)) === JSON.stringify(lib.canonical(other));
const numbered = (table, name) => table.entries.filter(entry => new RegExp(`^${name}_\\d+$`).test(entry.name)).sort((a, b) => Number(a.name.replace(/\D/g, '')) - Number(b.name.replace(/\D/g, '')));

// --- Requirements ------------------------------------------------------------------------------------------
function upgrade(relative, present, reason = 'display') {
  const node = lib.instance('requirements\\required_entity_upgrade.lua');
  lib.setField(node, 'upgrade_name', toRef(relative));
  lib.setField(node, 'is_present', present);
  lib.setField(node, 'reason', reason);
  return node;
}
function player(relative, reason) {
  const node = lib.instance('requirements\\required_player_upgrade.lua');
  lib.setField(node, 'upgrade_name', toRef(relative));
  lib.setField(node, 'reason', reason);
  return node;
}
// Blitzkrieg's form: a binary expression of two tables, nested for more than two.
function join(operation, nodes, reason = 'display') {
  if (nodes.length === 1) return nodes[0];
  const both = lib.instance('requirements\\required_binary_expr.lua');
  lib.setField(both, 'operation', operation);
  lib.setField(both, 'reason', reason);
  lib.replaceNode(lib.field(both, 'requirement_table_1').value, 'required_1', nodes[0]);
  lib.replaceNode(lib.field(both, 'requirement_table_2').value, 'required_1', join(operation, nodes.slice(1), reason));
  return both;
}
const onPage = page => upgrade(PAGE_MARK, page === 2);
const race = relative => /^sbps\/races\/([^/]+)\//.exec(relative)?.[1];

// What a squad's file says of the forward headquarters: `submenu`, what its place on its building's submenu becomes; `more`, further conditions; `set_up`.
function nodesOf(relative) {
  const spec = config.squads[relative];
  const house = spec.house && join('and', [upgrade(HOUSE, true), onPage(spec.house), ...(spec.company ? [player(spec.company, 'display')] : [])]);
  const also = [...(house ? [house] : []), ...(spec.airborne ? [upgrade(AIRBORNE, true)] : []), ...(spec.glider ? [upgrade(GLIDER, true)] : [])];
  const more = [];
  if (spec.house === 1 && !spec.company) more.push(onPage(1));
  else if (spec.house) more.push(join('or', [upgrade(HOUSE, false), join('and', [onPage(spec.house), ...(spec.company ? [player(spec.company, 'display')] : [])])]));
  if (spec.house && race(relative) === 'allies' && !spec.airborne) more.push(upgrade(AIRBORNE, false, 'usage_and_display'));
  if (spec.house && race(relative) === 'axis_panzer_elite') more.push(upgrade(MEDICAL, false, 'usage_and_display'));
  const needs = [...(spec.needs?.company ? [player(spec.needs.company, 'usage_and_display')] : []), ...(spec.needs?.node ? [player(spec.needs.node, 'usage')] : [])];
  return {submenu: also.length ? join('or', [upgrade(SUBMENU_MARK, true), ...also]) : null, more, needs,
    set_up: spec.glider ? join('or', [upgrade(SET_UP, true, 'usage'), upgrade(GLIDER, true, 'usage')], 'usage') : null};
}
const namesUpgrade = (node, relative, present) => /required_entity_upgrade\.lua$/.test(node.reference ?? '') && get(node, 'upgrade_name')?.toLowerCase() === toRef(relative).toLowerCase()
  && (get(node, 'is_present') !== false) === present;
const askedAlready = (slots, node) => slots.some(entry => {
  const held = entry.value;
  if (same(held, node)) return true;
  // Blitzkrieg's own copies of its house squads ask for the first page and no Airborne house already.
  return /required_entity_upgrade\.lua$/.test(node.reference) && held.reference === node.reference && get(held, 'upgrade_name')?.toLowerCase() === get(node, 'upgrade_name').toLowerCase()
    && (get(held, 'is_present') !== false) === (get(node, 'is_present') !== false);
});
// A squad that no Airborne Company can have needs no word on its house (a table has seven slots).
const excludesAirborne = slots => slots.some(entry => /required_player_upgrade\.lua$/.test(entry.value.reference ?? '') && get(entry.value, 'upgrade_name') === 'upgrade\\allied_airborne.lua' && get(entry.value, 'is_present') === false);

function applySquad(relative, data) {
  const nodes = nodesOf(relative);
  const table = lib.fieldAt(data, ['squad_requirement_ext', 'requirement_table']).value;
  const slots = numbered(table, 'required');
  // Blitzkrieg's own house squads ask for the first page; one that stands on the second here does not.
  if (config.squads[relative].house === 2) for (const entry of slots) if (namesUpgrade(entry.value, PAGE_MARK, false)) entry.value = lib.instance(NONE);
  const put = node => {
    if (askedAlready(slots, node)) return;
    const free = slots.find(entry => entry.value.reference === NONE);
    assert(free, `${relative}: no free requirement slot for its forward headquarters`);
    free.value = node;
  };
  const submenu = slots.find(entry => namesUpgrade(entry.value, SUBMENU_MARK, true));
  if (submenu && nodes.submenu) submenu.value = nodes.submenu;
  else if (!slots.some(entry => nodes.submenu && same(entry.value, nodes.submenu))) for (const node of nodes.more) if (!(namesUpgrade(node, AIRBORNE, false) && excludesAirborne(slots))) put(node);
  if (nodes.set_up) {
    const own = slots.find(entry => namesUpgrade(entry.value, SET_UP, true));
    assert(own || slots.some(entry => same(entry.value, nodes.set_up)), `${relative}: does not ask that its truck is set up`);
    if (own) own.value = nodes.set_up;
  }
  for (const node of nodes.needs) put(node);
}
function stripSquad(relative, data) {
  const table = get(get(data, 'squad_requirement_ext'), 'requirement_table');
  if (!table) return;
  const nodes = nodesOf(relative);
  for (const entry of numbered(table, 'required')) {
    if (nodes.set_up && same(entry.value, nodes.set_up)) entry.value = upgrade(SET_UP, true, 'usage');
    else if ([nodes.submenu, ...nodes.more.filter(node => /binary/.test(node.reference)), ...nodes.needs].some(node => node && same(entry.value, node))) entry.value = lib.instance(NONE);
  }
}

// The squad's file as its building's own build knows it: without every condition of this layer, single ones too (a check that counts them).
function without(relative, data) {
  if (!config.squads[relative]) return data;
  stripSquad(relative, data);
  const {more} = nodesOf(relative);
  for (const entry of numbered(lib.fieldAt(data, ['squad_requirement_ext', 'requirement_table']).value, 'required')) if (more.some(node => same(entry.value, node))) entry.value = lib.instance(NONE);
  return data;
}

// --- The glider and the forward Airborne HQ ----------------------------------------------------------------------------
function applyList(data, {structure, squads}) {
  const slots = numbered(lib.fieldAt(data, ['spawner_ext', 'squad_table']).value, 'squad');
  assert(squads.length <= slots.length, `${structure}: ${squads.length} squads for ${slots.length} slots`);
  slots.forEach((entry, i) => { entry.value = squads[i] ? toRef(squads[i]) : ''; });
}
function applyGlider(data) {
  applyList(data, config.glider);
  // An entity holds an upgrade only with both extensions: with the first alone the mark never came, and the glider made nothing (forward_hqs, 2026-12-24).
  const airborneHq = lib.parse(fs.readFileSync(path.join(lib.places.reference, 'blitzkrieg/patch/Data/attrib/ebps/races/allies/buildings/barracks_airborne.rgd'))).gameData;
  for (const name of ['upgrade_apply_ext', 'upgrade_ext']) {
    if (get(data, name)) continue;
    const model = airborneHq.entries.find(entry => entry.name === name);
    data.entries.push({name, hash: model.hash, type: model.type, value: lib.instance(model.value.reference)});
  }
  lib.setField(lib.fieldAt(data, ['upgrade_apply_ext', 'upgrade_table']).value, 'upgrade_01', toRef(GLIDER));
}

function apply(relative, data) {
  if (config.squads[relative]) applySquad(relative, data);
  else if (relative === config.glider.structure) applyGlider(data);
  else if (relative === config.airborne_hq.structure) applyList(data, config.airborne_hq);
  else return null;
  return {relative, kind: 'forward headquarters'};
}
function strip(relative, data) {
  if (config.squads[relative]) stripSquad(relative, data);
  return data;
}

// --- The houses ----------------------------------------------------------------------------------------------
const houseOrders = [config.page_toggle, ...config.airborne_orders];
function add(table, name, relative, where) {
  if (table.entries.some(entry => entry.value === toRef(relative))) return;
  const free = numbered(table, name).find(entry => entry.value === '');
  assert(free, `${where}: no free slot for ${relative}`);
  free.value = toRef(relative);
}
function applyHouse(relative, data) {
  add(lib.fieldAt(data, ['upgrade_ext', 'standard_upgrades']).value, 'upgrade', AIRBORNE, relative);
  for (const order of houseOrders) add(lib.fieldAt(data, ['ability_ext', 'abilities']).value, 'ability', order, relative);
}
function stripHouse(data) {
  const ours = new Set([AIRBORNE, ...houseOrders].map(toRef));
  for (const table of [get(get(data, 'upgrade_ext'), 'standard_upgrades'), get(get(data, 'ability_ext'), 'abilities')]) for (const entry of table?.entries ?? []) if (ours.has(entry.value)) entry.value = '';
  return data;
}

// --- The conversions -----------------------------------------------------------------------------------------
// Blitzkrieg's action of its conversion: production half as fast again with the Infantry Company's first node.
function speedAction() {
  const theirs = lib.parse(fs.readFileSync(path.join(lib.places.reference, 'blitzkrieg/base/Data/attrib', HOUSE))).gameData;
  const action = structuredClone(get(get(get(theirs, 'upgrade_bag'), 'actions'), 'action_04'));
  const node = get(get(action, 'requirement_table'), 'required_1');
  assert.equal(get(node, 'upgrade_name'), 'upgrade\\allied_infantry_00.lua', `${HOUSE}: Blitzkrieg's action_04 is the Infantry Company's`);
  lib.setField(node, 'upgrade_name', toRef(config.speed_node));
  return action;
}
const PANZER_ELITE = 'racebps\\axis_panzer_elite.lua';
const isNotPanzerElite = node => /required_unary_expr\.lua$/.test(node.reference ?? '') && get(get(get(node, 'requirement_table'), 'required_1'), 'race') === PANZER_ELITE;
function applyConversion(relative, bag) {
  if (![HOUSE, MEDICAL].includes(relative)) return;
  const slots = numbered(lib.field(bag, 'requirements').value, 'required');
  if (relative === HOUSE) {
    const barred = slots.find(entry => isNotPanzerElite(entry.value));
    assert(barred, `${HOUSE}: the stock conversion bars the Panzer Elite`);
    barred.value = lib.instance(NONE);
    const free = numbered(lib.field(bag, 'actions').value, 'action').find(entry => entry.value.reference === UPGRADE_NO_ACTION);
    assert(free, `${HOUSE}: no free action`);
    free.value = speedAction();
  } else lib.setField(bag, 'ui_group_position', config.medical_cell);
  for (const other of [HOUSE, AIRBORNE, MEDICAL].filter(conversion => conversion !== relative)) {
    const free = slots.find(entry => entry.value.reference === NONE);
    assert(free, `${relative}: no free requirement slot`);
    free.value = upgrade(other, false, 'usage_and_display');
  }
}
// The Airborne Company's (a copy): garrison repair's button instead of the page button, for its one page; and without the marks it gives every squad of
// infantry within 5 and 40 m (slot_item/forward_hq, forward_hq_airborne), which hide their grenades, sticky bombs and more while they hold them: the
// engine takes such a mark back when the house falls, not when the squad walks off (docs/blitzkrieg-architecture.md, measured in game).
function applyAirborne(data) {
  const actions = lib.fieldAt(data, ['upgrade_bag', 'actions']).value;
  const button = numbered(actions, 'action').find(entry => get(entry.value, 'ability_to_add') === toRef(config.page_toggle));
  assert(button, `${AIRBORNE}: adds no ${config.page_toggle}`);
  lib.setField(button.value, 'ability_to_add', toRef(garrisonRepair.converted_toggle.file));
  const marks = numbered(actions, 'action').filter(entry => /slot_item\\\\forward_hq/.test(JSON.stringify(entry.value)));
  assert.equal(marks.length, 2, `${AIRBORNE}: gives ${marks.length} marks to the squads around it`);
  for (const entry of marks) entry.value = lib.instance(UPGRADE_NO_ACTION);
}
function applyToggle(data, icons) {
  const bag = lib.field(data, 'ability_bag').value;
  lib.setField(lib.field(bag, 'ui_info').value, 'icon_name', icons.on);
  lib.setField(bag, 'ui_alternate_icon', icons.off);
  const slots = numbered(lib.field(bag, 'requirements').value, 'required');
  const either = slots.find(entry => /required_binary_expr\.lua$/.test(entry.value.reference ?? ''));
  assert(either, `${config.page_toggle}: asks for no conversion`);
  either.value = upgrade(HOUSE, true, 'usage_and_display');
}

// --- What an army's houses make ----------------------------------------------------------------------------------
function applyRace(relative, data) {
  for (const [style, squads] of Object.entries(config.houses[relative] ?? {})) {
    const styles = lib.fieldAt(data, ['race_bag', 'ambient_building_upgrade_squads']).value;
    // Blitzkrieg's table, which has the slots its longer lists need.
    const file = ['patch', 'base'].map(layer => path.join(lib.places.reference, 'blitzkrieg', layer, 'Data/attrib', relative)).find(name => fs.existsSync(name));
    const theirs = structuredClone(get(get(get(lib.parse(fs.readFileSync(file)).gameData, 'race_bag'), 'ambient_building_upgrade_squads'), style));
    const slots = numbered(theirs, 'squad');
    assert(squads.length <= slots.length, `${relative} ${style}: ${squads.length} squads for ${slots.length} slots`);
    slots.forEach((entry, i) => { entry.value = squads[i] ? toRef(squads[i]) : ''; });
    lib.replaceNode(styles, style, theirs);
  }
}

const marks = () => [{relative: GLIDER, template: config.glider.mark_template}];

// A squad the glider or the Airborne HQ makes at another cell than its building's (config twins): the squad's own file as its build wrote it, every layer
// on it, with that cell; a British one asks for the glider alone.
function twinData(relative) {
  const {of, cell} = config.twins[relative];
  const data = structuredClone(lib.parse(fs.readFileSync(path.join(lib.source, of))).gameData);
  lib.setField(lib.field(data, 'squad_ui_ext').value, 'ui_group_position', cell);
  const slots = numbered(lib.fieldAt(data, ['squad_requirement_ext', 'requirement_table']).value, 'required');
  if (race(of) !== 'allies_commonwealth') return data;
  const own = slots.find(entry => namesUpgrade(entry.value, SET_UP, true));
  assert(own, `${of}: does not ask that its truck is set up`);
  own.value = upgrade(GLIDER, true, 'usage');
  return data;
}

module.exports = {config, apply, strip, without, applyHouse, stripHouse, applyConversion, applyAirborne, applyToggle, applyRace, marks, twinData, files: () => [...Object.keys(config.squads), config.glider.structure, config.airborne_hq.structure]};
