'use strict';
// Crew population (docs/crew-population.md; config/crew-population.json): a weapon its crew serves takes as much of
// the population cap as it has men. Every build that writes such a file applies the layer, in place:
// - apply(relative, data): an entity's `population_ext.personnel_pop` becomes 0 for a team weapon and for a listed
//   emplacement, 1 for a listed crewman; a listed squad whose crew stays free names the free copy of its crewman.
//   Returns the report entry, or null for a file it leaves alone.
// The callers: scripts/lib/blitzkrieg-source.js for Blitzkrieg's copies, build-crew-flight.js for the stock guns,
// build-veterancy.js for the stock squads, and build-crew-population.js for the stock files no other build writes.
// build-crew-population.js --check verifies every squad that crews a weapon.
const lib = require('./rgd-edit');

const config = lib.readConfig('crew-population.json');
const crews = new Set(config.crews);
const emplacements = new Set(config.emplacements);
const get = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const toRef = relative => relative.replace(/\.rgd$/, '.lua').replaceAll('/', '\\');

// The population an entity must take, or null when the layer has no say.
function target(relative, data) {
  if (get(data, 'team_weapon_ext') || emplacements.has(relative)) return 0;
  return crews.has(relative) ? 1 : null;
}

function applySquad(relative, data) {
  const crew = config.free_crews[lib.originOf(relative)];
  if (!crew) return null;
  const from = toRef(crew.from);
  let rows = 0;
  for (const row of get(get(data, 'squad_loadout_ext'), 'unit_list')?.entries ?? []) {
    const type = get(row.value, 'type');
    if (String(get(type, 'type') ?? '').toLowerCase() !== from) continue;
    lib.setField(type, 'type', toRef(crew.to));
    rows++;
  }
  return rows ? {relative, crew: crew.to} : null;
}

function apply(relative, data) {
  if (relative.startsWith('sbps/')) return applySquad(relative, data);
  if (!relative.startsWith('ebps/')) return null;
  const population = get(data, 'population_ext');
  const to = target(relative, data);
  const from = get(population, 'personnel_pop');
  if (to === null || from === undefined || from === to) return null;
  lib.setField(population, 'personnel_pop', to);
  return {relative, from, to};
}

module.exports = {config, target, apply};
