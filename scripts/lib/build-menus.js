'use strict';
// The build menus (docs/blitzkrieg-remaining.md, group 5; settings: config/defences-and-research.json menus): which menus a builder
// carries, and in which menus, how high, a thing that can be built stands. A menu shows eleven things and no more.
//
// apply(relative, data): a builder's menus and a structure's places as the settings name them, in the stock file or a copy; true when they
//   name the file. Applied twice it changes nothing more.
// types: Hedgefire's own menus: each an empty file of that name in type_construction, as the engine knows one (scripts/build-blitzkrieg-vehicles.js
//   writes them), for a menu of the stock game or of Blitzkrieg cannot hold what the builder needs apart.
// texts: the strings the menus name, in the range of the feature `defences` (scripts/lib/localization.js).
// files(): the stock files the settings name (a copy is the build's own).
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const lib = require('./rgd-edit');
const localization = require('./localization');

const config = lib.readConfig('defences-and-research.json').menus;
const TEXT = localization.firstId('defences');
const get = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;

function carry(relative, data, menus) {
  const table = lib.fieldAt(data, ['engineer_ext', 'construction_menus']).value;
  for (const [slot, menu] of Object.entries(menus)) {
    const node = get(table, `construction_menu_${String(slot).padStart(2, '0')}`);
    assert(node, `${relative}: no build menu slot ${slot}`);
    const held = get(node, 'construction_type');
    assert(menu.title === undefined ? held : held === '' || held === menu.type, `${relative}: build menu ${slot} holds ${held || 'nothing'}`);
    lib.setField(node, 'construction_type', menu.type);
    if (menu.title === undefined) continue;
    lib.setField(node, 'priority', menu.priority);
    const info = lib.field(node, 'ui_info').value;
    lib.setField(info, 'screen_name', TEXT + menu.title);
    lib.setField(info, 'help_text', TEXT + menu.help);
    lib.setField(info, 'icon_name', menu.icon);
  }
}

// The entries are read in the order of their numbers up to the first empty one, so that they are written without a gap (2026-12-23: a
// fifth entry behind two empty ones was in no menu).
function place(relative, data, menus) {
  const slots = lib.fieldAt(data, ['construction_ext', 'construction_menus']).value.entries.filter(entry => entry.value?.entries).sort((a, b) => (a.name < b.name ? -1 : 1));
  const held = new Map(slots.map(slot => [get(slot.value, 'construction_type'), get(slot.value, 'priority')]).filter(([type]) => type));
  for (const [type, priority] of Object.entries(menus)) {
    if (priority === null) held.delete(type);
    else held.set(type, priority);
  }
  assert(held.size <= slots.length, `${relative}: ${held.size} menus for ${slots.length} entries`);
  const wanted = [...held];
  slots.forEach((slot, i) => {
    const [type, priority] = wanted[i] ?? ['', 0];
    lib.setField(slot.value, 'construction_type', type);
    lib.setField(slot.value, 'priority', priority);
  });
}

function apply(relative, data) {
  const builder = config.builders[relative];
  const structure = config.structures[relative];
  if (builder) carry(relative, data, builder);
  if (structure) place(relative, data, structure);
  return Boolean(builder || structure);
}

module.exports = {config, types: config.types, texts: config.texts, apply, names: () => [...Object.keys(config.builders), ...Object.keys(config.structures)],
  files: () => [...Object.keys(config.builders), ...Object.keys(config.structures)].filter(relative => fs.existsSync(path.join(lib.vanilla, relative)))};
