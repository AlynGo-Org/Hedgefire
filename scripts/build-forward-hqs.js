'use strict';
// The squads only a forward headquarters makes (docs/officers-and-retreat-points.md; settings: config/forward-hqs.json twins): a copy of a squad of the mod
// at another cell of the panel, for the HQ glider, whose panel holds the Infantry Section and the Sappers, both at cell 1 of their trucks, and for the
// forward Airborne HQ, whose jeep and 57 mm both stand at cell 3 of theirs.
//
//   node scripts/build-forward-hqs.js --write   write the copies and the report
//   node scripts/build-forward-hqs.js --check   verify the mod source holds them as they would be written now
//
// It runs after every build that writes the squad copied. The rest of the forward headquarters is a layer (scripts/lib/forward-hqs.js) in the files of
// the vehicles, the garrison repair and the squads' builds.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./lib/rgd-edit');
const forwardHqs = require('./lib/forward-hqs');

const args = process.argv.slice(2);
assert(args.length === 1 && ['--write', '--check'].includes(args[0]), 'Use --write or --check');
const write = args[0] === '--write';
const REPORT = path.join(lib.kit, 'reports/forward-hqs-verification.json');
const previous = fs.existsSync(REPORT) ? JSON.parse(fs.readFileSync(REPORT, 'utf8')) : null;
const earlier = new Map((previous?.files ?? []).map(item => [item.file, item.sha256]));

const files = Object.entries(forwardHqs.config.twins).map(([relative, {of}]) => ({relative, of,
  candidate: lib.rebuild(fs.readFileSync(path.join(lib.source, of)), forwardHqs.twinData(relative))}));
if (write) {
  for (const {relative, candidate} of files) {
    const filename = path.join(lib.source, relative);
    lib.writeSource(relative, candidate, fs.existsSync(filename) && lib.sha(fs.readFileSync(filename)) === earlier.get(relative) ? [fs.readFileSync(filename)] : []);
  }
  fs.writeFileSync(REPORT, JSON.stringify({ok: true, design: forwardHqs.config.design, settings: 'config/forward-hqs.json',
    files: files.map(({relative, of, candidate}) => ({file: relative, copy_of: of, sha256: lib.sha(candidate)})),
    runtime_test: 'python scripts/run-runtime-test.py forward_hqs --race <race> (tests/runtime/cases/forward_hqs.scar)'}, null, 2) + '\n');
}
const failures = files.filter(({relative, candidate}) => !fs.existsSync(path.join(lib.source, relative)) || !lib.readSource(relative).equals(candidate)).map(({relative, of}) => `${relative} is not ${of} as it stands now: run --write`);
if (failures.length) {
  console.error(failures.map(failure => `FAIL ${failure}`).join('\n'));
  process.exit(1);
}
console.log(JSON.stringify({ok: true, mode: write ? 'source written' : 'source verified', squads: files.length}));
