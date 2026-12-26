'use strict';
// Squad weapons: the squad layer. Design: docs/squad-weapons.md; settings: config/squad-weapons.json.
//
// `apply(relative, data)` changes one squad of men (config pick_up): it can pick items up and its item
// slots become one per man of its full strength who holds no special weapon of his own, or of a
// capture squad's crew row (build-squad-weapons.js gives every weapon and every tool one slot);
// it lists the Drop ability of every weapon type in the squad's anti-tank or machine-gun cell; it
// lists the companion of each listed package that has one; and a squad that offers a British
// one-of-three group stops counting its upgrades (the group's requirements keep the choice). A squad
// the rule leaves with no slot loses a stock pick-up and gets nothing else. Every build that writes a
// squad file applies it after the veterancy layer: build-veterancy.js, build-garrison-repair.js,
// build-elite-mortar.js and build-blitzkrieg-weapons.js to theirs, build-squad-weapons.js to the
// others; `build-squad-weapons.js --check` verifies every squad file.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./rgd-edit');
const veterancy = require('./veterancy');
const companyCommanders = require('./company-commanders');
const commandCards = require('./command-cards');

const config = lib.readConfig('squad-weapons.json');
const toRef = relative => relative.replace(/\.rgd$/, '.lua').replaceAll('/', '\\');
const toRelative = ref => ref.replaceAll('\\', '/').replace(/\.lua$/, '.rgd');
const optional = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const tables = table => (table?.entries ?? []).filter(entry => entry.value?.entries);
const slotNumber = name => Number(/_(\d+)$/.exec(name ?? '')?.[1]);
const abilityRelative = (type, cell) => `abilities/hedgefire_drop_${type}_${cell}.rgd`;
const removalRelative = item => `abilities/hedgefire_drop_remove_${path.basename(item, '.rgd')}.rgd`;
const markRelative = type => `upgrade/hedgefire_drop_order_${type}.rgd`;
const companionRelative = pkg => pkg.replace(/([^/]+)\.rgd$/, 'hedgefire_$1_more.rgd');
const DROP = /^abilities\\hedgefire_drop_[a-z0-9_]+_\d+(?:_p2)?\.lua$/;
// A Drop button's cell and page: a number on the first page, "7_p2" on the second.
const placeOf = cell => ({cell: parseInt(cell, 10), page: /_p2$/.test(cell) ? 2 : 1});
const COMPANION = /\\hedgefire_[a-z0-9_]+_more\.lua$/;
const GROUPED = new Set(config.one_of.flat().map(toRef));

// Attribute data by attribute-relative path: the mod source's file when there is one, else stock.
function fileData(relative) {
  const own = path.join(lib.source, relative);
  if (fs.existsSync(own)) return lib.parse(fs.readFileSync(own)).gameData;
  return fs.existsSync(path.join(lib.vanilla, relative)) ? lib.parse(lib.readVanilla(relative)).gameData : null;
}

// --- Who picks up (config pick_up) -----------------------------------------------------------
const SOLDIER = new RegExp(config.pick_up.soldiers);
const SPECIAL_PATH = new RegExp(config.pick_up.special.path, 'i');
const SPECIAL_NAME = new RegExp(config.pick_up.special.name, 'i');
// The squads that keep their stock pick-up: the owner's never list, and the squads whose soldiers would
// not show a picked weapon (unseen: their animators are beyond the held weapon models build).
const NEVER = new Set([...config.pick_up.never, ...(config.pick_up.unseen ?? [])]);

// The loadout rows: the entity each names ('' for none), with its num and max.
function loadoutRows(data) {
  return tables(optional(optional(data, 'squad_loadout_ext'), 'unit_list')).map(entry => ({
    entity: toRelative(optional(optional(entry.value, 'type'), 'type') ?? ''),
    num: optional(entry.value, 'num'),
    max: optional(entry.value, 'max'),
  }));
}
// The rows that name a soldier (an entity of a soldiers folder); a team weapon or gun is not one.
const soldierRows = data => loadoutRows(data).filter(row => SOLDIER.test(row.entity));

// Whether a soldier's own weapon is special: a sniper rifle or a flamethrower, by the weapon's file
// path or its designer name (the Wehrmacht sniper's G43 says so only in its name).
const specialCache = new Map();
function holdsSpecial(entity) {
  if (!specialCache.has(entity)) {
    const weapons = tables(optional(optional(fileData(entity), 'combat_ext'), 'hardpoints'))
      .flatMap(hardpoint => tables(optional(hardpoint.value, 'weapon_table')))
      .map(entry => optional(entry.value, 'weapon'))
      .filter(ref => typeof ref === 'string' && ref.endsWith('.lua')).map(toRelative);
    specialCache.set(entity, weapons.some(weapon => SPECIAL_PATH.test(weapon)
      || SPECIAL_NAME.test(String(optional(optional(fileData(weapon), 'weapon_bag'), 'name') ?? ''))));
  }
  return specialCache.get(entity);
}

