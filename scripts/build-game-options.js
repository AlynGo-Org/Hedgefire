'use strict';
// Hedgefire's lobby options (docs/game-options.md): the options' strings in the mod's English UCS and
// the SCAR module that applies them, from config/game-options.json. The engine module's option table
// names the strings by id (scripts/build-engine-dll.py), and the lobby shows them in its rows.
//
//   node scripts/build-game-options.js           write the strings, the SCAR module and the report
//   node scripts/build-game-options.js --check   verify the mod source matches the plan
//
// Writes:
// - the options' labels, help and values, and the reserve counter's text, into Locale/English/Hedgefire.ucs;
// - Data/scar/hedgefire_game_options.scar from scripts/templates/game-options.scar with each option's
//   effects and the lists derived here from the stock and the mod's data, and the mod's scarutil.scar
//   (scripts/lib/scarutil.js);
// - reports/game-options-verification.json.
// The lists, per army (each blueprint is the stock one or the mod's copy):
// - infantry only: the squads a player may not make (an AI vehicle class, unless it carries a British
//   HQ truck, which is a base; or a towed gun, a squad with a gun's entity), the emplacements (gun
//   nests and bunkers, not trenches) and the abilities that call in such squads;
// - reserves: the squads whose men count (infantry and towed guns, not the shops' stand-ins), the
//   entities in them that are no soldiers (team weapons), and the sniper's Spotter upgrade, locked at zero;
// - Company Commanders Off: every upgrade of the army's commander trees (the race blueprint's
//   company_commander_tree_NN, each tree's choice, lock_upgrade, and its upgrade_rowNN_colNN), which
//   luaconsts.scar's UPG.COMMANDER_TREE lists only in part (no Panzer Elite tree).
// No attribute file changes. In-game test: tests/runtime/cases/game_options.scar.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./lib/rgd-edit');
const companyCommanders = require('./lib/company-commanders');
const localization = require('./lib/localization');
const scarutil = require('./lib/scarutil');

const args = process.argv.slice(2);
const write = !args.includes('--check');
const FEATURE = 'game-options';
const SETTINGS = path.join(lib.kit, 'config/game-options.json');
const MODULE = 'Data/scar/hedgefire_game_options.scar';
const TEMPLATE = 'scripts/templates/game-options.scar';
const REPORT = path.join(lib.kit, 'reports/game-options-verification.json');
const INTERVAL = 0.5; // s, the reserves rule
const RACES = ['allies', 'allies_commonwealth', 'axis', 'axis_panzer_elite'];
const VEHICLE_CLASSES = new Set(['aiclass_light_vehicle', 'aiclass_medium_vehicle', 'aiclass_heavy_vehicle']);
const INFANTRY_CLASS = 'aiclass_infantry';
// A towed gun's own entity: typed no_vehicle_button, or typed team_weapon in an army's vehicles folder
// (the British guns carry only team_weapon, as the machine guns' props in the props folders do).
const GUN_TYPE = 'no_vehicle_button';
const TEAM_WEAPON_TYPE = 'team_weapon';
const ARMY_VEHICLES = /^ebps\/races\/[^/]+\/vehicles\//;
const BASE_TRUCK_TYPE = 'mobile_hq';                         // the British HQ trucks, the army's base
const EMPLACEMENT_TYPES = ['defence_building', 'commonwealth_emplacements'];
const TRENCH_TYPE = 'ambient_building';                      // slit trenches, which stay
const NOT_SOLDIER_TYPES = ['vehicle', GUN_TYPE, TEAM_WEAPON_TYPE];
const RACE_BLUEPRINTS = {allies: 'racebps/allied_rifle_company.rgd', allies_commonwealth: 'racebps/allied_commonwealth.rgd',
  axis: 'racebps/axis_infantry_company.rgd', axis_panzer_elite: 'racebps/axis_panzer_elite.rgd'};
const TREE_KEY = /^company_commander_tree_\d+$/;               // race_bag: the army's commander trees
const TREE_UPGRADE_KEY = /^(lock_upgrade|upgrade_row\d+_col\d+)$/; // commander_tree_bag: the choice and its upgrades

