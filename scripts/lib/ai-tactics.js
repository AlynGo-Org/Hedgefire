'use strict';
// The AI tactics layer (docs/ai-usage.md; config/ai-usage.json `tactics`): the orders the engine's tactic system can give
// for an AI player, switched off in the stock game's and Blitzkrieg's files (ai_tactic.priority -1).
// An order of config `orders.landings` or `orders.passes`, which the rule gives instead, is switched off the same way: its tactic can only fail.
// apply(relative, data): sets the listed ability's `ability_bag.ai_tactic` in place; the report entry, or null for a file
// it leaves alone. The callers: scripts/lib/blitzkrieg-source.js for Blitzkrieg's copies, build-elite-mortar.js for its
// barrage, build-ai-usage.js for the stock files. build-ai-usage.js --check verifies every listed ability.
const assert = require('node:assert/strict');
const lib = require('./rgd-edit');

const config = lib.readConfig('ai-usage.json');
const groups = new Map();
for (const group of config.tactics) {
  // A demand only orders a squad's tactics: a condition of Hedgefire's own stands in the filter (docs/ai-usage.md, "A condition is a filter").
  assert(!/^TacticDemand_Hedgefire/.test(group.set.tactic_demand ?? '') || /^TacticFilter_Hedgefire/.test(group.set.tactic_filter ?? ''), `config/ai-usage.json: ${group.set.tactic_demand} without a filter of its own refuses nothing`);
  for (const name of group.abilities) {
    const relative = `abilities/${name}.rgd`;
    assert(!groups.has(relative), `config/ai-usage.json: ${name} stands in two tactics`);
    groups.set(relative, group);
  }
}
for (const {ability} of [...config.orders.landings, ...config.orders.passes]) {
  assert(!groups.has(`abilities/${ability}.rgd`), `config/ai-usage.json: ${ability} has a tactic and is given by the rule`);
  groups.set(`abilities/${ability}.rgd`, {set: {priority: -1, tactic_demand: '', position_target_filter: ''}, classes: []});
}
const CLASSES = 7;  // tables\ai_tactic_class_table.lua: class_01 to class_07
const get = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;

function apply(relative, data) {
  const group = groups.get(relative);
  if (!group) return null;
  const tactic = get(get(data, 'ability_bag'), 'ai_tactic');
  assert(tactic, `${relative}: no ai_tactic`);
  const before = JSON.stringify(lib.canonical(tactic));
  for (const [field, value] of Object.entries(group.set)) lib.setField(tactic, field, value);
  const classes = lib.field(tactic, 'class_list').value;
  for (let i = 1; i <= CLASSES; i++) lib.setField(classes, `class_0${i}`, group.classes[i - 1] ? `ai_tactic_${group.classes[i - 1]}` : '');
  return JSON.stringify(lib.canonical(tactic)) === before ? null : {relative, ...group.set};
}

module.exports = {config, groups, apply};