// The item slots the rule gives a squad, or null for a squad it does not take (a squad of never, or
// one that names neither a soldier nor a single crew row): one per man of the soldier rows who holds
// no special weapon of his own, plus the soldier veterancy adds at rank 5 where the config counts it;
// for a capture squad, which names no soldier, one per man of its crew row (an entity-less row above
// one man: the capturing squad's men join it, measured 2026-12-09).
function slotsFor(relative, data) {
  if (NEVER.has(relative) || stationary(data)) return null;
  const rows = loadoutRows(data);
  const soldiers = rows.filter(row => SOLDIER.test(row.entity));
  if (soldiers.length) {
    const men = soldiers.reduce((sum, row) => sum + row.max, 0);
    const special = soldiers.filter(row => holdsSpecial(row.entity)).reduce((sum, row) => sum + row.max, 0);
    return men - special + (men - special > 0 ? veterancySoldier(relative, data) : 0);
  }
  const crew = rows.filter(row => !row.entity && row.max > 1);
  return crew.length === 1 ? crew[0].max : null;
}
// Whether the squad is bound to a stationary team weapon (config pick_up.stationary: the British mortar
// emplacements), whose crew cannot walk to a weapon on the ground.
function stationary(data) {
  return loadoutRows(data).some(row => row.entity && !SOLDIER.test(row.entity)
    && optional(optional(fileData(row.entity), 'team_weapon_ext'), 'team_weapon_type') === config.pick_up.stationary);
}
function veterancySoldier(relative, data) {
  if (!config.capacity.veterancy_soldier) return 0;
  const planned = veterancy.plan(relative, veterancy.strip(data));
  return planned?.rank5.modifiers.some(modifier => /max_squad_size/.test(modifier.name)) ? 1 : 0;
}
// Whether the stock squad picks up (the stock file where there is one: the layer's own output must not
// change the answer).
function picksUpInStock(relative, data) {
  const stock = fs.existsSync(path.join(lib.vanilla, relative)) ? lib.parse(lib.readVanilla(relative)).gameData : data;
  const slots = optional(stock, 'squad_item_slot_ext');
  return optional(slots, 'can_pick_up') === true && optional(slots, 'num_slots') > 0;
}
// The layer takes every squad the rule gives slots, and a squad it gives none that picks up in stock
// (a sniper or a flame man alone), which then loses the pick-up.
function inScope(relative, data) {
  relative = lib.originOf(relative);
  const slots = slotsFor(relative, data);
  if (slots === null) return false;
  return slots > 0 || picksUpInStock(relative, data);
}

// The command-card cells the squad's buttons take, from the fixed squad controls, plant demolitions
// where the squad can, and the abilities that are not always on, its own and its soldiers' (the card
// shows an entity's abilities too: the riflemen's grenade at 9). `hard`: a cell some button always
// shows in (a fixed control, or an ability without a display requirement, which shows greyed while
// it cannot be used); `soft`: a cell only an ability with a display requirement uses, so it is
// empty until that ability's condition holds (Panzer Grenadiers: 8, 10 and 11, empty in game).
const DISPLAY = /display/;
function takenCells(data) {
  const hard = new Set(config.cells.fixed);
  const soft = new Set();
  if (optional(data, 'squad_plant_demolition_ext')) hard.add(config.cells.demolitions);
  const soldiers = tables(optional(optional(data, 'squad_loadout_ext'), 'unit_list'))
    .map(entry => optional(optional(entry.value, 'type'), 'type')).filter(ebp => typeof ebp === 'string' && ebp.endsWith('.lua'));
  // A builder's menus, which hid the Drop buttons of the squads with two (scripts/check-card-cells.js, 2026-12-23).
  for (const cell of commandCards.MENU_CELLS.slice(0, commandCards.menusOf(soldiers.map(ebp => fileData(toRelative(ebp)))))) hard.add(cell);
  const entityAbilities = [...new Set(soldiers)].flatMap(ebp => optional(optional(fileData(toRelative(ebp)), 'ability_ext'), 'abilities')?.entries ?? []);
  for (const entry of [...(optional(optional(data, 'squad_ability_ext'), 'abilities')?.entries ?? []), ...entityAbilities]) {
    if (typeof entry.value !== 'string' || !entry.value.endsWith('.lua') || DROP.test(entry.value)) continue;
    const bag = optional(fileData(toRelative(entry.value)), 'ability_bag');
    if (bag && commandCards.onSecondPage(bag)) continue;  // the Drop buttons stand on the first page
    const position = optional(bag, 'ui_group_position');
    if (!(position > 0) || optional(bag, 'activation') === 'always_on') continue;
    const gated = tables(optional(bag, 'requirements')).some(e => !/required_none/.test(e.value.reference ?? '') && DISPLAY.test(String(optional(e.value, 'reason'))));
    (gated ? soft : hard).add(position);
  }
  for (const cell of hard) soft.delete(cell);
  return {hard, soft};
}

