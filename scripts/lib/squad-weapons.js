'use strict';
// Squad weapons: the squad layer. Design: docs/squad-weapons.md; settings: config/squad-weapons.json.
//
// `apply(relative, data)` changes one infantry squad that can pick items up: its item slots become
// its full strength (one weapon per man; build-squad-weapons.js gives every weapon one slot and
// every tool none); it lists the Drop ability of every weapon type in the squad's anti-tank or
// machine-gun cell; it lists the companion of each listed package that has one; and a squad that
// offers a British one-of-three group stops counting its upgrades (the group's requirements keep the
// choice). Every build that writes a squad file applies it after the veterancy layer:
// build-veterancy.js, build-garrison-repair.js and build-elite-mortar.js to theirs,
// build-squad-weapons.js to the others; `build-squad-weapons.js --check` verifies every squad file.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./rgd-edit');
const veterancy = require('./veterancy');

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
const DROP = /^abilities\\hedgefire_drop_[a-z0-9_]+_\d+\.lua$/;
const COMPANION = /\\hedgefire_[a-z0-9_]+_more\.lua$/;
const GROUPED = new Set(config.one_of.flat().map(toRef));

// Attribute data by attribute-relative path: the mod source's file when there is one, else stock.
function fileData(relative) {
  const own = path.join(lib.source, relative);
  if (fs.existsSync(own)) return lib.parse(fs.readFileSync(own)).gameData;
  return fs.existsSync(path.join(lib.vanilla, relative)) ? lib.parse(lib.readVanilla(relative)).gameData : null;
}

function inScope(data) {
  const slots = optional(data, 'squad_item_slot_ext');
  return optional(slots, 'can_pick_up') === true && optional(slots, 'num_slots') > 0;
}

// The men of the full squad: the max of the loadout rows that name a soldier, plus the soldier
// veterancy adds at rank 5 where it adds one (its rank 5 carries a max_squad_size modifier).
function fullStrength(relative, data) {
  const rows = tables(lib.fieldAt(data, ['squad_loadout_ext', 'unit_list']).value).map(entry => entry.value);
  const men = rows.filter(row => optional(optional(row, 'type'), 'type')).reduce((sum, row) => sum + optional(row, 'max'), 0);
  assert(men > 0, `${relative}: no soldier in its loadout`);
  if (!config.capacity.veterancy_soldier) return men;
  const planned = veterancy.plan(relative, veterancy.strip(data));
  return men + (planned?.rank5.modifiers.some(modifier => /max_squad_size/.test(modifier.name)) ? 1 : 0);
}

// The command-card cells the squad's own shown buttons take: the fixed squad controls, plant
// demolitions where the squad can, and the positions of its abilities that are not always on.
function takenCells(data) {
  const taken = new Set(config.cells.fixed);
  if (optional(data, 'squad_plant_demolition_ext')) taken.add(config.cells.demolitions);
  for (const entry of optional(optional(data, 'squad_ability_ext'), 'abilities')?.entries ?? []) {
    if (typeof entry.value !== 'string' || !entry.value.endsWith('.lua') || DROP.test(entry.value)) continue;
    const bag = optional(fileData(toRelative(entry.value)), 'ability_bag');
    const position = optional(bag, 'ui_group_position');
    if (position > 0 && optional(bag, 'activation') !== 'always_on') taken.add(position);
  }
  return taken;
}

// The squad's anti-tank and machine-gun cells; null for a role that finds no free cell (a squad
// whose own buttons fill the card gets no Drop button of that role).
function cellsFor(relative, data) {
  const taken = takenCells(data);
  const antiTank = config.cells.anti_tank.find(cell => !taken.has(cell)) ?? null;
  const machineGun = config.cells.machine_gun.find(cell => !taken.has(cell) && cell !== antiTank) ?? null;
  return {anti_tank: antiTank, machine_gun: machineGun};
}

function firstFree(table, prefix, relative) {
  const free = table.entries.filter(entry => entry.name?.startsWith(prefix) && entry.value === '').sort((a, b) => slotNumber(a.name) - slotNumber(b.name))[0];
  assert(free, `${relative}: no free ${prefix} slot`);
  return free;
}

// The layer, in place. Returns the report entry, or null for a squad out of scope.
function apply(relative, data) {
  if (!inScope(data)) return null;
  const slots = lib.field(data, 'squad_item_slot_ext').value;
  const before = optional(slots, 'num_slots');
  const strength = fullStrength(relative, data);
  lib.setField(slots, 'num_slots', strength);
  const cells = cellsFor(relative, data);
  const abilities = lib.fieldAt(data, ['squad_ability_ext', 'abilities']).value;
  for (const type of config.types.filter(kind => cells[kind.role] !== null)) {
    firstFree(abilities, 'ability_', relative).value = toRef(abilityRelative(type.id, cells[type.role]));
  }
  const ext = optional(data, 'squad_upgrade_ext');
  const upgrades = optional(ext, 'upgrades');
  const listed = (upgrades?.entries ?? []).map(entry => entry.value);
  const companions = config.companions.filter(pkg => listed.includes(toRef(pkg)));
  for (const pkg of companions) firstFree(upgrades, 'upgrade_', relative).value = toRef(companionRelative(pkg));
  const grouped = listed.some(ref => GROUPED.has(ref));
  if (grouped) lib.setField(ext, 'number_of_slots', -1);
  return {relative, num_slots: [before, strength], cells, companions, upgrade_count_unlimited: grouped};
}

// The squad's data without the layer's lists (`apply` sets the counts again from the loadout).
function strip(data) {
  const copy = structuredClone(data);
  for (const entry of optional(optional(copy, 'squad_ability_ext'), 'abilities')?.entries ?? []) if (DROP.test(String(entry.value))) entry.value = '';
  for (const entry of optional(optional(copy, 'squad_upgrade_ext'), 'upgrades')?.entries ?? []) if (COMPANION.test(String(entry.value))) entry.value = '';
  return copy;
}

module.exports = {config, toRef, toRelative, fileData, inScope, fullStrength, cellsFor, apply, strip, abilityRelative, removalRelative, markRelative, companionRelative};
