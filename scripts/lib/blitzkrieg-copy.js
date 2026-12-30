'use strict';
// Blitzkrieg's attribute files copied into Hedgefire, self-contained (docs/blitzkrieg-architecture.md,
// "Copying from Blitzkrieg"): the copier Blitzkrieg's team weapons (scripts/lib/blitzkrieg-team.js) and
// its vehicles (scripts/build-blitzkrieg-vehicles.js) share.
//
// `createCopier(context)` returns {copy, files, resolve, strings, ownString, nowhere}:
// - copy(relative, from, edit): one Blitzkrieg file and, recursively, every attribute file it names that
//   only Blitzkrieg holds (a name the mod source or the stock attributes hold is used as it is, but for the
//   stock paths of `context.fromBlitzkrieg`, whose Blitzkrieg version is copied), each at
//   `context.copyPath(relative)` (its own path, or under the stock prefix where a stock file has that
//   path), every reference to a copied file moved to the copy; returns the copy path. `edit(data)` runs
//   first (what it replaces is neither copied nor named); `context.edit(relative, data)` before it, for every file wherever the walk
//   meets it. A name of `context.references` is replaced by
//   the file it means, and a name with the binary extension (.rgd) by its .lua name; a field naming a file
//   of `context.drop` is emptied; Blitzkrieg's UCS ids become ids from `context.firstStringId` on, in order
//   of first use.
// - Gates: a requirement that names Blitzkrieg-only state is put to `context.gate(node, inOr)` (`inOr`: the node
//   is a branch of an OR expression): 'drop' makes it required_none, always met (counted in the file's `gates`),
//   'never' a requirement no player meets (`never`, counted too), 'keep' leaves it (the walk then copies what it
//   names; the gate may first rewrite the node), 'recurse' looks inside it (a binary expression). Without
//   `context.gate` every such requirement is dropped.
// - files: copy path -> {relative, from, original, data, gates, dropped}; resolve(relative): a planned
//   copy's data, else `context.defaultResolve(relative)`.
// - strings: the texts of the Hedgefire ids, in order; ownString(text): a text of Hedgefire's own, given
//   the next id; nowhere: references to files that exist nowhere (Blitzkrieg's data errors).
const fs = require('node:fs');
const assert = require('node:assert/strict');
const lib = require('./rgd-edit');
const REQUIRED_NONE = 'requirements\\required_none.lua';
const UNARY = 'requirements\\required_unary_expr.lua';
// A requirement no player meets, for a condition on state Hedgefire never has (a Blitzkrieg-only gun a fire
// direction ability calls on): NOT of a table of required_none, which always holds, written as the stock data
// writes a NOT (required_unary_expr with operation "not": abilities/camouflage_toggled_hetzer.rgd; the
// template's operation is empty). `reason` is the replaced requirement's, so that what it hid it still hides.
function never(reason) {
  const node = lib.instance(UNARY);
  lib.setField(node, 'operation', 'not');
  if (typeof reason === 'string') lib.setField(node, 'reason', reason);
  return node;
}
// An attribute path in Blitzkrieg's reference form with the binary file's extension (weapon\...\x.rgd).
const BINARY_NAME = /^[a-z0-9_]+(\\[^\\]+)+\.rgd$/i;
// UCS ids of Blitzkrieg's own strings: its file holds 15000052 to 18100503, the stock file 250 to
// 11005454 (read 2026-12-06).
const BLITZKRIEG_IDS = [15000000, 18999999];
const get = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const tables = table => (table?.entries ?? []).filter(entry => entry.value?.entries);
const isTable = entry => entry.type === 100 || entry.type === 101;

// Blitzkrieg's English strings by id (UTF-16LE with a BOM, "id<TAB>text" lines).
function readUcs(file) {
  assert(fs.existsSync(file), `${file}: Blitzkrieg's English strings are needed for the copies' names`);
  const entries = new Map();
  for (const line of fs.readFileSync(file).subarray(2).toString('utf16le').split(/\r?\n/)) {
    const match = /^(\d+)\t(.*)$/.exec(line);
    if (match) entries.set(Number(match[1]), match[2]);
  }
  return entries;
}

// Whether Blitzkrieg's version of a stock upgrade is the stock upgrade itself: the same screen name.
// Blitzkrieg gives most of its commander tree nodes the stock nodes' names with its own content (its
// allied_armor_00 is "Research: M4A3(76)W Sherman", the stock one "Raid"), and keeps a few as they are (its
// royal_engineers_11): docs/blitzkrieg-architecture.md, "Copying from Blitzkrieg", rule 10.
const screenName = data => get(get(get(data, 'upgrade_bag'), 'ui_info'), 'screen_name');
const sameUpgrade = (stockData, bkData) => screenName(stockData) === screenName(bkData);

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

