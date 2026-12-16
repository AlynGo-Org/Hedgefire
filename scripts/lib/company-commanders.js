'use strict';
// Blitzkrieg's Company Commander trees (docs/company-commanders.md; settings: config/company-commanders.json): what
// is Hedgefire's own about them. The trees, their nodes and what the nodes open are copied by
// scripts/build-blitzkrieg-vehicles.js, whose copier, gates and stock scale they share; this library names them and
// changes the stock files around them.
//
// nodeArmy(upgrade): the army of a tree node (Blitzkrieg's path or its copy's) whose trees are built, else null: such a
//   node is Hedgefire's state, and a gate that names it stays; the nodes of the other armies' trees stand for their
//   doctrine until their trees come (config/blitzkrieg-vehicles.json commander_nodes).
// fromBlitzkrieg: the stock paths whose Blitzkrieg version the copies take, under the stock prefix: the trees, the
//   nodes, the army-wide abilities and config from_blitzkrieg.
// seeds(): per army, what the build copies: its trees (and with them their nodes), abilities and entities.
// stockFiles(resolvePath): the stock files this feature alone writes, changed: each army's race blueprint (its trees, the
//   army-wide abilities, the limit of command points) and the tuning table of the points' prices.
// regate(relative, data): a stock file of config regates: a requirement on a stock node names Blitzkrieg's node that
//   opens the same; null for another file. Applied by the build that writes the file (build-crew-flight.js the
//   howitzer, build-blitzkrieg-vehicles.js the rest).
// gateSquad(relative, data): a stock squad of config node_squads, which its building makes freely in the stock game and
//   Blitzkrieg behind a node (the M10, the Crocodile): the requirement of Blitzkrieg's version that names the nodes, in a
//   free slot; null for another file. Applied twice it changes nothing more. scripts/lib/blitzkrieg-vehicles.js calls it
//   in its apply, which every build that writes a squad runs.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./rgd-edit');

const config = lib.readConfig('company-commanders.json');
const COPIES = lib.readConfig('blitzkrieg-copies.json');
const LAYERS = COPIES.layers.map(layer => path.join(lib.kit, layer));
const get = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const toRef = relative => relative.replace(/\.rgd$/, '.lua').replaceAll('/', '\\');
const toRelative = ref => ref.replaceAll('\\', '/').replace(/\.lua$/, '.rgd').toLowerCase();
const stockHas = relative => fs.existsSync(path.join(lib.vanilla, relative));
const copyPath = relative => stockHas(relative)
  ? path.posix.join(path.posix.dirname(relative), COPIES.stock_prefix + path.posix.basename(relative)) : relative;
const blitzkrieg = relative => {
  const file = LAYERS.map(layer => path.join(layer, relative)).find(name => fs.existsSync(name));
  return file ? lib.parse(fs.readFileSync(file)).gameData : null;
};

const armies = Object.entries(config.armies);
const patterns = armies.flatMap(([army, spec]) => spec.companies.map(company => ({army, pattern: new RegExp(config.node_pattern.replace('%s', company))})));
const nodeArmy = upgrade => patterns.find(item => item.pattern.test(upgrade))?.army ?? null;
const treeOf = company => `commander_tree/${company}_tree.rgd`;
// The nodes of a tree, in its rows; a slot that names no file (the Royal Canadian Artillery's seventeenth) is none.
function nodesOf(company) {
  const bag = get(blitzkrieg(treeOf(company)), 'commander_tree_bag');
  return bag.entries.filter(entry => /^upgrade_row\d\d_col\d\d$/.test(entry.name) && entry.value)
    .map(entry => ({slot: entry.name, upgrade: toRelative(entry.value)})).filter(node => blitzkrieg(node.upgrade))
    .sort((a, b) => (a.slot < b.slot ? -1 : 1));
}
const seeds = () => armies.map(([army, spec]) => ({army, trees: spec.companies.map(treeOf),
  nodes: spec.companies.flatMap(company => nodesOf(company).map(node => node.upgrade)), abilities: spec.abilities, entities: spec.entities}));
const fromBlitzkrieg = [...new Set(armies.flatMap(([, spec]) => [...spec.companies.map(treeOf),
  ...spec.companies.flatMap(company => nodesOf(company).map(node => node.upgrade)), ...spec.abilities, ...spec.from_blitzkrieg]))].filter(stockHas);

