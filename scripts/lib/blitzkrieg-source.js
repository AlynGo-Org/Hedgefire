'use strict';
// Blitzkrieg's data as Hedgefire's copying builds read it (docs/blitzkrieg-architecture.md, "Copying from
// Blitzkrieg"): the helpers scripts/build-blitzkrieg-weapons.js and scripts/build-blitzkrieg-vehicles.js
// share, bound to config/blitzkrieg-copies.json by `createSource(copies)`:
// - toRef, toRelative: an attribute path and its reference form (lower case);
// - bkFile, readBk: a file of Blitzkrieg's attribute layers (`copies.layers`, the patch layer first);
// - stockHas: whether the stock attributes hold a path; copyPath: where a copy goes (its own path, or
//   under `copies.stock_prefix` where a stock file has that path);
// - get, leaf, setLeaf: a field, and a leaf by dotted route and its setter;
// - scale(bag, statistics, ranges, rangeFactor): a weapon bag on the stock scale (`copies.scale`);
// - referenceBags(relative): the stock and Blitzkrieg versions of a reference weapon's bag;
// - applyLayers(relative, data, resolve): every squad layer on a copied squad, the crew flight and crew population
//   layers on a copied entity, the AI tactics layer on a copied ability, as each squad-writing build applies them, and the Blitzkrieg vehicles layer on any copy
//   a building's layout places: the names of those that changed it.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./rgd-edit');
const squadWeapons = require('./squad-weapons');
const weaponProduction = require('./weapon-production');
const veterancy = require('./veterancy');
const infantryBehaviour = require('./infantry-behaviour');
const sniperSpotter = require('./sniper-spotter');
const smartRetreat = require('./smart-retreat');
const garrisonOccupants = require('./garrison-occupants');
const unitIcons = require('./unit-icons');
const crewFlight = require('./crew-flight');
const crewPopulation = require('./crew-population');
const aiTactics = require('./ai-tactics');
const blitzkriegVehicles = require('./blitzkrieg-vehicles');

