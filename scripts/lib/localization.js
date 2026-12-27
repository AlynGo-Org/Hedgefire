'use strict';
// Shared English UCS file for Hedgefire.
//
// Several features add strings to the single Locale/English/Hedgefire.ucs.
// Each feature owns a fixed, non-overlapping ID range and replaces only the
// lines inside it, so rebuilding one feature never drops another feature's text.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');

const places = require('./places');
const {kit} = places;
const UCS_PATH = path.join(places.source, 'Hedgefire/Locale/English/Hedgefire.ucs');
const BOM = Buffer.from([0xff, 0xfe]);

// Feature ID ranges. Add a new feature here before giving it strings.
const RANGES = {
  'elite-mortar': [19020000, 19020099],
  'garrison-repair': [19020100, 19020199],
  'veterancy': [19020200, 19020299],
  'base-reinforcement': [19020300, 19020399],
  'squad-weapons': [19020400, 19020499],
  'weapon-production': [19020500, 19020599],
  'sniper-spotter': [19020600, 19020699],
  'game-options': [19020700, 19020799],
  'blitzkrieg-weapons': [19020800, 19021199],
  'blitzkrieg-team': [19021200, 19021999],
  'blitzkrieg-vehicles': [19022000, 19023999],
  'defences': [19024000, 19024099],
  'commander-texts': [19024100, 19024199],
  'stonewall': [19024200, 19024999],
  'stonewall-levels': [19025000, 19025999],
};

function readEntries() {
  if (!fs.existsSync(UCS_PATH)) return new Map();
  const buffer = fs.readFileSync(UCS_PATH);
  assert(buffer.subarray(0, 2).equals(BOM), 'Hedgefire.ucs must be UTF-16LE with a BOM');
  const entries = new Map();
  for (const line of buffer.subarray(2).toString('utf16le').split(/\r?\n/)) {
    if (!line.trim()) continue;
    const match = /^(\d+)\t(.*)$/.exec(line);
    assert(match, `Malformed UCS line: ${line}`);
    entries.set(Number(match[1]), match[2]);
  }
  return entries;
}

function encode(entries) {
  const lines = [...entries.keys()].sort((a, b) => a - b).map(id => `${id}\t${entries.get(id)}`);
  return Buffer.concat([BOM, Buffer.from(lines.join('\r\n') + '\r\n', 'utf16le')]);
}

function rangeOf(feature) {
  const range = RANGES[feature];
  assert(range, `Unknown localization feature: ${feature}`);
  return range;
}

// The feature's current lines, as a sorted [id, text] list.
function featureEntries(feature, entries = readEntries()) {
  entries = entries instanceof Map ? entries : new Map(entries);
  const [first, last] = rangeOf(feature);
  return [...entries].filter(([id]) => id >= first && id <= last).sort((a, b) => a[0] - b[0]);
}

// The [id, text] lines of `strings` (index i -> first ID + i). A null entry leaves its ID unused:
// every ID of these ranges is above 2^24, and an engine function that reads a string ID as a 32-bit
// float (the objectives' Obj_Create) turns an odd one into its even neighbour, so a string meant for
// such a function needs an even ID (game options, run 20261206T032319Z: 19020717 showed 19020716).
function featureLines(feature, strings) {
  const [first] = rangeOf(feature);
  return strings.map((text, i) => [first + i, text]).filter(([, text]) => text !== null);
}

// Replace the feature's lines with `strings` (featureLines).
// `acceptPrevious` lists earlier fragments ([id, text] arrays) that may be replaced;
// any other existing content in the range is an independent edit and is refused.
function writeFeatureStrings(feature, strings, acceptPrevious = []) {
  const [first, last] = rangeOf(feature);
  assert(strings.length <= last - first + 1, `Too many strings for ${feature}`);
  const desired = featureLines(feature, strings);
  const entries = readEntries();
  const current = JSON.stringify(featureEntries(feature, entries));
  const known = [desired, [], ...acceptPrevious].map(item => JSON.stringify(item));
  assert(known.includes(current), `Review independently modified ${feature} strings before replacing them`);
  for (const [id] of featureEntries(feature, entries)) entries.delete(id);
  for (const [id, text] of desired) entries.set(id, text);
  const output = encode(entries);
  fs.mkdirSync(path.dirname(UCS_PATH), {recursive: true});
  fs.writeFileSync(UCS_PATH, output);
  return desired;
}

function checkFeatureStrings(feature, strings) {
  assert.deepEqual(featureEntries(feature), featureLines(feature, strings), `${feature} strings differ from the plan`);
}

module.exports = {UCS_PATH, RANGES, readEntries, featureEntries, featureLines, writeFeatureStrings, checkFeatureStrings, firstId: feature => rangeOf(feature)[0]};