const settings = JSON.parse(fs.readFileSync(SETTINGS, 'utf8'));
const optional = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const strings = (table, out = []) => {
  for (const entry of table?.entries ?? []) {
    if (entry.name === '$REF') continue;
    if (entry.value && typeof entry.value === 'object') strings(entry.value, out);
    else if (typeof entry.value === 'string' && entry.value) out.push(entry.value);
  }
  return out;
};
const toRelative = ref => ref.replaceAll('\\', '/').replace(/\.lua$/, '.rgd').toLowerCase();
const luaPath = relative => relative.replace(/\.rgd$/, '.lua');
const luaNumber = value => String(Number(value.toPrecision(6)));
const walk = folder => fs.existsSync(folder) ? fs.readdirSync(folder, {withFileTypes: true}).flatMap(entry =>
  entry.isDirectory() ? walk(path.join(folder, entry.name)) : entry.name.endsWith('.rgd') ? [path.join(folder, entry.name)] : []) : [];
const relativeTo = (root, file) => path.relative(root, file).split(path.sep).join('/').toLowerCase();
// The stock blueprints of a folder and the mod's own (a mod copy of a stock file is read in its place).
const blueprints = folder => [...new Set([
  ...walk(path.join(lib.vanilla, folder)).map(file => relativeTo(lib.vanilla, file)),
  ...walk(path.join(lib.source, folder)).map(file => relativeTo(lib.source, file)),
])].sort();
const readData = relative => lib.parse(fs.existsSync(path.join(lib.source, relative)) ? lib.readSource(relative) : lib.readVanilla(relative)).gameData;
const dataPath = relative => path.join(lib.places.source, 'Hedgefire', relative);
const failures = [];
const verify = (ok, message) => { if (!ok) failures.push(message); };

// --- The settings ---------------------------------------------------------------------------------
assert.equal(settings.first_string_id, localization.firstId(FEATURE), 'config/game-options.json and scripts/lib/localization.js disagree on the first string id');
const option = id => settings.options.find(item => item.id === id);
const written = index => index >= 0 && index < settings.strings.length && typeof settings.strings[index] === 'string';
for (const item of settings.options) {
  for (const index of [item.label, item.help, ...item.values]) assert(written(index), `${item.id}: string ${index} is not in the settings`);
}
// Obj_Create reads a string id as a 32-bit float: above 2^24 only an even id arrives unchanged.
for (const [part, index] of Object.entries(settings.reserve_counter)) {
  assert(written(index) && (settings.first_string_id + index) % 2 === 0, `the reserve counter's ${part} needs a written string with an even id (string ${index})`);
}
const byIndex = (list, id) => {
  assert.equal(list.length, option(id).values.length, `${id}: one effect per value`);
  return list.map((value, index) => [index, value]).filter(([, value]) => value !== null);
};
const caps = byIndex(option('HFPC').effect.population_caps, 'HFPC');
const factors = byIndex(option('HFIN').effect.income_factors, 'HFIN');
const soldiers = byIndex(option('HFRS').effect.soldiers, 'HFRS');
const stringId = index => settings.first_string_id + index;

