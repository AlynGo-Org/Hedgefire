'use strict';
// The seat and the experience of Blitzkrieg's Tank Commander (docs/tank-commander.md; settings:
// config/tank-commander.json). His four squads are Blitzkrieg's, copied and placed as its vehicles are
// (config/blitzkrieg-vehicles.json crew_squads); this layer is the rest of it.
//
// apply(relative, data): one file in place, or null for a file it does not touch:
// - a stock vehicle of `seats`: Blitzkrieg's hold extension, which takes a commander alone ('seat', 'hatch'; a
//   hatch without the crew extension that shows him gets Blitzkrieg's), or his hold type beside a transport's
//   own ('passenger');
// - a stock squad of `sharing`: the experience it shares with him;
// - in an army of `army_sharing`, his squad takes the kind of experience the army's stock vehicles share, and a
//   copy of Blitzkrieg's that shares Blitzkrieg's kind shares as they do.
// Applied twice it changes nothing more, so a check may apply it to the built file and compare.
// scripts/lib/blitzkrieg-vehicles.js calls it first in its own apply, which every build that writes a squad or a
// copy runs, and lists `files` among its layer files: scripts/build-blitzkrieg-vehicles.js writes those no other
// build writes (every entity) and verifies them all.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./rgd-edit');
const {hash} = require(path.join(lib.places.tools, 'rgd-suite/bundled/rgd-tools/dist/hash'));

const config = lib.readConfig('tank-commander.json');
const LAYERS = lib.readConfig('blitzkrieg-copies.json').layers.map(layer => path.join(lib.kit, layer));
const get = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const toRef = relative => relative.replace(/\.rgd$/, '.lua').replaceAll('/', '\\');
const toRelative = ref => ref.replaceAll('\\', '/').replace(/\.lua$/, '.rgd').toLowerCase();
const TYPE = toRef(config.veterancy_type);
const HOLD = toRef(config.hold_type);
// The actions that show him in the hatch: the model's state and the crew member.
const SHOWING = ['action\\ability_action\\animator_set_state.lua', 'action\\critical_action\\apply_crew_action.lua'];
const NO_ACTION = /\\no_action\.lua$/;

const blitzkrieg = relative => {
  const file = LAYERS.map(layer => path.join(layer, relative)).find(name => fs.existsSync(name));
  assert(file, `${relative}: not in Blitzkrieg's attribute layers`);
  return lib.parse(fs.readFileSync(file)).gameData;
};
const exists = relative => [lib.source, lib.vanilla].some(root => fs.existsSync(path.join(root, relative)));
const addExtension = (data, name, value) => data.entries.push({name, hash: hash(name), type: 100, value});

// Blitzkrieg's extension with every name Hedgefire lacks emptied (the hold extensions name an upgrade no file holds,
// axis_stug_top_mg42: Blitzkrieg's own data error, config/blitzkrieg-vehicles.json drop); `brought` are files the
// vehicles build copies for this layer.
const brought = new Set([config.hold_type, config.veterancy_type, 'slot_item/tank_commander_barrage.rgd']);
function extension(relative, name) {
  const found = structuredClone(get(blitzkrieg(relative), name));
  assert(found, `${relative}: Blitzkrieg's has no ${name}`);
  (function walk(table) {
    for (const entry of table.entries ?? []) {
      if (entry.value?.entries) walk(entry.value);
      else if (entry.name !== '$REF' && typeof entry.value === 'string' && /\.lua$/i.test(entry.value)
        && !exists(toRelative(entry.value)) && !brought.has(toRelative(entry.value))) entry.value = '';
    }
  })(found);
  return found;
}

function seat(relative, data, kind) {
  const hold = get(data, 'hold_ext');
  if (kind === 'passenger') {
    assert(hold, `${relative}: no transport`);
    const types = get(hold, 'acceptable_types');
    if (types.entries.some(entry => entry.value === HOLD)) return;
    const free = types.entries.filter(entry => entry.value === '').sort((a, b) => (a.name < b.name ? -1 : 1))[0];
    assert(free, `${relative}: no free acceptable type`);
    free.value = HOLD;
    return;
  }
  if (hold) {
    assert(get(hold, 'acceptable_types').entries.some(entry => entry.value === HOLD), `${relative}: a transport; config seats calls it ${kind}`);
    return;
  }
  const taken = extension(relative, 'hold_ext');
  const actions = get(taken, 'on_loaded_hold_actions');
  const none = actions.entries.find(entry => NO_ACTION.test(entry.value?.reference ?? ''));
  const showing = actions.entries.filter(entry => SHOWING.includes(entry.value?.reference));
  if (kind === 'hatch') assert.equal(showing.length, 2, `${relative}: Blitzkrieg's shows no commander in the hatch`);
  else for (const entry of showing) entry.value = structuredClone(none.value);
  addExtension(data, 'hold_ext', taken);
  if (kind === 'hatch' && !get(data, 'crew_ext')) addExtension(data, 'crew_ext', extension(relative, 'crew_ext'));
}

const typeOf = extensionTable => get(extensionTable, 'shared_veterancy_type')?.reference;
const typeNode = () => ({entries: [{...lib.instance('type_veterancy\\no_sharing.lua').entries[0], value: TYPE}], reference: TYPE});
const armyOf = relative => /^sbps\/races\/([^/]+)\//.exec(relative)?.[1];
const stockExtension = (squad, name) => get(lib.parse(lib.readVanilla(squad)).gameData, name);

function share(relative, data) {
  const army = armyOf(relative);
  const stock = config.army_sharing[army];
  const own = get(data, 'squad_shared_veterancy_ext');
  if (config.commanders[relative]) {
    if (!stock) return false;
    const kind = get(stockExtension(stock, 'squad_shared_veterancy_ext'), 'shared_veterancy_type');
    lib.replaceNode(lib.field(data, 'squad_veterancy_ext').value, 'shared_veterancy_type', structuredClone(kind));
    return true;
  }
  if (stock && own && typeOf(own) === TYPE) {
    lib.field(data, 'squad_shared_veterancy_ext').value = structuredClone(stockExtension(stock, 'squad_shared_veterancy_ext'));
    return true;
  }
  const numbers = config.sharing[relative];
  if (!numbers) return false;
  assert(!own || typeOf(own) === TYPE, `${relative}: shares ${typeOf(own)} already`);
  if (!own) addExtension(data, 'squad_shared_veterancy_ext', lib.instance('sbpextensions\\squad_shared_veterancy_ext.lua'));
  const table = lib.field(data, 'squad_shared_veterancy_ext').value;
  lib.replaceNode(table, 'shared_veterancy_type', typeNode());
  lib.setField(table, 'multiplier_pct_self', 1);
  lib.setField(table, 'multiplier_pct_share', Math.fround(numbers.share));
  lib.setField(table, 'radius', numbers.radius);
  return true;
}

function apply(relative, data) {
  const kind = config.seats[relative];
  if (kind) {
    assert(['seat', 'hatch', 'passenger'].includes(kind), `${relative}: config seats ${kind}`);
    seat(relative, data, kind);
    return {relative, kind: 'commander seat', seat: kind};
  }
  if (relative.startsWith('sbps/') && share(relative, data)) return {relative, kind: 'commander experience'};
  return null;
}

// The stock files of the layer (his squads and Blitzkrieg's copies are the vehicles build's own).
const files = () => [...Object.keys(config.seats), ...Object.keys(config.sharing)].sort();

module.exports = {config, apply, files};
