'use strict';
// What an AI player of each army could make, buy and order in the mod (docs/ai-usage.md), for the case that watches what
// it does with it, tests/runtime/cases/ai_usage.scar: the lists between that file's two marks.
//
//   node scripts/list-ai-content.js --write   write the lists into the case
//   node scripts/list-ai-content.js --check   verify them
//
// Per army, found by walking its race blueprint and its buildings through every file they name (the requirements, the
// rebuilt wrecks and the campaign's files aside):
// - units: the squads its buildings and trucks make;
// - builds: the defences and posts (entities its squads build that make nothing);
// - research: the upgrades its buildings sell;
// - packages: the upgrades its squads buy;
// - abilities: per squad, the orders it and its soldiers have; always-on effects and Hedgefire's own marks aside.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./lib/rgd-edit');

const args = process.argv.slice(2);
assert(args.length === 1 && ['--write', '--check'].includes(args[0]), 'Use --write or --check');
const CASE = path.join(lib.kit, 'tests/runtime/cases/ai_usage.scar');
const {RACES, inventory, isMark} = require('./lib/ai-content');

const short = relative => relative.replace(/^(sbps|ebps)\/races\//, '').replace(/^(abilities|upgrade)\//, '').replace(/\.rgd$/, '');
const strings = list => `{${list.map(relative => `"${short(relative)}"`).join(', ')}}`;
const lines = ['-- @LISTS: written by scripts/list-ai-content.js', 'local CONTENT = {'];
const summary = {};
for (const race of Object.keys(RACES)) {
  const found = inventory(race);
  for (const [squad, orders] of Object.entries(found.abilities)) {
    found.abilities[squad] = orders.filter(relative => !isMark(relative));
    if (!found.abilities[squad].length) delete found.abilities[squad];
  }
  lines.push(`\t${race} = {`);
  for (const kind of ['units', 'builds', 'research', 'packages']) lines.push(`\t\t${kind} = ${strings(found[kind])},`);
  lines.push('\t\tabilities = {', ...Object.entries(found.abilities).map(([squad, orders]) => `\t\t\t["${short(squad)}"] = ${strings(orders)},`), '\t\t},', '\t},');
  summary[race] = {...Object.fromEntries(['units', 'builds', 'research', 'packages'].map(kind => [kind, found[kind].length])), abilities: new Set(Object.values(found.abilities).flat()).size};
}
lines.push('}', '-- @END');
const text = fs.readFileSync(CASE, 'utf8').replace(/\r\n/g, '\n');
const next = text.replace(/-- @LISTS[\s\S]*?-- @END/, () => lines.join('\n'));
assert(/-- @LISTS[\s\S]*?-- @END/.test(text), `${CASE}: no marks`);
if (args[0] === '--write') fs.writeFileSync(CASE, next);
else if (next !== text) { console.error('FAIL tests/runtime/cases/ai_usage.scar: the lists differ; run --write'); process.exit(1); }
console.log(JSON.stringify({ok: true, ...summary}, null, 2));