// --- The data ---------------------------------------------------------------------------------
const types = new Map(); // ebps relative -> unit types
const typesOf = relative => {
  if (!types.has(relative)) types.set(relative, fs.existsSync(path.join(lib.source, relative)) || fs.existsSync(path.join(lib.vanilla, relative))
    ? strings(optional(optional(readData(relative), 'type_ext'), 'unit_type_list')) : []);
  return types.get(relative);
};
const standin = lib.readConfig('weapon-production.json').standin.folder;
const crewWeapons = new Set(lib.readConfig('crew-flight.json').weapons);
const spotterUpgrade = lib.readConfig('sniper-spotter.json').upgrade.file;
const squads = RACES.flatMap(race => blueprints(`sbps/races/${race}`).map(relative => {
  const data = readData(relative);
  const units = optional(optional(data, 'squad_loadout_ext'), 'unit_list');
  const entities = (units?.entries ?? []).filter(entry => entry.name !== '$REF')
    .map(entry => optional(optional(entry.value, 'type'), 'type')).filter(Boolean).map(toRelative);
  return {relative, race, entities, kind: optional(optional(data, 'squad_ai_ext'), 'class_type'),
    standin: relative.split('/').includes(standin)};
}));
const baseTruck = squad => squad.entities.some(entity => typesOf(entity).includes(BASE_TRUCK_TYPE));
// Or any team weapon (team_weapon_ext) in an army's vehicles folder: Blitzkrieg's 300 mm Nebelwerfer, a
// towed launcher on the shops' heavy weapons page, is typed a vehicle only (scratch survey, 2026-12-06:
// the only entity of the vehicles folders the types alone miss).
const teamWeapon = relative => (fs.existsSync(path.join(lib.source, relative)) || fs.existsSync(path.join(lib.vanilla, relative)))
  && optional(readData(relative), 'team_weapon_ext') !== undefined;
const gun = entity => typesOf(entity).includes(GUN_TYPE)
  || (ARMY_VEHICLES.test(entity) && (typesOf(entity).includes(TEAM_WEAPON_TYPE) || teamWeapon(entity)));
const towed = squad => squad.entities.some(gun);
const locked = squad => !squad.standin && ((VEHICLE_CLASSES.has(squad.kind) && !baseTruck(squad)) || towed(squad));
const counted = squad => !squad.standin && (squad.kind === INFANTRY_CLASS || towed(squad));
const emplacement = relative => { const list = typesOf(relative); return list.some(type => EMPLACEMENT_TYPES.includes(type)) && !list.includes(TRENCH_TYPE); };
const lockedPaths = new Set(squads.filter(locked).map(squad => squad.relative));
// A builder can finish a gun as an entity. Its crew then appears without going through
// the squad queue. Cover both on_construction_squad and the nests' completion actions.
const countedPaths = new Set(squads.filter(counted).map(squad => squad.relative));
const crews = new Map();
for (const race of RACES) {
  for (const relative of blueprints(`ebps/races/${race}`)) {
    const outputs = strings(optional(readData(relative), 'construction_ext')).filter(v => /^sbps[\\/]/i.test(v)).map(toRelative);
    if (outputs.length) crews.set(relative, outputs);
  }
}
const brings = (relative, paths) => crews.get(relative)?.some(squad => paths.has(squad)) ?? false;
const crewBuildings = [...crews.keys()].filter(relative => brings(relative, countedPaths)).sort();
const callins = blueprints('abilities').filter(relative => strings(readData(relative)).some(text => /sbps/i.test(text) && lockedPaths.has(toRelative(text))));
// A production lock does not cover reinforcements, paradrops or squads placed by abilities.
// Match their outputs only. A requirement or a target filter can name infantry too.
const soldierCalls = blueprints('abilities').filter(relative => {
  const actions = optional(optional(readData(relative), 'ability_bag'), 'action_list');
  const creates = node => (node?.entries ?? []).some(entry => entry.value?.entries
    ? creates(entry.value)
    : /^(squad_\d+|squad_to_spawn|squad_name)$/.test(entry.name) && typeof entry.value === 'string' && countedPaths.has(toRelative(entry.value)));
  return creates(actions);
});
const infantryOnly = Object.fromEntries(RACES.map(race => [race, {
  squads: squads.filter(squad => squad.race === race && locked(squad)).map(squad => squad.relative),
  entities: blueprints(`ebps/races/${race}`).filter(relative => emplacement(relative) || brings(relative, lockedPaths)),
}]));
const infantry = Object.fromEntries(RACES.map(race => [race, squads.filter(squad => squad.race === race && counted(squad)).map(squad => squad.relative)]));
const noSoldiers = [...new Set(squads.filter(counted).flatMap(squad => squad.entities))]
  .filter(entity => crewWeapons.has(entity) || typesOf(entity).some(type => NOT_SOLDIER_TYPES.includes(type))).sort();