function createCopier(context) {
  const {bkFile, readBk, stockHas, modHas, copyPath, toRef, toRelative, defaultResolve, firstStringId, ucs} = context;
  const references = context.references ?? new Map();
  const drop = context.drop ?? [];
  const gate = context.gate ?? (() => 'drop');
  // Stock paths whose Blitzkrieg version the copies take, copied under the stock prefix like a Blitzkrieg-only
  // file (`context.fromBlitzkrieg`): the Panzer Elite Panzer IV entity, which no stock weapon arms.
  const fromBlitzkrieg = context.fromBlitzkrieg ?? new Set();
  const files = new Map();      // copy path -> {relative, from, original, data, gates, dropped}
  const stringIds = new Map();  // Blitzkrieg id -> Hedgefire id
  const strings = [];
  const nowhere = [];

  // What a reference names: kept (in the mod source or the stock attributes), copied (Blitzkrieg
  // only, or a stock path of `fromBlitzkrieg`), or nowhere.
  const kindOf = relative => fromBlitzkrieg.has(relative) ? 'blitzkrieg'
    : modHas(relative) || stockHas(relative) ? 'known' : bkFile(relative) ? 'blitzkrieg' : 'nowhere';
  const namesBlitzkrieg = node => {
    let found = false;
    eachString(node, entry => { if (/\.lua$/i.test(entry.value) && kindOf(toRelative(entry.value)) === 'blitzkrieg') found = true; });
    return found;
  };
  // Each requirement naming Blitzkrieg-only state, wherever it stands, put to the gate policy with whether it is a
  // branch of an OR (the requirement tables of a binary expression whose operation is "or"; a table of
  // requirements and an AND hold when all of theirs do).
  const applyGates = (table, inOr = false) => {
    let dropped = 0;
    for (const entry of table.entries ?? []) {
      if (!isTable(entry)) continue;
      const ref = entry.value.reference ?? '';
      if (ref.startsWith('requirements\\') && ref !== REQUIRED_NONE && namesBlitzkrieg(entry.value)) {
        const verdict = gate(entry.value, inOr);
        assert(['drop', 'never', 'keep', 'recurse'].includes(verdict), `gate: ${verdict} is no verdict`);
        if (verdict === 'drop') {
          entry.value = lib.instance(REQUIRED_NONE);
          dropped++;
        } else if (verdict === 'never') {
          entry.value = never(get(entry.value, 'reason'));
          dropped++;
        } else if (verdict === 'recurse') dropped += applyGates(entry.value, get(entry.value, 'operation') === 'or');
      } else dropped += applyGates(entry.value, ref.startsWith('requirements\\') ? get(entry.value, 'operation') === 'or' : inOr);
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
  const ownIds = new Map();
  const ownString = text => {
    if (!ownIds.has(text)) {
      ownIds.set(text, firstStringId + strings.length);
      strings.push(text);
    }
    return ownIds.get(text);
  };

  function copy(relative, from, edit = null) {
    const target = copyPath(relative);
    if (files.has(target)) return target;
    const original = readBk(relative);
    const data = lib.parse(original).gameData;
    eachString(data, leaf => {
      if (references.has(leaf.value.toLowerCase())) leaf.value = references.get(leaf.value.toLowerCase());
      // A name with the binary extension means the attribute file of that name, as the game's names end in
      // .lua (docs/blitzkrieg-architecture.md, "Copying from Blitzkrieg", rule 11): Blitzkrieg gives such
      // names to entities, guns, projectiles and slot items, one leading to the next.
      else if (BINARY_NAME.test(leaf.value)) leaf.value = leaf.value.replace(/\.rgd$/i, '.lua');
    });
    context.edit?.(relative, data);
    if (edit) edit(data);
    const entry = {relative: target, from: relative, original, data, gates: applyGates(data), dropped: []};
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
    // The rank marker belongs to Hedgefire. Add it after resolving the copied references.
    // Ordinary infantry keep their standing bonus at every rank.
    if (relative === 'abilities/infmoving_penalties.rgd' || relative === 'abilities/sniper_sight_bonus.rgd') {
      const requirements = lib.fieldAt(data, ['ability_bag', 'requirements']).value;
      assert.equal(lib.field(requirements, 'required_2').value.reference, REQUIRED_NONE);
      const gate = lib.instance('requirements\\required_squad_upgrade.lua');
      lib.setField(gate, 'reason', 'usage');
      lib.setField(gate, 'is_present', false);
      lib.setField(gate, 'upgrade_name', require('./sniper-spotter').rank5Marker);
      lib.replaceNode(requirements, 'required_2', gate);
      if (relative === 'abilities/sniper_sight_bonus.rgd') {
        assert.equal(lib.field(requirements, 'required_3').value.reference, REQUIRED_NONE);
        // Only the US first star grants x1.2 sight. Exclude its extra +10 m from then on,
        // leaving (35 + 20) * 1.2 = 66 m without changing the first three stock ranks.
        const exclude = never('usage');
        const conditions = lib.field(exclude, 'requirement_table').value;
        const race = lib.instance('requirements\\required_race.lua');
        lib.setField(race, 'race', 'racebps\\allied_rifle_company.lua');
        const first = lib.instance('requirements\\required_squad_veterancy.lua');
        lib.setField(first, 'veterancy_rank', 1);
        lib.replaceNode(conditions, 'required_1', race);
        lib.replaceNode(conditions, 'required_2', first);
        lib.replaceNode(requirements, 'required_3', exclude);
      }
    }
    return target;
  }
  const resolve = relative => files.get(relative)?.data ?? defaultResolve(relative);
  return {copy, files, resolve, strings, ownString, nowhere, kindOf};
}

module.exports = {createCopier, readUcs, eachString, eachNumber, sameUpgrade, never, REQUIRED_NONE, get, tables, isTable};