// The squad's anti-tank and machine-gun cells: the first cell of each preference list that no button
// uses, else the first that only a conditional ability uses; null for a role with neither (a squad
// whose buttons always fill the card gets no Drop button of that role).
function cellsFor(relative, data) {
  // A squad whose card leaves no free pair says where they stand (config/command-cards.json); in one cell the second shows once the first is dropped.
  const chosen = commandCards.config.drop_cells[relative];
  if (chosen) return {anti_tank: chosen[0], machine_gun: chosen[1]};
  const {hard, soft} = takenCells(data);
  const pick = (list, other) => list.find(cell => !hard.has(cell) && !soft.has(cell) && cell !== other)
    ?? list.find(cell => !hard.has(cell) && cell !== other) ?? null;
  const antiTank = pick(config.cells.anti_tank, null);
  const machineGun = pick(config.cells.machine_gun, antiTank);
  return {anti_tank: antiTank, machine_gun: machineGun};
}

// The squad's ability list. A squad without one (the British emplacement crews, the howitzers' and
// the Bofors' crews, a few campaign crews) gets the stock extension every other squad lists, taken
// from its template file, so that its Drop buttons have a place.
const ABILITY_EXT = 'sbpextensions\\squad_ability_ext.lua';
function abilityList(data) {
  if (!optional(data, 'squad_ability_ext')) {
    const model = lib.parse(lib.readVanilla('sbps/races/allies/soldiers/rifleman_squad.rgd')).gameData.entries.find(entry => entry.name === 'squad_ability_ext');
    assert.equal(model?.value?.reference, ABILITY_EXT, 'rifleman_squad: no squad_ability_ext to copy the entry from');
    data.entries.push({name: model.name, hash: model.hash, type: model.type, value: lib.instance(ABILITY_EXT)});
  }
  return lib.fieldAt(data, ['squad_ability_ext', 'abilities']).value;
}

function firstFree(table, prefix, relative) {
  const free = table.entries.filter(entry => entry.name?.startsWith(prefix) && entry.value === '').sort((a, b) => slotNumber(a.name) - slotNumber(b.name))[0];
  assert(free, `${relative}: no free ${prefix} slot`);
  return free;
}

// The layer, in place. Returns the report entry, or null for a squad out of scope.
function apply(relative, data) {
  // A copy that sells elsewhere (scripts/build-stonewall.js) keeps its own conditions; everything else of it is its original's.
  const asked = lib.originOf(relative) === relative ? null : structuredClone(lib.field(data, 'squad_requirement_ext').value);
  relative = lib.originOf(relative);
  if (!inScope(relative, data)) return null;
  // The orders a commander node gives the squad stand on its card before the Drop buttons choose their cells.
  companyCommanders.regate(relative, data);
  if (asked) lib.field(data, 'squad_requirement_ext').value = asked;
  const slotsExt = optional(data, 'squad_item_slot_ext');
  assert(slotsExt, `${relative}: no squad_item_slot_ext`);
  const before = {can_pick_up: optional(slotsExt, 'can_pick_up'), num_slots: optional(slotsExt, 'num_slots')};
  const strength = slotsFor(relative, data);
  lib.setField(slotsExt, 'can_pick_up', strength > 0);
  lib.setField(slotsExt, 'num_slots', strength);
  if (strength === 0) {
    return {relative, can_pick_up: [before.can_pick_up, false], num_slots: [before.num_slots, 0], cells: null, companions: [], upgrade_count_unlimited: false};
  }
  const cells = cellsFor(relative, data);
  const dropTypes = config.types.filter(kind => cells[kind.role] !== null);
  const abilities = dropTypes.length ? abilityList(data) : null;
  for (const type of dropTypes) {
    firstFree(abilities, 'ability_', relative).value = toRef(abilityRelative(type.id, cells[type.role]));
  }
  const ext = optional(data, 'squad_upgrade_ext');
  const upgrades = optional(ext, 'upgrades');
  const listed = (upgrades?.entries ?? []).map(entry => entry.value);
  const companions = config.companions.filter(pkg => listed.includes(toRef(pkg)));
  for (const pkg of companions) firstFree(upgrades, 'upgrade_', relative).value = toRef(companionRelative(pkg));
  const grouped = listed.some(ref => GROUPED.has(ref));
  if (grouped) lib.setField(ext, 'number_of_slots', -1);
  return {relative, can_pick_up: [before.can_pick_up, true], num_slots: [before.num_slots, strength], cells, companions, upgrade_count_unlimited: grouped};
}

// The squad's data without the layer's lists (`apply` sets the counts again from the loadout).
function strip(data) {
  const copy = structuredClone(data);
  for (const entry of optional(optional(copy, 'squad_ability_ext'), 'abilities')?.entries ?? []) if (DROP.test(String(entry.value))) entry.value = '';
  for (const entry of optional(optional(copy, 'squad_upgrade_ext'), 'upgrades')?.entries ?? []) if (COMPANION.test(String(entry.value))) entry.value = '';
  return copy;
}

module.exports = {config, placeOf, toRef, toRelative, fileData, inScope, slotsFor, soldierRows, cellsFor, apply, strip, abilityRelative, removalRelative, markRelative, companionRelative};
