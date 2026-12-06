'use strict';
// Hedgefire's lobby options (docs/game-options.md): the options' labels, help and value names in the
// mod's English UCS, from config/game-options.json. The engine module's option table names them by id
// (scripts/build-engine-dll.py), and the lobby shows them in its rows.
//
//   node scripts/build-game-options.js           write the strings and the report
//   node scripts/build-game-options.js --check   compare the UCS with the settings
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const localization = require('./lib/localization');

const kit = path.resolve(__dirname, '..');
const SETTINGS = path.join(kit, 'config/game-options.json');
const REPORT = path.join(kit, 'reports/game-options-verification.json');
const FEATURE = 'game-options';

function main(argv) {
  const settings = JSON.parse(fs.readFileSync(SETTINGS, 'utf8'));
  assert.equal(settings.first_string_id, localization.firstId(FEATURE),
    'config/game-options.json and scripts/lib/localization.js disagree on the first string id');
  for (const option of settings.options) {
    for (const index of [option.label, option.help, ...option.values]) {
      assert(index >= 0 && index < settings.strings.length, `${option.id}: string ${index} is not in the settings`);
    }
  }
  if (!argv.includes('--check')) {
    const previous = fs.existsSync(REPORT) ? JSON.parse(fs.readFileSync(REPORT, 'utf8')).strings : null;
    const strings = localization.writeFeatureStrings(FEATURE, settings.strings, previous ? [previous] : []);
    fs.writeFileSync(REPORT, JSON.stringify({strings}, null, 2) + '\n');
  }
  localization.checkFeatureStrings(FEATURE, settings.strings);
  console.log(`${settings.strings.length} ${FEATURE} strings in ${path.relative(kit, localization.UCS_PATH)} match the settings`);
  return 0;
}

if (require.main === module) process.exitCode = main(process.argv.slice(2));
