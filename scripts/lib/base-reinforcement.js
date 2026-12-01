'use strict';
// Base reinforcement: the HQ layer. Design: docs/base-reinforcement.md; numbers:
// config/base-reinforcement.json.
//
// `applyHq(relative, data)` offers the army's Replacement Depot at one HQ: it puts the upgrade in the
// first free `upgrade_ext.standard_upgrades` slot. Every build that writes an HQ file applies it
// before encoding, so an HQ that two features change carries both: build-garrison-repair.js applies
// it to the HQs it writes, build-base-reinforcement.js writes the HQs no other feature writes, and
// `build-base-reinforcement.js --check` verifies every HQ file in the mod source (as
// scripts/lib/veterancy.js does for squads).
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./rgd-edit');

const config = JSON.parse(fs.readFileSync(path.join(lib.kit, 'config/base-reinforcement.json'), 'utf8'));
const MAIN_HQ = /^ebps\/races\/(allies|axis|axis_panzer_elite)\/buildings\/hq(?!_wreck)[^/]*\.rgd$/;

const armyOf = relative => /^ebps\/races\/([^/]+)\//.exec(relative)?.[1];
const isHq = relative => MAIN_HQ.test(relative) || config.hqs.british.includes(relative);
const luaRef = relative => relative.replace(/\.rgd$/, '.lua').replaceAll('/', '\\');
const upgradeRef = army => luaRef(config.armies[army].upgrade);
const UPGRADE_REFS = new Set(Object.keys(config.armies).map(upgradeRef));
const optional = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const slotNumber = name => Number(/^upgrade_(\d+)$/.exec(name ?? '')?.[1]);

// Adds the army's upgrade to one HQ's attribute data in place; returns the slot used, or null for
// a file that is not an HQ.
function applyHq(relative, data) {
  if (!isHq(relative)) return null;
  const ref = upgradeRef(armyOf(relative));
  const slots = lib.fieldAt(data, ['upgrade_ext', 'standard_upgrades']).value.entries.filter(e => slotNumber(e.name));
  assert(!slots.some(slot => slot.value === ref), `${relative}: already offers ${ref}`);
  const free = slots.filter(slot => slot.value === '').sort((x, y) => slotNumber(x.name) - slotNumber(y.name))[0];
  assert(free, `${relative}: no free upgrade slot`);
  free.value = ref;
  return free.name;
}

// A copy of the data without this layer (for --check).
function strip(data) {
  const copy = structuredClone(data);
  for (const slot of optional(optional(copy, 'upgrade_ext'), 'standard_upgrades')?.entries ?? []) {
    if (UPGRADE_REFS.has(slot.value)) slot.value = '';
  }
  return copy;
}

module.exports = {config, isHq, armyOf, upgradeRef, applyHq, strip};
