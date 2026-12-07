'use strict';
// Smart retreat: the engineer mark. Design: docs/smart-retreat.md ("Revision 2: the engine chooses the
// point"); settings: config/smart-retreat.json (`engineers`, written by build-smart-retreat.js).
//
// `apply(relative, data)`: the squad layer. An engineer squad's squad_retreat_ext.retreat_building_types
// gets its first unit type once more, in its first empty unit_typeNN. The engine reads the list up to
// its first empty entry (0x103A11D0), and a list holding one type twice is how the engine module's
// retreat choice (scripts/templates/retreat-target.asm) tells an engineer, which keeps the stock retreat
// to its HQ (owner, 2026-12-05). The stock matching (any type in common) is unchanged. Every build that
// writes a squad file applies it with the other squad layers: build-veterancy.js, build-squad-weapons.js,
// build-garrison-repair.js, build-elite-mortar.js and build-blitzkrieg-weapons.js to theirs,
// build-smart-retreat.js to the engineer squads no other build writes; `build-smart-retreat.js --check`
// verifies every engineer squad, and that no other squad holds a type twice.
const lib = require('./rgd-edit');

const config = lib.readConfig('smart-retreat.json');
const ENGINEERS = new Set(config.engineers);
const optional = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const slot = i => `unit_type${String(i).padStart(2, '0')}`;

// The retreat types as the engine reads them (unit_type00, 01, ... up to the first empty or missing
// entry), the list, and the name of its first empty entry (null when the list ends without one).
function retreatTypes(data) {
  const list = optional(optional(data, 'squad_retreat_ext'), 'retreat_building_types');
  const types = [];
  for (let i = 0; ; i++) {
    const entry = list?.entries?.find(e => e.name === slot(i));
    if (!entry || !entry.value) return {list, types, free: entry ? slot(i) : null};
    types.push(entry.value);
  }
}
// True when the list holds one type twice: the engineer mark.
const marked = data => {
  const {types} = retreatTypes(data);
  return new Set(types).size !== types.length;
};

function apply(relative, data) {
  if (!ENGINEERS.has(relative)) return null;
  if (marked(data)) return {relative, kind: 'engineer'};
  const {list, types, free} = retreatTypes(data);
  if (!types.length || !free) throw new Error(`${relative}: an engineer squad without a retreat type or an empty entry for the mark`);
  lib.setField(list, free, types[0]);
  return {relative, kind: 'engineer'};
}

module.exports = {ENGINEERS, retreatTypes, marked, apply};