const treesOf = race => (optional(readData(RACE_BLUEPRINTS[race]), 'race_bag')?.entries ?? [])
  .filter(entry => TREE_KEY.test(entry.name) && typeof entry.value === 'string' && entry.value).map(entry => toRelative(entry.value));
const commanderTree = Object.fromEntries(RACES.map(race => [race, [...new Set(treesOf(race).flatMap(tree =>
  (optional(readData(tree), 'commander_tree_bag')?.entries ?? [])
    .filter(entry => TREE_UPGRADE_KEY.test(entry.name) && typeof entry.value === 'string' && entry.value).map(entry => toRelative(entry.value))))].sort()]));

// The design's cases (docs/game-options.md, "The options"; tests/runtime/cases/game_options.scar).
const has = (list, relative) => list.includes(relative);
for (const relative of ['sbps/races/allies/vehicles/jeep_squad.rgd', 'sbps/races/allies/vehicles/m4_sherman_squad.rgd',
  'sbps/races/allies/vehicles/m1_57mm_at_squad.rgd', 'sbps/races/allies/vehicles/m2a1_105mm_howitzer_squad.rgd']) verify(has(infantryOnly.allies.squads, relative), `${relative}: not locked`);
// Every towed gun of the armies (the squads that serve one in crew flight's list, docs/crew-flight.md).
for (const relative of ['sbps/races/allies_commonwealth/vehicles/cw_6_pounder.rgd', 'sbps/races/allies_commonwealth/vehicles/cw_towed_at_squad.rgd',
  'sbps/races/allies_commonwealth/vehicles/bofors_aa_gun_squad.rgd', 'sbps/races/allies_commonwealth/vehicles/25_pounder_artillery_squad.rgd'])
  verify(has(infantryOnly.allies_commonwealth.squads, relative), `${relative}: not locked`);
for (const relative of ['sbps/races/axis/vehicles/50mm_pak38.rgd', 'sbps/races/axis/vehicles/88_flak_squad.rgd', 'sbps/races/axis/vehicles/howitzer_squad.rgd',
  'sbps/races/axis/vehicles/150mm_nebelwerfer.rgd']) verify(has(infantryOnly.axis.squads, relative), `${relative}: not locked`);
for (const relative of ['sbps/races/axis_panzer_elite/vehicles/50mm_pak38.rgd', 'sbps/races/axis_panzer_elite/vehicles/88_flak_squad.rgd'])
  verify(has(infantryOnly.axis_panzer_elite.squads, relative), `${relative}: not locked`);
// The shops' heavy weapons page (docs/blitzkrieg-weapons.md): its towed guns locked, its mortars and machine guns free.
for (const relative of ['sbps/races/axis_panzer_elite/vehicles/210mm_nebelwerfer.rgd', 'sbps/races/axis_panzer_elite/vehicles/75mm_pak40.rgd'])
  verify(has(infantryOnly.axis_panzer_elite.squads, relative), `${relative}: not locked`);
for (const relative of ['sbps/races/allies/vehicles/m5_76mm_at_squad.rgd', 'sbps/races/allies/vehicles/m1a1_75mm_howitzer_squad.rgd'])
  verify(has(infantryOnly.allies.squads, relative), `${relative}: not locked`);
for (const relative of ['sbps/races/allies/soldiers/heavy_machine_gun_section_m2hb.rgd', 'sbps/races/allies/soldiers/mortar_section_m1_81mm.rgd'])
  verify(!has(infantryOnly.allies.squads, relative), `${relative}: locked`);
for (const relative of ['sbps/races/allies_commonwealth/soldiers/heavy_machine_gun_section.rgd', 'sbps/races/allies_commonwealth/soldiers/mortar_section.rgd'])
  verify(!has(infantryOnly.allies_commonwealth.squads, relative), `${relative}: locked`);
for (const relative of ['sbps/races/allies_commonwealth/vehicles/armoured_hq_squad.rgd', 'sbps/races/allies_commonwealth/vehicles/soldiers_hq_squad.rgd',
  'sbps/races/allies_commonwealth/vehicles/hq_squad.rgd']) verify(!has(infantryOnly.allies_commonwealth.squads, relative), `${relative}: a base truck is locked`);
