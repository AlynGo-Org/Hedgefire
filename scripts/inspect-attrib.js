'use strict';
// Read installed vanilla RGD fields without changing game data.
const path = require('node:path');
const places = require('./lib/places');
const {kit} = places;
const suite = path.join(places.tools, 'rgd-suite');
const dist = path.join(suite, 'bundled/rgd-tools/dist');
const {createAndLoadDictionaries} = require(path.join(dist, 'dictionary'));
const {readRgdFile} = require(path.join(dist, 'reader'));
const dict = createAndLoadDictionaries([path.join(suite, 'dictionaries/RGD_DIC.TXT')]);
function unpack(table) {
  return Object.fromEntries(table.entries.map(entry => [entry.name,
    [100, 101].includes(entry.type) ? unpack(entry.value) : entry.value]));
}
const [relative, ...fields] = process.argv.slice(2);
if (!relative) throw new Error('Usage: node inspect-attrib.js <vanilla relative RGD> [field.path ...]');
const data = unpack(readRgdFile(path.join(places.reference, 'vanilla/Data/attrib', relative), dict).gameData);
if (fields[0] === '--keys') {
  let result = data;
  for (const key of (fields[1] || '').split('.').filter(Boolean)) result = result?.[key];
  console.log(JSON.stringify(Object.keys(result || {})));
}
else if (fields[0] === '--match') {
  const pattern = new RegExp(fields[1], 'i');
  const matches = {};
  function walk(value, prefix = '') {
    for (const [key, item] of Object.entries(value)) {
      const name = prefix ? prefix + '.' + key : key;
      if (item && typeof item === 'object') walk(item, name);
      else if (key !== '$REF' && pattern.test(name)) matches[name] = item;
    }
  }
  walk(data);
  console.log(JSON.stringify(matches, null, 2));
}
else if (!fields.length) console.log(JSON.stringify(data, null, 2));
else for (const field of fields) {
  let result = data;
  for (const key of field.split('.')) result = result?.[key];
  console.log(JSON.stringify({field, value: result}, null, 2));
}
