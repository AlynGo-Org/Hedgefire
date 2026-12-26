'use strict';
// What a player of each army can reach in the mod (docs/ai-usage.md), found by walking the race blueprint and the army's
// buildings through every file they name; the requirements, the rebuilt wrecks and the campaign's files aside.
// inventory(race) -> {makers, units, builds, research, packages, abilities}: lists of attribute files; makers, what makes squads; abilities per squad, every order it
// and its soldiers have (always-on effects aside), isMark(ability) telling Hedgefire's own marks and page buttons apart.
// Used by scripts/list-ai-content.js (the watch's lists) and scripts/build-ai-usage.js (the AI's orders).
const fs = require('node:fs');
const path = require('node:path');
const lib = require('./rgd-edit');

const RACES = {allies: 'allied_rifle_company', allies_commonwealth: 'allied_commonwealth', axis: 'axis_infantry_company', axis_panzer_elite: 'axis_panzer_elite'};
const ROOTS = [lib.source, lib.vanilla];
// The campaign's and other modes' files, the captured weapons' crews, what only shows another page or face.
const SKIP = /_sp_|\/sp_|_sp\.|\/sp\/|trun_|_trun|villers_|la_fiere|campaign|stonne|hells_highway|caen|_wreck|test_|noreqs|starting|heavy_weapon_capture|hq_\d|hedgefire_sw_/;
const MARKS = /weapons_page|hedgefire_weapon|hedgefire_drop|hedgefire_squad|_remove\b|_remove_|submenue|facing_|lock_out|antispam|garrison|_setup|_unsetup|_mark\b|toggle_off/;
const SKIP_FIELDS = /requirement|rebuilt_squad|retreat_building|type_name|ambient_building|modifiers/;

const get = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const at = (table, route) => route.split('.').reduce(get, table);
const toRelative = ref => ref.replaceAll('\\', '/').replace(/\.lua$/i, '.rgd').toLowerCase();
const cache = new Map();
function read(relative) {
  if (!cache.has(relative)) {
    const file = ROOTS.map(root => path.join(root, relative)).find(name => fs.existsSync(name));
    cache.set(relative, file ? lib.parse(fs.readFileSync(file)).gameData : null);
  }
  return cache.get(relative);
}
// Every blueprint a file names: [field path, file].
const named = new Map();
function refs(relative) {
  if (!named.has(relative)) {
    const found = [];
    (function walk(table, route) {
      for (const entry of table?.entries ?? []) {
        if (entry.value?.entries) walk(entry.value, `${route}.${entry.name}`);
        else if (entry.name !== '$REF' && typeof entry.value === 'string' && /\.lua$/i.test(entry.value)) found.push([`${route}.${entry.name}`, toRelative(entry.value)]);
      }
    })(read(relative), '');
    named.set(relative, found);
  }
  return named.get(relative);
}
const buildingsOf = race => [...new Set(ROOTS.flatMap(root => {
  const folder = path.join(root, 'ebps/races', race, 'buildings');
  return fs.existsSync(folder) ? fs.readdirSync(folder).filter(name => name.endsWith('.rgd')).map(name => `ebps/races/${race}/buildings/${name}`.toLowerCase()) : [];
}))].filter(relative => !SKIP.test(relative));

function inventory(race) {
  const reached = new Set([`racebps/${RACES[race]}.rgd`, ...buildingsOf(race)]);
  for (const relative of reached) {  // a Set's walk meets what is added on the way
    for (const [field, target] of refs(relative)) {
      if (!/^(sbps|ebps|abilities|upgrade|commander_tree|slot_item)\//.test(target) || SKIP.test(target) || SKIP_FIELDS.test(field) || !read(target)) continue;
      const other = /^ebps\/races\/(\w+)\/buildings\//.exec(target);
      if (!other || other[1] === race) reached.add(target);
    }
  }
  const all = [...reached].sort();
  const entities = all.filter(relative => relative.startsWith('ebps/'));
  const units = new Set();
  const research = new Set();
  for (const relative of entities) {
    for (const [field, target] of refs(relative)) {
      if (!reached.has(target) || MARKS.test(target)) continue;
      if (/^\.spawner_ext\./.test(field) && target.startsWith('sbps/')) units.add(target);
      if (/^\.upgrade_ext\./.test(field) && target.startsWith('upgrade/')) research.add(target);
    }
  }
  const squads = all.filter(relative => relative.startsWith('sbps/') && !/hedgefire_weapons\//.test(relative));
  const abilities = {};
  const packages = new Set();
  const order = relative => at(read(relative), 'ability_bag.activation') !== 'always_on';
  for (const squad of squads) {
    const men = new Set();
    for (const row of at(read(squad), 'squad_loadout_ext.unit_list')?.entries ?? []) {
      const type = at(row.value, 'type.type');
      if (type && read(toRelative(type))) men.add(toRelative(type));
    }
    for (const [field, target] of refs(squad)) if (/^\.squad_upgrade_ext\./.test(field) && reached.has(target) && target.startsWith('upgrade/') && !MARKS.test(target)) packages.add(target);
    const orders = [squad, ...men].flatMap(relative => refs(relative).filter(([field, target]) => /^\.(squad_)?ability_ext\./.test(field) && target.startsWith('abilities/') && read(target) && order(target)).map(([, target]) => target));
    if (orders.length) abilities[squad] = [...new Set(orders)].sort();
  }
  const builds = buildingsOf(race).filter(relative => get(read(relative), 'construction_ext') && !(get(get(read(relative), 'spawner_ext'), 'squad_table')?.entries ?? []).some(entry => typeof entry.value === 'string' && entry.value.endsWith('.lua')) && !get(read(relative), 'territory_ext_none'));
  const makers = entities.filter(relative => refs(relative).some(([field, target]) => /^\.spawner_ext\.squad_table\./.test(field) && target.startsWith('sbps/')));
  return {makers, units: [...units].filter(relative => !/hedgefire_weapons\//.test(relative)).sort(), builds, research: [...research].sort(), packages: [...packages].sort(), abilities};
}

const isMark = relative => MARKS.test(relative);

module.exports = {RACES, read, at, refs, inventory, isMark};