for (const relative of ['sbps/races/allies/soldiers/rifleman_squad.rgd', 'sbps/races/allies/soldiers/mortar_section.rgd',
  'sbps/races/allies/soldiers/heavy_machine_gun_section.rgd', 'sbps/races/allies/hedgefire_weapons/hedgefire_weapon_bazooka.rgd']) verify(!has(infantryOnly.allies.squads, relative), `${relative}: locked`);
for (const relative of ['ebps/races/allies_commonwealth/buildings/anti_tank_gun_nest.rgd', 'ebps/races/allies_commonwealth/buildings/mortar_gun_nest.rgd'])
  verify(has(infantryOnly.allies_commonwealth.entities, relative), `${relative}: not locked`);
verify(has(infantryOnly.axis.entities, 'ebps/races/axis/buildings/axis_bunker.rgd'), 'the Wehrmacht bunker is not locked');
verify(!has(infantryOnly.allies_commonwealth.entities, 'ebps/races/allies_commonwealth/buildings/slit_trench.rgd'), 'the slit trench is locked');
for (const gun of ['bofors_aa_gun_single', '25_pounder_artillery_single']) {
  const file = `ebps/races/allies_commonwealth/vehicles/${gun}.rgd`;
  verify(has(infantryOnly.allies_commonwealth.entities, file) && has(crewBuildings, file), file);
}
verify(has(crewBuildings, 'ebps/races/allies_commonwealth/buildings/machine_gun_nest.rgd'), 'MG nest crew missing');
verify(!has(crewBuildings, 'ebps/races/allies_commonwealth/buildings/slit_trench.rgd'), 'trench has no crew');
verify(has(soldierCalls, 'abilities/commonwealth_securement_team_ability.rgd'), 'British securement call missing');
verify(!has(soldierCalls, 'abilities/commonwealth_armour_hq_reinforcements_ability.rgd'), 'HQ truck is not infantry');
for (const relative of ['abilities/calliope_reinforce.rgd', 'abilities/panzer_elite_reinforcements_hetzer.rgd']) verify(has(callins, relative), `${relative}: not locked`);
for (const relative of ['abilities/commonwealth_reinforcements_commandos.rgd', 'abilities/commonwealth_armour_hq_reinforcements_ability.rgd']) verify(!has(callins, relative), `${relative}: locked`);
verify(has(infantry.allies, 'sbps/races/allies/soldiers/rifleman_squad.rgd') && has(infantry.allies, 'sbps/races/allies/soldiers/mortar_section.rgd'), 'Riflemen or mortars do not count');
verify(has(infantry.allies_commonwealth, 'sbps/races/allies_commonwealth/vehicles/cw_6_pounder.rgd'), "the 6-pounder's crew does not count");
verify(!has(infantry.allies, 'sbps/races/allies/hedgefire_weapons/hedgefire_weapon_bazooka.rgd'), 'a stand-in counts');
verify(has(noSoldiers, 'ebps/props/m2_60mm_mortar.rgd') && has(noSoldiers, 'ebps/races/allies/vehicles/m1_57mm_towed_at_gun.rgd'), 'a team weapon counts as a soldier');
verify(!has(noSoldiers, 'ebps/races/allies/soldiers/infantry_rifleman.rgd'), 'a rifleman is no soldier');
// Three trees per army, each a choice and its nodes, every one a blueprint of the game: six in a stock tree, sixteen
// in Blitzkrieg's, which an army has once its trees are built (scripts/lib/company-commanders.js).
for (const race of RACES) {
  const built = companyCommanders.seeds().find(seed => seed.army === race);
  verify(treesOf(race).length === 3 && commanderTree[race].length === 3 + (built ? built.nodes.length : 18), `${race}: ${treesOf(race).length} commander trees, ${commanderTree[race].length} upgrades`);
  for (const relative of commanderTree[race]) verify(fs.existsSync(path.join(lib.vanilla, relative)) || fs.existsSync(path.join(lib.source, relative)), `${relative}: no such upgrade`);
}
for (const relative of ['upgrade/allied_airborne.rgd', 'upgrade/hedgefire_bk_allied_infantry_02.rgd', 'upgrade/allied_armor_33.rgd']) verify(has(commanderTree.allies, relative), `${relative}: not locked`);
for (const relative of ['upgrade/pe_luftwaffe_support.rgd', 'upgrade/hedgefire_bk_pe_scorched_earth_12.rgd', 'upgrade/pe_tank_destroyer_33.rgd'])
  verify(has(commanderTree.axis_panzer_elite, relative), `${relative}: not locked`);