function createSource(copies) {
  const LAYERS = copies.layers.map(layer => path.join(lib.kit, layer));

  const toRef = relative => relative.replace(/\.rgd$/, '.lua').replaceAll('/', '\\');
  const toRelative = ref => ref.replaceAll('\\', '/').replace(/\.lua$/, '.rgd').toLowerCase();
  const bkFile = relative => LAYERS.map(root => path.join(root, relative)).find(file => fs.existsSync(file)) ?? null;
  const stockHas = relative => fs.existsSync(path.join(lib.vanilla, relative));
  const readBk = relative => {
    const file = bkFile(relative);
    assert(file, `${relative}: not in Blitzkrieg's attribute layers`);
    return fs.readFileSync(file);
  };
  // Where a copied file goes: its own path, or the stock prefix where a stock file has that path.
  const copyPath = relative => stockHas(relative)
    ? path.posix.join(path.posix.dirname(relative), copies.stock_prefix + path.posix.basename(relative)) : relative;
  const get = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
  // A leaf by dotted route under `table`, and its setter.
  const leaf = (table, route) => route.split('.').reduce((t, name) => get(t, name), table);
  function setLeaf(table, route, value) {
    const names = route.split('.');
    const parent = names.slice(0, -1).reduce((t, name) => lib.field(t, name).value, table);
    lib.setField(parent, names[names.length - 1], value);
  }
  const mean = values => values.reduce((a, b) => a + b, 0) / values.length;
  const round = value => Math.round(value * 1e4) / 1e4;

  // The copy's ranges become those of `ranges` (a stock weapon bag; null keeps Blitzkrieg's); its damage and
  // accuracy the stock reference's times one ratio each, Blitzkrieg's copy against Blitzkrieg's own version
  // of the reference (from the means; accuracy capped at 1); its firing times the same per field pair, when
  // both fire alike. `statistics` is {stock, blitzkrieg}, the two versions of the reference, or null, which
  // keeps Blitzkrieg's damage, accuracy and timings. `rangeFactor` is the owner's exception to the stock
  // scale (config team.weapons `range_factor`: the US 76 mm gun reaches 1.5 times as far, 2026-12-07): it
  // multiplies range.max and the four distance bands, never range.min, as the earlier range change did
  // (docs/range-sight.md, in Git history up to commit d377837); sight stays.
  function scale(bag, statistics, ranges, rangeFactor = 1) {
    const changes = {};
    const set = (route, value) => {
      const before = leaf(bag, route);
      assert.equal(typeof before, 'number', `weapon_bag.${route} is not a number`);
      const first = changes[route]?.[0] ?? round(before);  // a field set twice reports its value before both
      if (first !== round(value)) changes[route] = [first, round(value)];
      else delete changes[route];
      setLeaf(bag, route, Math.fround(value));  // the file holds 32-bit floats
    };
    if (ranges) for (const route of copies.scale.ranges) set(route, leaf(ranges, route));
    if (rangeFactor !== 1) {
      for (const route of copies.scale.ranges.filter(route => route !== 'range.min')) set(route, leaf(bag, route) * rangeFactor);
    }
    if (!statistics) return {ratios: null, changes};
    const {stock: referenceStock, blitzkrieg: referenceBk} = statistics;
    const ratioOf = routes => {
      const bk = mean(routes.map(route => leaf(referenceBk, route)));
      return bk > 0 ? mean(routes.map(route => leaf(bag, route))) / bk : null;
    };
    // Damage and accuracy scale only between weapons that hit alike, both by an area or both directly: the
    // Granatbuchse's direct hit (radius 0) took the area rifle grenade's accuracy, 5 % at 32 m, and never
    // hit a truck (blitzkrieg_weapons, run 20261206T100109Z). A machine gun's 2 m splash is a direct hit.
    const byArea = weaponBag => leaf(weaponBag, 'area_effect.area_info.radius') > copies.scale.area_radius;
    const hitAlike = byArea(bag) === byArea(referenceBk);
    const damage = hitAlike ? ratioOf(copies.scale.damage) : null;
    if (damage !== null) for (const route of copies.scale.damage) set(route, leaf(referenceStock, route) * damage);
    const accuracy = hitAlike ? ratioOf(copies.scale.accuracy) : null;
    if (accuracy !== null) for (const route of copies.scale.accuracy) set(route, Math.min(1, leaf(referenceStock, route) * accuracy));
    const alike = leaf(bag, 'burst.can_burst') === leaf(referenceBk, 'burst.can_burst');
    const timings = {};
    if (alike) {
      for (const pair of copies.scale.timings) {
        const ratio = ratioOf(pair);
        if (ratio === null || ratio === 0) continue;
        timings[pair[0].replace(/\.min$/, '')] = round(ratio);
        for (const route of pair) set(route, leaf(referenceStock, route) * ratio);
      }
    }
    return {ratios: {damage: damage === null ? null : round(damage), accuracy: accuracy === null ? null : round(accuracy), timings, fire_alike: alike, hit_alike: hitAlike}, changes};
  }
  // The stock and Blitzkrieg versions of a reference weapon's bag, as the hand-held copies read them.
  const referenceBags = relative => ({
    stock: lib.field(lib.parse(lib.readVanilla(relative)).gameData, 'weapon_bag').value,
    blitzkrieg: lib.field(lib.parse(bkFile(relative) ? readBk(relative) : lib.readVanilla(relative)).gameData, 'weapon_bag').value,
  });
  // Every squad layer on a copied squad and the crew flight layer on a copied team weapon, as each
  // squad-writing build applies them (build-elite-mortar.js): the names of those that changed it.
  function applyLayers(relative, data, resolve) {
    const applied = [];
    if (relative.startsWith('sbps/')) {
      // Blitzkrieg's own ranks 4 and 5 give way to Hedgefire's (docs/veterancy.md), which the layer adds.
      const info = get(get(data, 'squad_veterancy_ext'), 'veterancy_rank_info');
      if (info && info.entries.some(entry => veterancy.NEW_RANKS.includes(entry.name)) && veterancy.inScopePath(relative)) {
        info.entries = info.entries.filter(entry => !veterancy.NEW_RANKS.includes(entry.name));
        applied.push('Blitzkrieg ranks 4 and 5 removed');
      }
      if (veterancy.apply(relative, data, resolve)) applied.push('veterancy');
      if (squadWeapons.apply(relative, data)) applied.push('squad weapons');
      if (weaponProduction.apply(relative, data)) applied.push('weapon production');
      if (infantryBehaviour.apply(relative, data)) applied.push('infantry behaviour');
      if (sniperSpotter.apply(relative, data)) applied.push('sniper spotter');
      if (smartRetreat.apply(relative, data)) applied.push('smart retreat');
      if (garrisonOccupants.applySquad(relative, data)) applied.push('garrison height');
      if (unitIcons.apply(relative, data)) applied.push('unit icon');
    }
    if (relative.startsWith('ebps/') && crewFlight.apply(relative, data)) applied.push('crew flight');
    if (crewPopulation.apply(relative, data)) applied.push('crew population');
    if (aiTactics.apply(relative, data)) applied.push('AI tactics');
    if (relative.startsWith('ebps/') && garrisonOccupants.apply(relative, data)) applied.push('structure occupants');
    // A squad, research or submenu toggle a building of Blitzkrieg's vehicles places (its cell and page).
    if (blitzkriegVehicles.apply(relative, data)) applied.push('blitzkrieg vehicles');
    return applied;
  }
  return {toRef, toRelative, bkFile, stockHas, readBk, copyPath, get, leaf, setLeaf, mean, round, scale, referenceBags, applyLayers};
}

module.exports = {createSource};
