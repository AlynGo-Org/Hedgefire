'use strict';
// The voices of the units (docs/unit-voices.md): which army knows which voice code, from the stock Data\game\speechtuning.lua with Hedgefire's
// additions, and the letter by which a code names its army for Hedgefire's engine module (scripts/templates/unit-voices.asm).
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./rgd-edit');
const {SgaArchive} = require(path.join(lib.places.tools, 'rgd-suite/bundled/rgd-tools/dist/sga'));

const LETTERS = {allies: 'l', axis: 'x', allies_commonwealth: 'c', axis_panzer_elite: 'p'}; // race_path.speech_code of racebps/*.rgd
const OTHER_ARMY = {allies: 'allies_commonwealth', axis: 'axis_panzer_elite', allies_commonwealth: 'allies', axis_panzer_elite: 'axis'};
// Voices whose recordings the game has, and its list does not: the Canadians' generic soldiers (163 sounds, commonwealth\gc1).
const ADDED = {allies_commonwealth: [{code: 'gc1', kinds: ['CAT_EV', 'CAT_BC'], who: 'generic soldiers, Canadian'}]};

function block(text, army) {
  const from = text.indexOf('\ncharacters =');
  assert(from > 0, 'speechtuning.lua: no list of characters');
  const match = new RegExp(`\\n\\t${army} =\\s*\\{[\\s\\S]*?\\n\\t\\}`).exec(text.slice(from));
  assert(match, `speechtuning.lua: no voices of ${army}`);
  return {start: from + match.index, end: from + match.index + match[0].length, text: match[0]};
}

// The file as Hedgefire ships it.
function tuning() {
  const archive = new SgaArchive(path.join(lib.places.game, 'WW2/Archives/WW2Data.sga'));
  const entry = archive.listFiles().find(file => /[\\/]game[\\/]speechtuning\.lua$/i.test(file.path));
  let text = archive.extractFile(entry.path).toString('latin1');
  for (const [army, voices] of Object.entries(ADDED)) for (const {code, kinds, who} of voices) {
    const old = block(text.replaceAll('\r', ''), army).text;
    assert(!old.includes(`"${code}"`), `the stock list has ${code} of ${army}`);
    const eol = text.includes('\r\n') ? '\r\n' : '\n';
    const found = block(text.replaceAll('\r\n', ' \n'), army); // same length, so the places hold
    text = `${text.slice(0, found.end - 2 - (eol.length - 1))}${eol}\t\t{ "${code}", { ${kinds.join(', ')} }\t},\t\t\t-- ${who} (Hedgefire)${text.slice(found.end - 2 - (eol.length - 1))}`;
  }
  return text;
}

// army -> the first two letters of its voices
function lists(text = tuning()) {
  const known = {};
  for (const army of Object.keys(LETTERS)) {
    known[army] = new Set([...block(text.replaceAll('\r', ''), army).text.matchAll(/\{ "(\w\w)\w"/g)].map(match => match[1].toLowerCase()));
    assert(known[army].size >= 15, `speechtuning.lua: only ${known[army].size} voices of ${army}`);
  }
  return known;
}

// The army of a unit's side that has the voice, the unit's own first; undefined when neither has it.
const speaks = (known, army, code) => [army, OTHER_ARMY[army]].find(one => known[one].has(code.toLowerCase().slice(0, 2)));

module.exports = {LETTERS, OTHER_ARMY, ADDED, tuning, lists, speaks};
