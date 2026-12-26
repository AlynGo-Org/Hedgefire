'use strict';
// Every unit speaks (docs/unit-voices.md): the game's list of voices with Hedgefire's additions, and the check that every squad has a voice.
//
//   node scripts/build-unit-voices.js           write Data/game/speechtuning.lua
//   node scripts/build-unit-voices.js --check   rebuild and compare with the mod source
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./lib/rgd-edit');
const voices = require('./lib/unit-voices');

const TARGET = path.join(lib.kit, 'workspace/Hedgefire/Data/game/speechtuning.lua');
const SQUADS = path.join(lib.source, 'sbps/races');
// Codes without recordings in either army of the side; each of these squads has another voice beside it, or none in the stock game.
const MUTE = new Set(['allies mh', 'allies_commonwealth mh', 'axis in', 'axis gs', 'axis_panzer_elite h3', 'axis_panzer_elite ww']);

const get = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const text = voices.tuning();
const known = voices.lists(text);
const unknown = new Set();
let squads = 0, other = 0;
(function walk(folder) {
  for (const entry of fs.readdirSync(folder, {withFileTypes: true})) {
    const file = path.join(folder, entry.name);
    if (entry.isDirectory()) { walk(file); continue; }
    const army = path.relative(SQUADS, file).split(path.sep)[0];
    if (!entry.name.endsWith('.rgd') || !voices.LETTERS[army]) continue;
    const ui = get(lib.parse(fs.readFileSync(file)).gameData, 'squad_ui_ext');
    squads++;
    for (const key of ['speaker_specific', 'speaker_generic']) for (const {name, value} of get(ui, key)?.entries ?? []) {
      if (!/^code_\d$/.test(name) || !value) continue;
      const speaker = voices.speaks(known, army, value);
      if (!speaker) unknown.add(`${army} ${value.toLowerCase().slice(0, 2)}`);
      else if (speaker !== army) other++;
    }
  }
})(SQUADS);
assert.deepEqual([...unknown].filter(code => !MUTE.has(code)), [], 'voice codes that no army of their side knows');

if (process.argv.includes('--check')) {
  const current = fs.existsSync(TARGET) ? fs.readFileSync(TARGET, 'latin1') : null;
  if (current !== text) { console.error(`${path.relative(lib.kit, TARGET)} differs from the build: run without --check`); process.exit(1); }
} else {
  fs.mkdirSync(path.dirname(TARGET), {recursive: true});
  fs.writeFileSync(TARGET, text, 'latin1');
}
console.log(JSON.stringify({ok: true, squads, voices: Object.fromEntries(Object.entries(known).map(([army, codes]) => [army, codes.size])), codes_of_the_other_army: other, without_recordings: [...unknown]}));
