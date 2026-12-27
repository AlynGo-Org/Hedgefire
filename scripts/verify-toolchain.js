'use strict';
// Verify the actual installed game data without starting the game or changing it.
const fs = require('fs');
const path = require('path');
const assert = require('assert');
const places = require('./lib/places');
const {kit} = places;
const suite = path.join(places.tools, 'rgd-suite');
const dist = path.join(suite, 'bundled', 'rgd-tools', 'dist');
const { createAndLoadDictionaries } = require(path.join(dist, 'dictionary'));
const { readRgdFile, parseRgd } = require(path.join(dist, 'reader'));
const { buildRgd } = require(path.join(dist, 'writer'));
const { rgdToText, textToRgd } = require(path.join(dist, 'textFormat'));
const dict = createAndLoadDictionaries([path.join(suite, 'dictionaries', 'RGD_DIC.TXT')]);
const root = path.join(places.reference, 'vanilla', 'Data', 'attrib');

function filesIn(dir) {
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap(item => {
    const file = path.join(dir, item.name);
    return item.isDirectory() ? filesIn(file) : file.endsWith('.rgd') ? [file] : [];
  });
}

function canonical(table) {
  return table.entries.map(entry => [
    entry.hash, entry.type,
    entry.type === 100 || entry.type === 101 ? canonical(entry.value) : entry.value,
  ]).sort((a, b) => a[0] - b[0]);
}

// The reader reports table_int (101) entries as table (100), so the decoded comparison below
// cannot see a wrong table type; the data chunk of a rebuild must also equal the original byte
// for byte. A wrong type on the panel 'verts' tables of building files broke the damage of every
// rebuilt house in game (docs/garrison-repair.md, 2026-11-12).
const dataChunk = parsed => Buffer.from(parsed.chunks.find(chunk => chunk.type === 'DATAAEGD').data);
const result = { checked: 0, binaryRoundtripPassed: 0, byteIdenticalRebuilds: 0, textRoundtripPassed: 0,
  failures: [], categories: {}, gameStarted: false };
for (const file of filesIn(root)) {
  const relative = path.relative(root, file);
  try {
    const input = readRgdFile(file, dict);
    const original = canonical(input.gameData);
    const rebuilt = parseRgd(buildRgd(input.gameData, dict, input.header.version), dict);
    assert.deepStrictEqual(canonical(rebuilt.gameData), original);
    result.binaryRoundtripPassed++;
    assert(dataChunk(rebuilt).equals(dataChunk(parseRgd(fs.readFileSync(file), dict))), 'The rebuilt data chunk differs from the original bytes');
    result.byteIdenticalRebuilds++;
    const text = textToRgd(rgdToText(input, path.basename(file)), dict);
    const textBinary = parseRgd(buildRgd(text.gameData, dict, input.header.version), dict);
    assert.deepStrictEqual(canonical(textBinary.gameData), original);
    result.textRoundtripPassed++;
    const category = relative.split(path.sep)[0];
    result.categories[category] = (result.categories[category] || 0) + 1;
  } catch (error) {
    result.failures.push({ file: relative, error: error.message.slice(0, 700) });
  }
  result.checked++;
}
result.ok = result.checked > 0 && result.failures.length === 0;
fs.writeFileSync(path.join(kit, 'reports', 'toolchain-verification.json'), JSON.stringify(result, null, 2));
console.log(JSON.stringify({ ...result, failures: result.failures.slice(0, 3), categories: undefined }, null, 2));
process.exitCode = result.ok ? 0 : 1;
