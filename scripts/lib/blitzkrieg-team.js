'use strict';
// Blitzkrieg's team weapons in Hedgefire (docs/blitzkrieg-weapons.md, "Team weapons"; settings:
// config/blitzkrieg-copies.json `team`): the copies scripts/build-blitzkrieg-weapons.js writes for every
// crewed team of config/weapon-production.json (`teams`, each made by its production building), each
// naming a team of the inventory (config/blitzkrieg-weapons.json `team`).
//
// `planTeams(context)` returns {files, strings, teams, layers, ability_ranges}:
// - files: [{relative, candidate, from, gates, dropped}] for the team's Blitzkrieg squad and,
//   recursively, every attribute file such a file names that only Blitzkrieg holds (a name the mod
//   source or the stock attributes hold is used as it is). A copy goes to its own path, or under the
//   stock prefix where a stock file has that path; every reference to a copied file is moved to the
//   copy. A field naming one of Blitzkrieg's own systems (`team.drop`) is emptied; a requirement that
//   names Blitzkrieg-only state becomes required_none (`gates`); the team squad's own requirements are
//   replaced by the weapon production layer's team gate (`context.applyTeamGate`). The weapons of the
//   team's entity are scaled to the team's reference, or to their own (`team.weapons`), by
//   `context.scaleWeapon(bag, reference, own)`; a copied ability that fires one of the entity's
//   hardpoints reaches no farther than that hardpoint's weapons; then every copy gets the squad and
//   team weapon layers (`context.applyLayers`, given a resolver that reads the copies).
// - ability_ranges: the abilities so shortened, with their range before and after.
// - strings: the English texts of the Blitzkrieg UCS ids the copies name, in order of first use; the
//   copies name them by the ids `context.firstStringId` onward (localization feature blitzkrieg-team).
// - teams: per entry its squad, weapon entity, crew, required roles, its price, time and population
//   (the sums of its loadout's entities, as the engine charges a squad), and its weapons' scaling.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./rgd-edit');

const REQUIRED_NONE = 'requirements\\required_none.lua';
// UCS ids of Blitzkrieg's own strings: its file holds 15000052 to 18100503, the stock file 250 to
// 11005454 (read 2026-12-06).
const BLITZKRIEG_IDS = [15000000, 18999999];
const get = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const tables = table => (table?.entries ?? []).filter(entry => entry.value?.entries);
const isTable = entry => entry.type === 100 || entry.type === 101;

// Blitzkrieg's English strings by id (UTF-16LE with a BOM, "id<TAB>text" lines).
function readUcs(file) {
  assert(fs.existsSync(file), `${file}: Blitzkrieg's English strings are needed for the team copies' names`);
  const entries = new Map();
  for (const line of fs.readFileSync(file).subarray(2).toString('utf16le').split(/\r?\n/)) {
    const match = /^(\d+)\t(.*)$/.exec(line);
    if (match) entries.set(Number(match[1]), match[2]);
  }
  return entries;
}

// Every non-empty string leaf of `table` but $REF, and every number leaf.
function eachString(table, visit) {
  for (const entry of table.entries ?? []) {
    if (entry.value?.entries) eachString(entry.value, visit);
    else if (typeof entry.value === 'string' && entry.name !== '$REF' && entry.value !== '') visit(entry);
  }
}
function eachNumber(table, visit) {
  for (const entry of table.entries ?? []) {
    if (entry.value?.entries) eachNumber(entry.value, visit);
    else if (typeof entry.value === 'number') visit(entry);
  }
}

