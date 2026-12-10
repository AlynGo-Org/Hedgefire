'use strict';
// Blitzkrieg's AI functions in Hedgefire (docs/blitzkrieg-architecture.md, "Copying from Blitzkrieg", rule 12).
// The squads and abilities Hedgefire copies from Blitzkrieg name AI functions by name (a squad's tactics,
// an ability's tactic demand and its target and tactic filters), which the AI player's scripts call; a name
// they lack stops every script of that AI ("Fatal AI Error - Execution Paused"; the AI log: "failed to call
// tactic demand function TacticDemand_NearEnemyClump_M21_Mortar_HE", run 20261209T222447Z, the M21 half-track
// the US AI had just made, and the owner met it in a game of his own before). This build copies the
// definition of every such function only Blitzkrieg's AI scripts hold, with the Blitzkrieg-only functions and
// settings it uses, recursively, into one module of Hedgefire's AI (Data/ai/hedgefire_blitzkrieg_ai.ai), which
// the mod's copy of the stock default.ai imports (config/ai-scripts.json). A name that neither the stock AI
// scripts, nor Hedgefire's, nor Blitzkrieg's define fails the build, also one a stock attribute file names
// (TacticFilter_TrivialReject, which Hedgefire's own Data/ai/hedgefire_tactics.ai defines). Blitzkrieg's
// archives are read at build time only; without them the module an earlier run wrote is kept while it
// matches the report's hash.
//
//   node scripts/build-blitzkrieg-ai.js --write   write the module and the report
//   node scripts/build-blitzkrieg-ai.js --check   verify the module
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./lib/rgd-edit');
const {GAME, STOCK_ARCHIVE, OWN_AI, namesIn, archiveScripts, ownScripts, functionsOf} = require('./lib/ai-names');

const args = process.argv.slice(2);
assert(args.length === 1 && ['--write', '--check'].includes(args[0]), 'Use --write or --check');
const write = args[0] === '--write';
const MODULE = path.join(OWN_AI, 'hedgefire_blitzkrieg_ai.ai');
const REPORT = path.join(lib.kit, 'reports/blitzkrieg-ai.json');
// Blitzkrieg's data archives in the order its module mounts them, the patch first.
const BLITZKRIEG_ARCHIVES = ['Blitzkrieg/Archives/BKDataPatch.sga', 'Blitzkrieg/Archives/BKData.sga'];
const LUA_WORDS = new Set(['and', 'break', 'do', 'else', 'elseif', 'end', 'false', 'for', 'function', 'if', 'in', 'local', 'nil', 'not', 'or',
  'repeat', 'return', 'then', 'true', 'until', 'while']);
const sha = data => require('node:crypto').createHash('sha256').update(data).digest('hex');

// The names a set of scripts' lines assign (a setting): name -> {file, line}.
function assignmentsOf(texts) {
  const found = new Map();
  for (const [file, text] of texts) {
    for (const line of text.split(/\r?\n/)) {
      const match = /^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=(?!=)/.exec(line);
      if (match && !line.trimStart().startsWith('local ') && !found.has(match[1])) found.set(match[1], {file, line: line.trim()});
    }
  }
  return found;
}
// A function's whole text: from its `function` line to the first line that is `end` at the left margin.
function definition(text, name) {
  const lines = text.split(/\r?\n/);
  const start = lines.findIndex(line => new RegExp(`^function\\s+${name}\\s*\\(`).test(line));
  assert(start >= 0, `${name}: no definition`);
  const stop = lines.findIndex((line, i) => i > start && /^end\b/.test(line));
  assert(stop > start, `${name}: its definition has no end at the left margin`);
  return lines.slice(start, stop + 1).join('\n');
}
const identifiers = text => new Set([...text.replace(/--[^\n]*/g, '').matchAll(/[A-Za-z_][A-Za-z0-9_]*/g)].map(match => match[0])
  .filter(word => !LUA_WORDS.has(word)));
// The names a function's own text makes local: its parameters, its `local` names and its loop variables.
function localsOf(body) {
  const names = new Set();
  const add = list => list.split(',').map(name => name.trim()).filter(name => /^[A-Za-z_][A-Za-z0-9_]*$/.test(name)).forEach(name => names.add(name));
  const header = /^function\s+[A-Za-z_][A-Za-z0-9_]*\s*\(([^)]*)\)/.exec(body);
  if (header) add(header[1]);
  for (const match of body.matchAll(/\blocal\s+(?:function\s+)?([A-Za-z_][A-Za-z0-9_]*(?:\s*,\s*[A-Za-z_][A-Za-z0-9_]*)*)/g)) add(match[1]);
  for (const match of body.matchAll(/\bfor\s+([A-Za-z_][A-Za-z0-9_]*(?:\s*,\s*[A-Za-z_][A-Za-z0-9_]*)*)(?:\s+in\b|\s*=)/g)) add(match[1]);
  // A name the function itself gives a value before reading it (Blitzkrieg's TacticFilter_EnemyNear sets a
  // global i without `local`): no setting of its own.
  for (const match of body.matchAll(/^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=(?!=)/gm)) names.add(match[1]);
  return names;
}
// A setting is a name given a constant: a number or arithmetic on numbers, a string, a boolean (the AI's
// own settings, s_NearClumpDistanceCap_M21_Mortar_HE = 70); a statement of some function's body that
// assigns a call's result or another name is no setting.
const constant = line => /^\s*[A-Za-z_][A-Za-z0-9_]*\s*=\s*(-?[\d.]+(\s*[-+*/]\s*-?[\d.]+)*|"[^"]*"|'[^']*'|true|false)\s*(--.*)?$/.test(line);

