'use strict';
// Garrison occupants: a structure layer and a squad layer (docs/garrison-occupants.md; settings
// config/garrison-occupants.json).
//
// isStructure(data): a structure infantry enter by command (config structures.rule); the vehicles layout keeps its
// Unload cell free (scripts/lib/blitzkrieg-vehicles.js).
// apply(relative, data): the structure layer, one entity blueprint in place, or null for a file it does not touch.
// Such a structure (read from the stock file) gets hold_ext.use_building_target_scan_radius off, so that it looks for
// its occupants' targets as far as their farthest weapon reaches instead of as far as it sees itself (a house 50 m);
// a house (one under ebps/environment/ whose unit types include ambient_building) and a headquarters (unit type hq)
// get hold_ext.num_slots twice the stock value, their squad slots kept. A hold's on-load modifiers act on the structure itself, not on its occupants
// (garrison_occupants run 20261211T091927Z), so the height's 10 % is the squad layer's.
// strip(relative, data): the structure without the layer: the stock scan flag and soldier slots.
//
// applySquad(relative, data): the squad layer, one squad blueprint in place, or null. A squad that can be held
// (squad_holdable_ext, config squads.rule) gets the height ability (config height.ability, written by
// build-garrison-occupants.js) in the first free entry of squad_ability_ext.abilities: hidden, always on,
// enabled in a hold, its usage requirement garrisoned, it gives each soldier sight x1.1 and weapon range x1.1 on
// each infantry hardpoint while the squad is inside a structure, as the garrison repair crew's always-on
// abilities act there (config/garrison-repair.json, crew). It is the last squad layer.
// stripSquad(data): the squad without the ability. carriesSquad(data): it holds the ability exactly once.
//
// Every build that writes one of these files applies them before encoding: build-garrison-repair.js (structures,
// houses and its squads), build-base-reinforcement.js (the campaign Panzer Elite HQ), the squad writers
// (build-veterancy.js, build-squad-weapons.js, build-elite-mortar.js, build-infantry-behaviour.js,
// build-weapon-production.js, build-blitzkrieg-vehicles.js, build-smart-retreat.js, and
// scripts/lib/blitzkrieg-source.js for Blitzkrieg's copies), scripts/build-garrison-occupants.js the rest; its
// --check verifies every one in the mod source.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./rgd-edit');

const config = lib.readConfig('garrison-occupants.json');
const get = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const toRef = relative => relative.replace(/\.rgd$/, '.lua').replaceAll('/', '\\');
const HEIGHT_REF = toRef(config.height.ability);

function unitTypes(data) {
  return (get(get(data, 'type_ext'), 'unit_type_list')?.entries ?? [])
    .map(entry => entry.value).filter(value => typeof value === 'string' && value !== '' && !value.endsWith('.lua'));
}
// A structure infantry enter by command (config structures.rule).
function isStructure(data) {
  const hold = get(data, 'hold_ext');
  if (!hold || !(get(hold, 'num_slots') > 0) || get(hold, 'disallow_load_command') !== false) return false;
  const types = unitTypes(data);
  return types.some(type => config.structures.unit_types.includes(type)) && !types.some(type => config.structures.excluded_unit_types.includes(type));
}
const isHouse = (relative, data) => relative.startsWith('ebps/environment/') && isStructure(data) && unitTypes(data).includes('ambient_building');
const isHeadquarters = data => isStructure(data) && unitTypes(data).includes(config.headquarters.unit_type);

const stockCache = new Map();
function stock(relative) {
  if (!stockCache.has(relative)) {
    const filename = path.join(lib.vanilla, relative);
    stockCache.set(relative, fs.existsSync(filename) ? lib.parse(fs.readFileSync(filename)).gameData : null);
  }
  return stockCache.get(relative);
}

// A structure copied from Blitzkrieg (the slit trench and the fortified observation post of the US commander trees:
// docs/company-commanders.md), which no stock file has: its occupants fight at their own range too, its places are
// Blitzkrieg's.
function applyCopy(relative, data) {
  if (stock(relative) || !isStructure(data)) return null;
  lib.setField(lib.field(data, 'hold_ext').value, 'use_building_target_scan_radius', config.occupants.use_building_target_scan_radius);
  return {relative, kind: 'copy', slots: get(get(data, 'hold_ext'), 'num_slots')};
}
function apply(relative, data) {
  const original = stock(relative);
  if (!original) return applyCopy(relative, data);
  if (!isStructure(original)) return null;
  const hold = lib.field(data, 'hold_ext').value;
  lib.setField(hold, 'use_building_target_scan_radius', config.occupants.use_building_target_scan_radius);
  const kind = isHouse(relative, original) ? 'house' : isHeadquarters(original) ? 'headquarters' : 'other';
  const times = {house: config.houses.slots_times, headquarters: config.headquarters.slots_times, other: 1}[kind];
  lib.setField(hold, 'num_slots', get(get(original, 'hold_ext'), 'num_slots') * times);
  return {relative, kind, slots: get(hold, 'num_slots')};
}

function strip(relative, data) {
  const original = stock(relative);
  if (!original || !isStructure(original)) return data;
  const hold = lib.field(data, 'hold_ext').value;
  for (const name of ['use_building_target_scan_radius', 'num_slots']) lib.setField(hold, name, get(get(original, 'hold_ext'), name));
  return data;
}

// --- The squad layer ---------------------------------------------------------------------------------
const squadInScope = data => Boolean(get(data, 'squad_holdable_ext')) && Boolean(get(get(data, 'squad_ability_ext'), 'abilities'));
const abilityEntries = data => (get(get(data, 'squad_ability_ext'), 'abilities')?.entries ?? []).filter(entry => entry.name.startsWith('ability_'));

function stripSquad(data) {
  for (const entry of abilityEntries(data)) if (entry.value === HEIGHT_REF) entry.value = '';
  return data;
}

function applySquad(relative, data) {
  if (!relative.startsWith('sbps/') || !squadInScope(data)) return null;
  stripSquad(data);
  const free = abilityEntries(data).filter(entry => entry.value === '').sort((a, b) => a.name.localeCompare(b.name))[0];
  assert(free, `${relative}: no free squad ability slot for ${HEIGHT_REF}`);
  free.value = HEIGHT_REF;
  return {relative, slot: free.name};
}

const carriesSquad = data => abilityEntries(data).filter(entry => entry.value === HEIGHT_REF).length === 1;

// Every stock structure the structure layer touches, as relative paths.
function layerFiles() {
  const found = [];
  const walk = dir => {
    for (const entry of fs.readdirSync(dir, {withFileTypes: true})) {
      const filename = path.join(dir, entry.name);
      if (entry.isDirectory()) walk(filename);
      else if (entry.name.endsWith('.rgd')) {
        const relative = path.relative(lib.vanilla, filename).split(path.sep).join('/');
        const data = stock(relative);
        if (data && isStructure(data)) found.push(relative);
      }
    }
  };
  walk(path.join(lib.vanilla, 'ebps'));
  return found.sort();
}

module.exports = {config, HEIGHT_REF, isStructure, isHouse, apply, strip, squadInScope, applySquad, stripSquad, carriesSquad, layerFiles};