function planTeams(context) {
  const {copies, inventory, crewed, kit, bkFile, readBk, stockHas, modHas, copyPath, toRef, toRelative,
    scaleWeapon, applyTeamGate, applyLayers, defaultResolve, firstStringId} = context;
  const team = copies.team;
  const drop = team.drop.map(pattern => new RegExp(pattern));
  const ucs = readUcs(path.join(kit, '..', team.ucs));
  // Blitzkrieg's names that no file answers, and the file each means (config team.references).
  const references = new Map(Object.entries(team.references).map(([wrong, meant]) => [wrong.toLowerCase(), meant]));
  const files = new Map();      // copy path -> {relative, from, original, data, gates, dropped}
  const stringIds = new Map();  // Blitzkrieg id -> Hedgefire id
  const strings = [];
  const nowhere = [];           // references to files that exist nowhere: Blitzkrieg's data errors

  // What a reference names: kept (in the mod source or the stock attributes), copied (Blitzkrieg
  // only), or nowhere.
  const kindOf = relative => modHas(relative) || stockHas(relative) ? 'known' : bkFile(relative) ? 'blitzkrieg' : 'nowhere';
  const namesBlitzkrieg = node => {
    let found = false;
    eachString(node, entry => { if (/\.lua$/i.test(entry.value) && kindOf(toRelative(entry.value)) === 'blitzkrieg') found = true; });
    return found;
  };
  // A requirement naming Blitzkrieg-only state becomes required_none, wherever it stands.
  const dropGates = table => {
    let dropped = 0;
    for (const entry of table.entries ?? []) {
      if (!isTable(entry)) continue;
      const ref = entry.value.reference ?? '';
      if (ref.startsWith('requirements\\') && ref !== REQUIRED_NONE && namesBlitzkrieg(entry.value)) {
        entry.value = lib.instance(REQUIRED_NONE);
        dropped++;
      } else dropped += dropGates(entry.value);
    }
    return dropped;
  };
  const stringId = id => {
    if (!stringIds.has(id)) {
      stringIds.set(id, firstStringId + strings.length);
      strings.push(ucs.get(id));
    }
    return stringIds.get(id);
  };
  // A text of config team.names, given its id in the same range.
  const ownIds = new Map();
  const ownString = text => {
    if (!ownIds.has(text)) {
      ownIds.set(text, firstStringId + strings.length);
      strings.push(text);
    }
    return ownIds.get(text);
  };

  // Copy one Blitzkrieg file and, recursively, the Blitzkrieg-only files it names; returns its copy path.
  function copy(relative, from, edit = null) {
    const target = copyPath(relative);
    if (files.has(target)) return target;
    const original = readBk(relative);
    const data = lib.parse(original).gameData;
    eachString(data, leaf => { if (references.has(leaf.value.toLowerCase())) leaf.value = references.get(leaf.value.toLowerCase()); });
    // The edit first: what it replaces (the team squad's own requirements) is neither copied nor named.
    if (edit) edit(data);
    const entry = {relative: target, from: relative, original, data, gates: dropGates(data), dropped: []};
    files.set(target, entry);  // before the walk: references may loop
    const queued = [];
    eachString(data, leaf => {
      if (!/\.lua$/i.test(leaf.value)) return;
      const named = toRelative(leaf.value);
      if (drop.some(pattern => pattern.test(named))) { entry.dropped.push(named); leaf.value = ''; return; }
      const kind = kindOf(named);
      if (kind === 'known') return;
      if (kind === 'nowhere') { nowhere.push(`${relative}: ${leaf.value}`); return; }
      queued.push(named);
      leaf.value = toRef(copyPath(named));
    });
    eachNumber(data, leaf => {
      if (leaf.value >= BLITZKRIEG_IDS[0] && leaf.value <= BLITZKRIEG_IDS[1] && ucs.has(leaf.value)) leaf.value = stringId(leaf.value);
    });
    for (const named of queued) copy(named, relative);
    return target;
  }
  // A file's data as the build will write it: a planned copy, else the mod source's or stock.
  const resolve = relative => files.get(relative)?.data ?? defaultResolve(relative);
  // An entity's hardpoints by number (hardpoint_01 is 1, as an ability's use_hardpoint counts them),
  // each with the weapons it holds.
  const hardpointsOf = data => tables(get(get(data, 'combat_ext'), 'hardpoints')).map(hardpoint => ({
    index: Number(/^hardpoint_(\d+)$/.exec(hardpoint.name)?.[1]),
    weapons: tables(get(hardpoint.value, 'weapon_table')).map(slot => get(slot.value, 'weapon')).filter(Boolean).map(toRelative),
  }));
  const usedHardpoints = data => {
    const used = new Set();
    eachNumber(data, leaf => { if (leaf.name === 'use_hardpoint' && leaf.value > 0) used.add(leaf.value); });
    return used;
  };

  const teams = [];
  const entities = new Map();     // team id -> {squad, entity}
  const usedWeapons = new Set();  // config team.weapons keys applied
  const usedNames = new Set();    // config team.names keys applied
  for (const weapon of crewed) {
    const source = inventory.team.find(entry => `${entry.army}:${entry.id}` === weapon.team);
    assert(source, `${weapon.id}: no inventory team ${weapon.team}`);
    const root = team.squads[weapon.team] ?? source.squads[0];
    assert(source.squads.includes(root), `${weapon.team}: ${root} is not one of its squads`);
    assert.equal(copyPath(root), weapon.squad, `${weapon.id}: config/weapon-production.json squad must be ${copyPath(root)}`);
    copy(root, null, data => applyTeamGate(weapon, data));

    // The loadout: the team weapon and its crew, and the squad's price, time and population.
    const total = {manpower: 0, munition: 0, fuel: 0, seconds: 0, population: 0};
    let entity = null;
    const crew = [];
    for (const row of tables(get(get(resolve(weapon.squad), 'squad_loadout_ext'), 'unit_list'))) {
      const type = get(get(row.value, 'type'), 'type');
      const count = get(row.value, 'num');
      if (!type || !count) continue;
      const relative = toRelative(type);
      const data = resolve(relative);
      const cost = get(get(data, 'cost_ext'), 'time_cost');
      for (const name of ['manpower', 'munition', 'fuel']) total[name] += (get(get(cost, 'cost'), name) ?? 0) * count;
      total.seconds += (get(cost, 'time_seconds') ?? 0) * count;
      total.population += (get(get(data, 'population_ext'), 'personnel_pop') ?? 0) * count;
      if (get(data, 'team_weapon_ext')) {
        assert.equal(entity, null, `${weapon.squad}: two team weapons`);
        entity = {relative, data, roles: tables(get(get(data, 'team_weapon_ext'), 'role_list')).filter(role => get(role.value, 'required')).length};
      } else crew.push({entity: relative, count});
    }
    assert(entity, `${weapon.squad}: no team weapon in its loadout`);
    for (const name of Object.keys(total)) total[name] = Math.round(total[name] * 100) / 100;

    // The team weapon's own requirements are Blitzkrieg's for building it as an emplacement (the Maxson's
    // Airborne doctrine, the Pak 43's phase 4 and Defensive doctrine); the team's gate is on the squad.
    const entityFile = files.get(entity.relative);
    for (const entry of get(get(entityFile?.data, 'requirement_ext'), 'requirement_table')?.entries ?? []) {
      const ref = isTable(entry) ? entry.value.reference ?? '' : '';
      if (ref.startsWith('requirements\\') && ref !== REQUIRED_NONE) {
        entry.value = lib.instance(REQUIRED_NONE);
        entityFile.gates++;
      }
    }

    // The names config team.names gives where Blitzkrieg's would mislead in the building: the squad's
    // name, help and extra text (a text, or a stock string id) and the team weapon's name.
    const named = team.names?.[weapon.id];
    if (named) {
      usedNames.add(weapon.id);
      const text = value => (typeof value === 'number' ? value : ownString(value));
      const squadUi = lib.field(files.get(weapon.squad).data, 'squad_ui_ext').value;
      for (const [key, field] of [['squad', 'screen_name'], ['help', 'help_text'], ['extra', 'extra_text']]) {
        if (named[key] !== undefined) lib.setField(squadUi, field, text(named[key]));
      }
      if (named.entity !== undefined) {
        assert(files.has(entity.relative), `${weapon.id}: team.names renames ${entity.relative}, which is not a copy`);
        lib.setField(lib.field(files.get(entity.relative).data, 'ui_ext').value, 'screen_name', text(named.entity));
      }
    }

    // The team weapon's own weapons, scaled where they are copies: to the team's reference, or to the
    // references config team.weapons gives the weapon (by Blitzkrieg's path). A weapon two teams share
    // is scaled once, by the first.
    const scaling = [];
    for (const relative of [...new Set(hardpointsOf(entity.data).flatMap(hardpoint => hardpoint.weapons))]) {
      const file = files.get(relative);
      if (!file) continue;
      if (file.scaledBy) { scaling.push({weapon: relative, scaled_by: file.scaledBy}); continue; }
      file.scaledBy = weapon.id;
      const own = team.weapons?.[file.from];
      if (own) usedWeapons.add(file.from);
      scaling.push({weapon: relative, reference: source.reference,
        ...(own ? {own: {ranges: own.ranges, statistics: own.statistics, range_factor: own.range_factor}} : {}),
        ...scaleWeapon(lib.field(file.data, 'weapon_bag').value, source.reference, own ?? {})});
    }
    teams.push({id: weapon.id, team: weapon.team, army: source.army, class: source.class, squad: weapon.squad, entity: entity.relative,
      required_roles: entity.roles, crew, ...total, scaling});
    entities.set(weapon.id, {squad: weapon.squad, entity: entity.relative});
  }

  assert.equal(nowhere.length, 0, `References to files that are nowhere (give each its file in config/blitzkrieg-copies.json team.references):\n${nowhere.join('\n')}`);
  for (const from of Object.keys(team.weapons ?? {})) {
    assert(usedWeapons.has(from), `config/blitzkrieg-copies.json team.weapons names ${from}, which no team's copy scales`);
  }
  for (const id of Object.keys(team.names ?? {})) assert(usedNames.has(id), `config/blitzkrieg-copies.json team.names names ${id}, which is no team of config/weapon-production.json`);

  // A copied ability that fires a hardpoint of a team weapon reaches no farther than that hardpoint's
  // weapons, as the stock barrages reach their weapon's range (ally_sync_mortar_barrage 75 m, the 60 mm
  // mortar's barrage 75 m): Blitzkrieg's barrages are longer than the scaled weapons.
  const limits = new Map();  // ability copy path -> {range, by: [team ids]}
  for (const built of teams) {
    const {squad, entity} = entities.get(built.id);
    const hardpoints = hardpointsOf(resolve(entity));
    const abilities = new Set();
    for (const relative of [squad, entity]) {
      eachString(resolve(relative), leaf => {
        const named = /\.lua$/i.test(leaf.value) ? toRelative(leaf.value) : '';
        if (named.startsWith('abilities/') && files.has(named)) abilities.add(named);
      });
    }
    for (const ability of abilities) {
      for (const index of usedHardpoints(files.get(ability).data)) {
        const fired = hardpoints.find(hardpoint => hardpoint.index === index);
        if (!fired || !fired.weapons.length) continue;
        const reach = Math.max(...fired.weapons.map(relative => get(get(get(resolve(relative), 'weapon_bag'), 'range'), 'max')));
        const limit = limits.get(ability) ?? {range: Infinity, by: []};
        limits.set(ability, {range: Math.min(limit.range, reach), by: [...limit.by, built.id]});
      }
    }
  }
  const abilityRanges = [];
  for (const [ability, limit] of limits) {
    const bag = lib.field(files.get(ability).data, 'ability_bag').value;
    const range = get(bag, 'range');
    if (typeof range === 'number' && range > limit.range) {
      lib.setField(bag, 'range', Math.fround(limit.range));
      abilityRanges.push({ability, range: [range, limit.range], teams: limit.by});
    }
  }

  // The squad and team weapon layers, read against the copies, then the bytes.
  const layers = [];
  for (const file of files.values()) {
    const applied = applyLayers(file.relative, file.data, resolve);
    if (applied.length) layers.push({file: file.relative, layers: applied});
  }
  const planned = [...files.values()].map(({relative, from, original, data, gates, dropped}) =>
    ({relative, from, candidate: lib.rebuild(original, data), gates, dropped}));
  return {files: planned, strings, teams, layers, ability_ranges: abilityRanges};
}

module.exports = {planTeams, readUcs};