function plan() {
  const names = namesIn(lib.source);
  const stockTexts = archiveScripts([STOCK_ARCHIVE]);
  const ownTexts = ownScripts(MODULE);
  const known = new Set([...functionsOf(stockTexts).keys(), ...functionsOf(ownTexts).keys()]);
  const knownSettings = new Set([...assignmentsOf(stockTexts).keys(), ...assignmentsOf(ownTexts).keys()]);
  const bkTexts = archiveScripts(BLITZKRIEG_ARCHIVES);
  const bkFunctions = functionsOf(bkTexts);
  const bkSettings = assignmentsOf(bkTexts);
  const wanted = [...names.keys()].filter(name => !known.has(name)).sort();
  const nowhere = wanted.filter(name => !bkFunctions.has(name));
  assert.equal(nowhere.length, 0, `AI functions the copies name that no AI script defines:\n${nowhere.map(n => `${n} (${names.get(n).join(', ')})`).join('\n')}`);
  // The functions to copy and the settings they read, recursively.
  const functions = new Map();
  const settings = new Map();
  const queue = [...wanted];
  while (queue.length) {
    const name = queue.shift();
    if (functions.has(name)) continue;
    const {file, text} = bkFunctions.get(name);
    const body = definition(text, name);
    functions.set(name, {file, body});
    const locals = localsOf(body);
    for (const word of identifiers(body)) {
      if (locals.has(word)) continue;
      if (word !== name && bkFunctions.has(word) && !known.has(word) && !functions.has(word)) queue.push(word);
      else if (bkSettings.has(word) && !knownSettings.has(word) && !bkFunctions.has(word) && !settings.has(word)) {
        const setting = bkSettings.get(word);
        assert(constant(setting.line), `${word}: ${name} reads it, and Blitzkrieg gives it no constant (${setting.file}: ${setting.line})`);
        settings.set(word, setting);
      }
    }
  }
  const text = [
    '----------------------------------------------------------------------------------------------------',
    '-- Blitzkrieg\'s AI functions that Hedgefire\'s copies of Blitzkrieg\'s squads and abilities name (their',
    '-- tactics, tactic demands and target filters), with the functions and settings they use, which only',
    '-- Blitzkrieg\'s AI scripts hold. Generated by scripts/build-blitzkrieg-ai.js from Blitzkrieg\'s AI scripts',
    '-- (docs/blitzkrieg-architecture.md, "Copying from Blitzkrieg"); imported by the mod\'s copy of default.ai',
    '-- (config/ai-scripts.json). Do not edit: rebuild.',
    '----------------------------------------------------------------------------------------------------',
    '',
    '-- Settings',
    ...[...settings.entries()].sort((a, b) => a[0].localeCompare(b[0])).map(([, setting]) => `${setting.line} -- ${setting.file}`),
    '',
    ...[...functions.entries()].sort((a, b) => a[1].file.localeCompare(b[1].file) || a[0].localeCompare(b[0]))
      .flatMap(([, entry]) => [`-- From ${entry.file}`, entry.body, '']),
  ].join('\r\n');
  return {text: Buffer.from(text, 'latin1'), names, wanted, functions, settings};
}

const previous = fs.existsSync(REPORT) ? JSON.parse(fs.readFileSync(REPORT, 'utf8')) : null;
const installed = BLITZKRIEG_ARCHIVES.every(relative => fs.existsSync(path.join(GAME, relative)));
const failures = [];
let planned = null;
if (installed) {
  planned = plan();
  if (write) {
    const current = fs.existsSync(MODULE) ? fs.readFileSync(MODULE) : null;
    assert(!current || current.equals(planned.text) || sha(current) === previous?.module_sha256, `Review the independently modified ${MODULE}`);
    fs.writeFileSync(MODULE, planned.text);
  }
  if (!fs.existsSync(MODULE) || !fs.readFileSync(MODULE).equals(planned.text)) failures.push('The module differs from the plan: run scripts/build-blitzkrieg-ai.js --write');
} else if (!fs.existsSync(MODULE) || sha(fs.readFileSync(MODULE)) !== previous?.module_sha256) {
  failures.push('Blitzkrieg is not installed and the module differs from the recorded one');
}
const report = installed ? {
  ok: !failures.length, design: 'docs/blitzkrieg-architecture.md (Copying from Blitzkrieg, rule 12)',
  module: 'workspace/Hedgefire/Data/ai/hedgefire_blitzkrieg_ai.ai', module_sha256: sha(planned.text),
  copied: planned.wanted.map(name => ({name, from: planned.functions.get(name).file, named_by: planned.names.get(name)})),
  helpers: [...planned.functions.keys()].filter(name => !planned.wanted.includes(name)).sort(),
  settings: [...planned.settings.keys()].sort(), failures,
} : previous;
if (write && installed && !failures.length) fs.writeFileSync(REPORT, JSON.stringify(report, null, 2) + '\n');
if (failures.length) {
  console.error(failures.map(failure => `FAIL ${failure}`).join('\n'));
  process.exit(1);
}
console.log(JSON.stringify({ok: true, mode: write ? 'module written' : 'module verified', source: installed ? 'Blitzkrieg archives' : 'the recorded module',
  copied: report.copied.length, helpers: report.helpers.length, settings: report.settings.length}, null, 2));
