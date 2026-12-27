'use strict';
// Where things lie, for the JavaScript builds; scripts/places.py says the same for Python and explains it.
const path = require('node:path');

const kit = path.resolve(__dirname, '..', '..');
const game = process.env.HEDGEFIRE_GAME ? path.resolve(process.env.HEDGEFIRE_GAME) : path.resolve(kit, '..', '..');
const local = path.join(kit, 'local');

module.exports = {
  kit, game, local,
  source: path.join(kit, 'mod'),
  tools: path.join(local, 'tools'),
  reference: path.join(local, 'reference'),
  downloads: path.join(local, 'downloads'),
};