const stockData = relative => structuredClone(lib.parse(lib.readVanilla(relative)).gameData);
function stockFiles() {
  const files = [];
  for (const [army, spec] of armies) {
    const data = stockData(spec.race);
    const bag = lib.field(data, 'race_bag').value;
    const trees = bag.entries.filter(entry => /^company_commander_tree_\d+$/.test(entry.name));
    for (const company of spec.companies) {
      const slot = trees.find(entry => toRelative(entry.value) === treeOf(company));
      assert(slot, `${spec.race}: no commander tree ${company}`);
      slot.value = toRef(copyPath(treeOf(company)));
    }
    const table = lib.field(bag, 'abilities').value;
    const slots = table.entries.filter(entry => /^ability_\d+$/.test(entry.name)).sort((a, b) => Number(a.name.slice(8)) - Number(b.name.slice(8)));
    for (const gone of spec.stock_abilities) {
      const slot = slots.find(entry => toRelative(entry.value) === gone);
      assert(slot, `${spec.race}: no army-wide ability ${gone}`);
      slot.value = '';
    }
    for (const ability of spec.abilities) {
      const free = slots.find(entry => entry.value === '');
      assert(free, `${army}: no free slot for ${ability}`);
      free.value = toRef(copyPath(ability));
    }
    lib.setField(lib.field(bag, 'resource_max_cap').value, 'command', config.command_limit);
    files.push({relative: spec.race, data});
  }
  const data = stockData(config.tuning.file);
  const route = config.tuning.table.split('.');
  const table = lib.fieldAt(data, route).value;
  const theirs = route.reduce(get, blitzkrieg(config.tuning.file));
  for (const entry of table.entries) if (typeof entry.value === 'number') entry.value = get(theirs, entry.name);
  files.push({relative: config.tuning.file, data});
  return files;
}

const regates = new Map(armies.flatMap(([, spec]) => Object.entries(spec.regates)));
function regate(relative, data) {
  const map = regates.get(relative);
  if (!map) return null;
  let moved = 0;
  (function walk(table) {
    for (const entry of table.entries ?? []) {
      if (entry.value?.entries) walk(entry.value);
      else if (entry.name === 'upgrade_name' && typeof entry.value === 'string' && entry.value) {
        const named = toRelative(entry.value);
        const target = map[named] ?? (Object.values(map).map(copyPath).includes(named) ? named : null);
        if (!target) continue;
        entry.value = toRef(map[named] ? copyPath(target) : named);
        moved++;
      }
    }
  })(data);
  assert(moved, `${relative}: asks for no stock node of config regates`);
  return {relative, kind: 'commander node'};
}

const nodeSquads = new Set(armies.flatMap(([, spec]) => spec.node_squads));
const namesNode = table => (table.entries ?? []).some(entry => entry.value?.entries ? namesNode(entry.value)
  : typeof entry.value === 'string' && /\.lua$/.test(entry.value) && nodeArmy(toRelative(entry.value)) !== null);
function gateSquad(relative, data) {
  if (!nodeSquads.has(relative)) return null;
  const requirements = lib.fieldAt(data, ['squad_requirement_ext', 'requirement_table']).value;
  const slots = requirements.entries.filter(entry => /^required_\d+$/.test(entry.name)).sort((a, b) => (a.name < b.name ? -1 : 1));
  if (slots.some(entry => namesNode(entry.value))) return {relative, kind: 'commander node'};
  const theirs = get(get(blitzkrieg(relative), 'squad_requirement_ext'), 'requirement_table');
  const gates = theirs.entries.filter(entry => entry.value?.entries && namesNode(entry.value)).map(entry => structuredClone(entry.value));
  assert(gates.length, `${relative}: Blitzkrieg's version asks for no node`);
  for (const gate of gates) {
    (function walk(table) {
      for (const entry of table.entries ?? []) {
        if (entry.value?.entries) walk(entry.value);
        else if (typeof entry.value === 'string' && /\.lua$/.test(entry.value) && nodeArmy(toRelative(entry.value))) entry.value = toRef(copyPath(toRelative(entry.value)));
      }
    })(gate);
    const free = slots.find(entry => entry.value.reference === 'requirements\\required_none.lua');
    assert(free, `${relative}: no free requirement slot`);
    free.value = gate;
  }
  return {relative, kind: 'commander node'};
}

module.exports = {gateSquad, nodeSquadFiles: () => [...nodeSquads].sort(), config, nodeArmy, nodesOf, treeOf, seeds, fromBlitzkrieg, stockFiles, regate, regateFiles: () => [...regates.keys()].sort(), copyPath};