// --- SCAR -----------------------------------------------------------------------------------------
const luaList = (indent, list) => [`{`, ...list.map(relative => `${indent}\t"${luaPath(relative)}",`), `${indent}}`].join('\n');
const luaIndexed = pairs => `{${pairs.map(([index, value]) => `[${index}] = ${luaNumber(value)}`).join(', ')}}`;
const scarData = [
  `\tinterval = ${luaNumber(INTERVAL)},`,
  '\t-- The armies, in the order the per-army lists below are merged.',
  `\tarmies = {${RACES.map(race => `"${race}"`).join(', ')}},`,
  `\t-- Each value index's effect (config/game-options.json; a missing index is the stock game).`,
  `\tcaps = ${luaIndexed(caps)},`,
  `\tfactors = ${luaIndexed(factors)},`,
  `\tsoldiers = ${luaIndexed(soldiers)},`,
  `\tyes = {infantry = ${option('HFIO').effect.on_at}, no_commanders = ${option('HFCM').effect.off_at}},`,
  `\tcounter_title = ${stringId(settings.reserve_counter.title)},`,
  `\tcounter_description = ${stringId(settings.reserve_counter.description)},`,
  `\t-- Infantry only, by army: the squads (vehicles and towed guns) and the emplacements locked.`,
  '\tinfantry_only = {',
  ...RACES.map(race => [`\t\t${race} = {`, `\t\t\tsquads = ${luaList('\t\t\t', infantryOnly[race].squads)},`,
    `\t\t\tentities = ${luaList('\t\t\t', infantryOnly[race].entities)},`, '\t\t},'].join('\n')),
  '\t},',
  `\t-- The abilities that call in a locked squad (${callins.length}).`,
  `\tcallins = ${luaList('\t', callins)},`,
  '\t-- Construction and call-ins that bring soldiers without a squad production order.',
  `\tsoldier_calls = ${luaList('\t', soldierCalls)},`,
  `\tcrew_buildings = ${luaList('\t', crewBuildings)},`,
  '\t-- Reserves, by army: the squads whose men count, locked at zero.',
  '\tinfantry = {',
  ...RACES.map(race => `\t\t${race} = ${luaList('\t\t', infantry[race])},`),
  '\t},',
  `\t-- The entities in those squads that are no soldiers: team weapons (${noSoldiers.length}).`,
  `\tno_soldiers = ${luaList('\t', noSoldiers)},`,
  '\t-- Locked at zero with the infantry: the sniper\'s Spotter upgrade (docs/sniper-spotter.md).',
  `\tsoldier_upgrades = ${luaList('\t', [spotterUpgrade])},`,
  '\t-- Company Commanders Off, by army: every commander tree choice and upgrade locked.',
  '\tcommander_tree = {',
  ...RACES.map(race => `\t\t${race} = ${luaList('\t\t', commanderTree[race])},`),
  '\t},',
].join('\n') + '\n';
const DATA_MARK = '--@DATA@--\n';
const template = fs.readFileSync(path.join(lib.kit, TEMPLATE), 'latin1');
assert.equal(template.split(DATA_MARK).length, 2, `${TEMPLATE}: one ${DATA_MARK.trim()} line`);
assert(!template.includes('\r'), `${TEMPLATE}: LF line endings`);
const importLine = `import("${path.basename(MODULE)}")`;
assert(scarutil.imports(importLine), `config/scarutil.json lacks ${importLine}`);
const dataFiles = [{relative: MODULE, text: template.replace(DATA_MARK, scarData)}, {relative: scarutil.path, text: scarutil.build()}];

