'use strict';
// The mod's scarutil.scar: the stock file plus one import line per Hedgefire SCAR module, in the
// order of config/scarutil.json, right after the stock GarrisonBuilding import. Every mission and
// win condition imports scarutil.scar, so each module runs in every game. Every build that owns a
// SCAR module writes this same text, so the file has one source.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./rgd-edit');

const config = JSON.parse(fs.readFileSync(path.join(lib.kit, 'config/scarutil.json'), 'utf8'));

// The stock scarutil.scar, from the game's data archive.
function stock() {
  const {SgaArchive} = require(path.join(lib.places.tools, 'rgd-suite/bundled/rgd-tools/dist/sga'));
  return new SgaArchive(path.resolve(lib.places.game, config.stock_archive)).extractFile(config.stock_path).toString('latin1');
}

// The mod's scarutil.scar.
function build() {
  const text = stock();
  const at = text.indexOf(config.import_after);
  assert(at >= 0 && text.indexOf(config.import_after, at + 1) < 0, `${config.stock_path}: ${config.import_after} exactly once`);
  const lineEnd = text.slice(at + config.import_after.length).match(/^\r?\n/)?.[0];
  assert(lineEnd, `${config.import_after} ends its line`);
  for (const line of config.imports) assert(!text.includes(line), `${config.stock_path} already has ${line}`);
  const insertAt = at + config.import_after.length + lineEnd.length;
  return text.slice(0, insertAt) + config.imports.map(line => line + lineEnd).join('') + text.slice(insertAt);
}

// True when `importLine` is one of the mod's imports.
const imports = importLine => config.imports.includes(importLine);

module.exports = {path: config.path, importAfter: config.import_after, importLines: config.imports, stock, build, imports};
