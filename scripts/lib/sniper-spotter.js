'use strict';
// The sniper's spotter (docs/sniper-spotter.md): the squad layer of the US sniper squads, and the
// rank-5 marker the veterancy layer adds to them. Settings: config/sniper-spotter.json.
//
// `apply(relative, data)`: a listed US sniper squad gets a second loadout row (the spotter, num 0,
// max 1; a building still makes the squad with both men, so the SCAR rule takes away a spotter it
// did not bring), loses its squad_reinforce_ext (so the Reinforce button never fills that row), and
// holds the Spotter button and the spotter's bonus among its squad abilities. Every build that writes
// a squad file applies it after the other squad layers (build-veterancy.js, build-squad-weapons.js,
// build-garrison-repair.js, build-elite-mortar.js); build-sniper-spotter.js --check verifies the
// listed squads.
// `rank5Marker(relative)`: the marker upgrade a listed squad's rank 5 adds (scripts/lib/veterancy.js),
// or null.
const assert = require('node:assert/strict');
const lib = require('./rgd-edit');

const config = lib.readConfig('sniper-spotter.json');
const optional = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const toRef = relative => relative.replace(/\.rgd$/, '.lua').replaceAll('/', '\\');
const SQUADS = new Set(config.squads);
const SPOTTER_ROW = 'unit_02';

const listed = relative => SQUADS.has(relative);
const rank5Marker = relative => listed(relative) ? toRef(config.markers.rank5) : null;
const abilityRefs = () => [toRef(config.button.ability), toRef(config.bonus.ability)];

// The layer, in place. Returns the report entry, or null for a squad out of scope.
function apply(relative, data) {
  if (!listed(relative)) return null;
  const row = lib.fieldAt(data, ['squad_loadout_ext', 'unit_list', SPOTTER_ROW]).value;
  const type = lib.field(row, 'type').value;
  assert(!optional(type, 'type'), `${relative}: ${SPOTTER_ROW} already names ${optional(type, 'type')}`);
  lib.setField(type, 'type', toRef(config.spotter.entity));
  lib.setField(row, 'num', 0);
  lib.setField(row, 'max', 1);
  const before = data.entries.length;
  data.entries = data.entries.filter(entry => entry.name !== 'squad_reinforce_ext');
  const removed = data.entries.length < before;
  const abilities = lib.fieldAt(data, ['squad_ability_ext', 'abilities']).value;
  for (const ref of abilityRefs()) {
    const free = abilities.entries.filter(entry => /^ability_\d+$/.test(entry.name) && entry.value === '')
      .sort((a, b) => a.name.localeCompare(b.name))[0];
    assert(free, `${relative}: no free squad ability slot`);
    free.value = ref;
  }
  return {relative, spotter_row: SPOTTER_ROW, reinforce_ext_removed: removed, abilities: abilityRefs()};
}

// Whether `data` (a squad file of the mod source) carries the layer.
function carries(relative, data) {
  const row = lib.fieldAt(data, ['squad_loadout_ext', 'unit_list', SPOTTER_ROW]).value;
  const abilities = (lib.fieldAt(data, ['squad_ability_ext', 'abilities']).value.entries ?? []).map(entry => entry.value);
  return optional(lib.field(row, 'type').value, 'type') === toRef(config.spotter.entity) && optional(row, 'num') === 0 &&
    optional(row, 'max') === 1 && !optional(data, 'squad_reinforce_ext') && abilityRefs().every(ref => abilities.includes(ref));
}

module.exports = {config, toRef, listed, rank5Marker, apply, carries, SPOTTER_ROW};
