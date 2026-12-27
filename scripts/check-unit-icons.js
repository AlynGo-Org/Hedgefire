'use strict';
// Check that no two units a player can make show one icon, and that each has its sign on the map and in the selection, which the engine finds by the icon's name
// (docs/unit-icons.md; config/unit-icons.json). Read from the workspace over the stock data: every squad a building or an ability of an army makes in
// skirmish, grouped by the icon of its button.
//   node scripts/check-unit-icons.js
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const lib = require('./lib/rgd-edit');
const {config} = require('./lib/unit-icons');
const {filesUnder: filesIn, stockFiles} = require('./lib/game-files');

const ARMIES = ['allies', 'allies_commonwealth', 'axis', 'axis_panzer_elite'];
const TEXTURES = path.join(require('./lib/places').source, 'Hedgefire/Data/art/ui/ingame');
// The campaign's blueprints, which no skirmish army makes, and the weapon shops' stand-ins, whose
// buttons show weapons.
const CAMPAIGN = /(^|_)sp(_|$)/, STAND_IN = /hedgefire_weapons/;

const value = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const relativeOf = reference => reference.replaceAll('\\', '/').replace(/\.lua$/, '.rgd');
const cache = new Map();

function read(relative) {
  if (!cache.has(relative)) {
    const file = [lib.source, lib.vanilla].map(root => path.join(root, relative)).find(fs.existsSync);
    cache.set(relative, file ? lib.parse(fs.readFileSync(file)).gameData : null);
  }
  return cache.get(relative);
}

function filesUnder(folder) {
  const found = new Set();
  for (const root of [lib.vanilla, lib.source]) {
    const top = path.join(root, folder);
    if (!fs.existsSync(top)) continue;
    for (const name of fs.readdirSync(top, {recursive: true})) {
      if (name.endsWith('.rgd')) found.add(`${folder}/${name.replaceAll('\\', '/')}`);
    }
  }
  return [...found].sort();
}

function strings(table, found = []) {
  for (const entry of table?.entries ?? []) {
    if (entry.value?.entries) strings(entry.value, found);
    else if (typeof entry.value === 'string') found.push(entry.value);
  }
  return found;
}

// squad file -> the buildings and abilities that make it
function made() {
  const makers = new Map();
  const add = (reference, maker) => {
    if (!/^sbps[\\/]races[\\/]/.test(reference)) return;
    const squad = relativeOf(reference);
    makers.set(squad, (makers.get(squad) ?? new Set()).add(maker));
  };
  const skip = file => CAMPAIGN.test(path.basename(file, '.rgd')) || file.includes('/sp/');
  for (const army of ARMIES) {
    for (const file of filesUnder(`ebps/races/${army}`).filter(file => !skip(file))) {
      for (const reference of strings(value(value(read(file), 'spawner_ext'), 'squad_table'))) add(reference, path.basename(file, '.rgd'));
    }
  }
  for (const file of filesUnder('abilities').filter(file => !skip(file))) {
    for (const reference of strings(read(file))) add(reference, `ability ${path.basename(file, '.rgd')}`);
  }
  return makers;
}

const groups = new Map();
for (const [squad, makers] of made()) {
  const name = path.basename(squad, '.rgd'), army = squad.split('/')[2], data = read(squad);
  if (!data || !ARMIES.includes(army) || CAMPAIGN.test(name) || STAND_IN.test(name)) continue;
  const icon = value(value(data, 'squad_ui_ext'), 'icon_name')?.toLowerCase();
  if (!icon) continue;
  const key = `${army} ${icon.split('\\').at(-1)}`;
  groups.set(key, [...groups.get(key) ?? [], {name, makers: [...makers]}]);
}

const failures = [], used = new Set();
const check = (condition, message) => { if (!condition) failures.push(message); };
for (const [key, squads] of groups) {
  if (squads.length < 2) continue;
  const same = config.same_unit[key] ?? [];
  used.add(key);
  const other = squads.filter(squad => !same.includes(squad.name));
  check(!other.length, `${key}: shown by ${squads.map(squad => `${squad.name} (${squad.makers.join(', ')})`).join(' and ')}, not listed as one unit`);
  for (const name of same) check(squads.some(squad => squad.name === name), `${key}: ${name} is listed as the same unit but shows another icon or is not made`);
}
for (const key of Object.keys(config.same_unit)) check(used.has(key), `${key}: listed, but no two squads show it`);
for (const [squad, icon] of Object.entries(config.squads)) {
  check(value(value(read(squad), 'squad_ui_ext'), 'icon_name') === icon, `${squad} does not show ${icon}`);
}
for (const icon of Object.keys(config.drawn)) {
  check(Object.values(config.squads).some(shown => shown.endsWith(`\\${icon}`)) || [...groups.keys()].some(key => key.endsWith(` ${icon}`)), `${icon} is drawn but no unit shows it`);
  for (const file of [`units/${icon}`, `portraits/${icon}_portrait`, `symbols/${icon}_symbol`]) {
    check(fs.existsSync(path.join(TEXTURES, `${file}.rgt`)), `${file}.rgt is missing`);
  }
}
// A unit without its sign shows an empty shield in the selection (the Jagdtiger and the Wirbelwind, whose icons are an ability's and an upgrade's, until 2026-12-26).
// A bought weapon lies on the ground at once and is never selected.
const mine = new Set(filesIn(TEXTURES)), stock = stockFiles();
for (const [key, squads] of groups) {
  const shown = squads.filter(squad => !squad.name.startsWith('hedgefire_weapon_'));
  const sign = `symbols/${key.slice(key.indexOf(' ') + 1).split('/').at(-1)}_symbol.rgt`;
  if (shown.length) check(mine.has(sign) || stock.paths.has(`art/ui/ingame/${sign}`), `${key}: no ${sign}, the sign of ${shown.map(squad => squad.name).join(', ')}`);
}
assert(groups.size > 100, 'the scan found too few units to mean anything');
console.log(JSON.stringify({ok: !failures.length, icons: groups.size, shared_by_one_unit: used.size, failures}, null, 1));
process.exitCode = failures.length ? 1 : 0;