// --- Write or verify --------------------------------------------------------------------------
const previousReport = fs.existsSync(REPORT) ? JSON.parse(fs.readFileSync(REPORT, 'utf8')) : null;
// scarutil.scar is shared with the other SCAR modules' builds: their earlier texts may be replaced.
const otherReports = ['garrison-repair', 'base-reinforcement', 'squad-weapons', 'weapon-production', 'crew-flight', 'smart-retreat', 'sniper-spotter']
  .map(name => path.join(lib.kit, `reports/${name}-verification.json`)).filter(file => fs.existsSync(file))
  .map(file => JSON.parse(fs.readFileSync(file, 'utf8')));
const knownData = new Set([...otherReports.flatMap(r => r.data_files ?? []), ...(previousReport?.data_files ?? [])].map(item => `${item.file}|${item.sha256}`));
const designFailures = failures.length; // the lists must meet the design's cases before anything is written
if (write && !designFailures) {
  localization.writeFeatureStrings(FEATURE, settings.strings, previousReport?.strings ? [previousReport.strings] : []);
  for (const {relative, text} of dataFiles) {
    const filename = dataPath(relative);
    if (fs.existsSync(filename)) {
      const current = fs.readFileSync(filename);
      assert(current.toString('latin1') === text || knownData.has(`${relative}|${lib.sha(current)}`), `Review independently modified ${relative}`);
    }
    fs.mkdirSync(path.dirname(filename), {recursive: true});
    fs.writeFileSync(filename, text, 'latin1');
  }
}
try { localization.checkFeatureStrings(FEATURE, settings.strings); } catch (error) { failures.push(error.message); }
for (const {relative, text} of dataFiles) {
  verify(fs.existsSync(dataPath(relative)) && fs.readFileSync(dataPath(relative), 'latin1') === text, `${relative} differs from the plan`);
}
if (fs.existsSync(dataPath(scarutil.path))) {
  const lines = fs.readFileSync(dataPath(scarutil.path), 'latin1').split(/\r?\n/);
  verify(lines.filter(line => line === importLine).length === 1, `${scarutil.path}: imports ${importLine} once`);
}
const counts = {
  infantry_only: Object.fromEntries(RACES.map(race => [race, {squads: infantryOnly[race].squads.length, emplacements: infantryOnly[race].entities.length}])),
  callins: callins.length, reserve_squads: Object.fromEntries(RACES.map(race => [race, infantry[race].length])), not_soldiers: noSoldiers.length,
  commander_tree: Object.fromEntries(RACES.map(race => [race, commanderTree[race].length])),
};
if (write && !failures.length) {
  fs.writeFileSync(REPORT, JSON.stringify({
    ok: true, design: 'docs/game-options.md', settings: 'config/game-options.json',
    strings: localization.featureLines(FEATURE, settings.strings),
    counts, lists: {infantry_only: infantryOnly, callins, reserve_squads: infantry, crew_buildings: crewBuildings, soldier_calls: soldierCalls, not_soldiers: noSoldiers, commander_tree: commanderTree},
    scar: {module: MODULE, import: importLine, interval: INTERVAL},
    data_files: dataFiles.map(({relative, text}) => ({file: relative, sha256: lib.sha(Buffer.from(text, 'latin1'))})),
    runtime_test: 'python scripts/run-runtime-test.py game_options --race allies --enemy-race axis --win-condition zannihilate --game-option SLOC=1 --game-option <ID>=<value> (tests/runtime/cases/game_options.scar)',
  }, null, 2) + '\n');
}
if (failures.length) {
  console.error(failures.map(failure => `FAIL ${failure}`).join('\n'));
  process.exit(1);
}
console.log(JSON.stringify({ok: true, mode: write ? 'source written' : 'source verified', strings: localization.featureLines(FEATURE, settings.strings).length, counts}, null, 2));
