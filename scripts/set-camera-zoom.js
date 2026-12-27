'use strict';
// Widen the mouse-wheel zoom range. Settings: config/camera.json; notes: docs/camera-zoom.md.
//
// The engine reads Data\camera.lua through the mod's data folders. Hedgefire\Data
// is searched before Engine\Archives\Engine (Hedgefire.module data:common:01 vs 04),
// so a copy in the mod overrides the original for this mod only. This is a
// configuration file, not a SCAR script.
//
//   node scripts/set-camera-zoom.js --write | --check
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');

const places = require('./lib/places');
const {kit} = places;
const {SgaArchive} = require(path.join(places.tools, 'rgd-suite/bundled/rgd-tools/dist/sga'));
const args = process.argv.slice(2);
assert(args.length === 1 && ['--write', '--check'].includes(args[0]), 'Use --write or --check');
const config = JSON.parse(fs.readFileSync(path.join(kit, 'config/camera.json'), 'utf8'));

const original = new SgaArchive(path.join(places.game, config.source_archive)).extractFile(config.source_path).toString('latin1');
let text = original;
const changes = [];
for (const [key, {vanilla, multiplier}] of Object.entries(config.settings)) {
  const pattern = new RegExp(`^(${key}\\s*=\\s*)([0-9.]+)`, 'gm');
  const matches = [...original.matchAll(pattern)];
  assert.equal(matches.length, 1, `${key} must appear exactly once in ${config.source_path}`);
  assert.equal(Number(matches[0][2]), vanilla, `Unexpected vanilla ${key}`);
  const value = vanilla * multiplier;
  text = text.replace(pattern, `$1${value}`);
  changes.push({key, from: vanilla, to: value});
}
// Every other line must be untouched.
const before = original.split(/\r?\n/), after = text.split(/\r?\n/);
assert.equal(after.length, before.length);
assert.equal(before.filter((line, i) => line !== after[i]).length, changes.length, 'Only the configured lines may change');

const output = path.join(kit, config.output);
if (args[0] === '--write') {
  if (fs.existsSync(output)) {
    const current = fs.readFileSync(output, 'latin1');
    assert(current === text || current === original, `Review independently modified ${config.output}`);
  }
  fs.mkdirSync(path.dirname(output), {recursive: true});
  fs.writeFileSync(output, text, 'latin1');
}
assert.equal(fs.readFileSync(output, 'latin1'), text, `${config.output} differs from the plan`);
console.log(JSON.stringify({ok: true, mode: args[0] === '--write' ? 'source written' : 'source verified', file: config.output, changes, game_started: false}, null, 2));
