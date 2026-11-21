'use strict';
// Scale weapon ranges (snipers, machine guns, infantry anti-tank launchers, tank and tank destroyer
// guns, anti-tank guns) and, for the first three groups, their sight.
// Scope and exclusions: docs/range-sight.md. Targets: config/range-sight.json.
//
//   node scripts/set-range-sight.js --write   build source overrides from vanilla
//   node scripts/set-range-sight.js --check   verify source overrides match the plan
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./lib/rgd-edit');

const args = process.argv.slice(2);
assert(args.length === 1 && ['--write', '--check'].includes(args[0]), 'Use --write or --check');
const write = args[0] === '--write';
const config = lib.readConfig('range-sight.json');
const plan = lib.plannedFloatEdits();
const SIGHT_MODIFIER = 'modifiers\\sight_radius_modifier.lua';
const APPLY_MODIFIERS = 'action\\critical_action\\apply_modifiers_action.lua';
const NO_ACTION = 'action\\critical_action\\no_action.lua';
const ref = table => lib.field(table, '$REF').value;

// --- Float edits: weapon ranges and entity sight -------------------------------
const floatResults = [];
for (const [relative, edits] of plan) {
  const own = edits.filter(edit => edit.feature.startsWith('range-sight:'));
  if (!own.length) continue;
  const candidate = lib.buildFloatFile(relative, plan);
  const others = edits.filter(edit => !edit.feature.startsWith('range-sight:'));
  // The state before this feature existed, which --write may replace.
  const previous = others.length ? [lib.patchFloats(lib.readVanilla(relative), others)] : [];
  floatResults.push({relative, candidate, previous, edits: own.map(({feature, route, from, to}) =>
    ({feature, field: route.join('.'), from, to}))});
}

// --- Structural edits: sight modifier on anti-tank slot items -------------------
const infantryAt = config.groups.infantry_anti_tank;
const donor = lib.parse(lib.readVanilla(infantryAt.sight_modifier_donor)).gameData;
const donorActions = lib.fieldAt(donor, ['slot_item_bag', 'on_add_actions']).value;
const donorAction = donorActions.entries.find(entry => entry.value?.entries && ref(entry.value) === APPLY_MODIFIERS);
assert(donorAction, 'The donor slot item must apply modifiers on add');
const donorModifiers = lib.field(donorAction.value, 'modifiers').value.entries.filter(entry => entry.value?.entries);
// Entries are stored in hash order, so select by blueprint rather than position.
const realModifiers = donorModifiers.filter(entry => !/no_modifier/.test(ref(entry.value)));
assert.equal(realModifiers.length, 1, 'The donor must hold exactly one real modifier');
const donorSight = realModifiers[0];
assert.equal(ref(donorSight.value), SIGHT_MODIFIER, 'The donor modifier must be a sight radius modifier');

const slotResults = infantryAt.sight_slot_items.map(relative => {
  const original = lib.readVanilla(relative);
  const data = structuredClone(lib.parse(original).gameData);
  const bag = lib.field(data, 'slot_item_bag').value;
  assert.equal(lib.field(bag, 'owner_type').value, 'squad', `Expected a squad-owned item: ${relative}`);
  const actions = lib.field(bag, 'on_add_actions').value;
  const slot = lib.field(actions, 'action_01');
  assert.equal(ref(slot.value), NO_ACTION, `action_01 must be free: ${relative}`);
  slot.value = structuredClone(donorAction.value);
  const modifier = lib.field(lib.field(slot.value, 'modifiers').value, donorSight.name).value;
  lib.field(modifier, 'application_type').value = 'apply_to_entity';
  lib.field(modifier, 'usage_type').value = 'multiplication';
  // The donor is exclusive; keep this one stackable with veterancy and other sight modifiers.
  lib.field(modifier, 'exclusive').value = false;
  lib.field(modifier, 'value').value = Math.fround(infantryAt.sight_multiplier);
  lib.field(slot.value, 'duration').value = 0;
  lib.field(slot.value, 'permanent').value = false;
  return {relative, candidate: lib.rebuild(original, data), previous: [],
    edits: [{feature: 'range-sight:infantry_anti_tank', field: 'slot_item_bag.on_add_actions.action_01',
      from: 'no_action', to: `apply_modifiers: sight_radius_modifier x${infantryAt.sight_multiplier} (apply_to_entity)`}]};
});

// --- Configuration sanity -------------------------------------------------------
const listed = Object.values(config.groups).flatMap(group => [...group.weapons, ...(group.sight_entities ?? []), ...(group.sight_slot_items ?? [])]);
assert.equal(new Set(listed).size, listed.length, 'A target is listed twice');
assert.equal(floatResults.length + slotResults.length, listed.length, 'Every listed target must produce exactly one file');

// --- Write or verify ------------------------------------------------------------
const results = [...floatResults, ...slotResults];
if (write) for (const item of results) lib.writeSource(item.relative, item.candidate, item.previous);
for (const item of results) {
  assert(lib.readSource(item.relative).equals(item.candidate), `Source differs from the plan: ${item.relative}`);
}

const report = {
  ok: true,
  base: 'Original Tales of Valor 2.602',
  multipliers: Object.fromEntries(Object.entries(config.groups).map(([name, group]) =>
    [name, {range: group.range_multiplier, sight: group.sight_multiplier}])),
  range_fields: ['weapon_bag.range.max', ...config.range_bands.map(band => `weapon_bag.range.mid.${band}`)],
  files: results.map(({relative, candidate, edits}) => ({file: relative, sha256: lib.sha(candidate), edits})),
  verification: 'Each file decodes to vanilla plus exactly the listed edits; header, non-data chunks and CRC are valid.',
  game_started: false,
  runtime_validation: {
    Skirmish: 'Tank and anti-tank guns: harness case cannon_range, every army (docs/range-sight.md). Snipers, machine guns and launchers: pending user test',
    Campaign: 'Pending fresh mission test', LAN: 'Pending identical-mod peer test'},
};
fs.writeFileSync(path.join(lib.kit, 'reports/range-sight-verification.json'), JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify({ok: true, mode: write ? 'source written' : 'source verified',
  weapons: listed.filter(item => item.startsWith('weapon/')).length,
  sight_entities: floatResults.filter(item => item.relative.startsWith('ebps/')).length,
  sight_slot_items: slotResults.length, game_started: false}, null, 2));
