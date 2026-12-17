'use strict';
// Build a separate US elite mortar section from installed vanilla templates.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const {crc32} = require('node:zlib');
const kit = path.resolve(__dirname, '..');
const suite = path.join(kit, 'tools/rgd-suite');
const dist = path.join(suite, 'bundled/rgd-tools/dist');
const {createAndLoadDictionaries} = require(path.join(dist, 'dictionary'));
const {parseRgd} = require(path.join(dist, 'reader'));
const {buildRgd} = require(path.join(dist, 'writer'));
const localization = require('./lib/localization');
const lib = require('./lib/rgd-edit');
const veterancy = require('./lib/veterancy');
const squadWeapons = require('./lib/squad-weapons');
const weaponProduction = require('./lib/weapon-production');
const blitzkriegVehicles = require('./lib/blitzkrieg-vehicles');
const infantryBehaviour = require('./lib/infantry-behaviour');
const sniperSpotter = require('./lib/sniper-spotter');
const smartRetreat = require('./lib/smart-retreat');
const garrisonOccupants = require('./lib/garrison-occupants');
const crewFlight = require('./lib/crew-flight');
const aiTactics = require('./lib/ai-tactics');
const dict = createAndLoadDictionaries([path.join(suite, 'dictionaries/RGD_DIC.TXT')]);
const vanilla = path.join(kit, 'reference/vanilla/Data/attrib');
const destination = path.join(kit, 'workspace/Hedgefire/DataAttrib/attrib');
const config = JSON.parse(fs.readFileSync(path.join(kit, 'config/elite-mortar.json'), 'utf8'));
const manifestPath = path.join(kit, 'reports/elite-mortar-build.json');
const previous = fs.existsSync(manifestPath) ? JSON.parse(fs.readFileSync(manifestPath, 'utf8')) : null;
const ref = relative => relative.replace(/\.rgd$/, '.lua').replaceAll('/', '\\');
const sha = buffer => crypto.createHash('sha256').update(buffer).digest('hex');
function entry(table, name) {
  const result = table.entries.find(item => item.name === name);
  assert(result, `Missing RGD field: ${name}`);
  return result;
}
class Asset {
  constructor(base, file = base) {
    this.base = base;
    this.file = file;
    this.original = fs.readFileSync(path.join(vanilla, base));
    this.parsed = parseRgd(this.original, dict);
    assert.equal(this.parsed.chunks.filter(chunk => chunk.type === 'DATAAEGD').length, 1);
    this.data = structuredClone(this.parsed.gameData);
  }
  field(route) {
    const keys = route.split('.');
    let table = this.data;
    for (const name of keys.slice(0, -1)) table = entry(table, name).value;
    return {table, entry: entry(table, keys.at(-1))};
  }
  get(route) { return this.field(route).entry.value; }
  set(route, value) {
    const target = this.field(route);
    assert.equal(typeof value, typeof target.entry.value, `Field type mismatch: ${route}`);
    target.entry.value = structuredClone(value);
    if (target.entry.name === '$REF') target.table.reference = value;
    return this;
  }
  copy(route, donor, donorRoute = route) { return this.set(route, donor.get(donorRoute)); }
  encode() {
    // TODO(quality): duplicates lib/rgd-edit.js rebuild() — switch to the shared helper after a rebuild regression run.
    // Rebuild only the attribute payload; retain the native chunk/header metadata.
    const generated = parseRgd(buildRgd(this.data, dict, this.parsed.header.version), dict);
    const payload = generated.chunks.find(chunk => chunk.type === 'DATAAEGD').data;
    const originalChunk = this.parsed.chunks.find(chunk => chunk.type === 'DATAAEGD');
    assert.equal(crc32(originalChunk.data), originalChunk.crc);
    const offset = originalChunk.data.byteOffset - this.original.byteOffset;
    const chunkStart = this.parsed.header.version === 3 ? 36 : 24;
    // These vanilla templates have exactly one DATAAEGD chunk.
    assert.equal(this.parsed.chunks.length, 1);
    const prefix = Buffer.from(this.original.subarray(0, offset));
    prefix.writeUInt32LE(prefix.readUInt32LE(chunkStart + 12) + payload.length - originalChunk.data.length, chunkStart + 12);
    prefix.writeUInt32LE(crc32(payload), offset - 8);
    prefix.writeUInt32LE(payload.length, offset - 4);
    const encoded = Buffer.concat([prefix, payload, this.original.subarray(offset + originalChunk.data.length)]);
    const decoded = parseRgd(encoded, dict);
    assert.deepEqual(decoded.header, this.parsed.header);
    assert.deepEqual(canonical(decoded.gameData), canonical(this.data), `Semantic roundtrip failed: ${this.file}`);
    assert.equal(crc32(decoded.chunks[0].data), decoded.chunks[0].crc);
    return encoded;
  }
}
function canonical(table) {
  return table.entries.map(item => [item.hash, item.type,
    [100, 101].includes(item.type) ? canonical(item.value) : item.value]).sort((a, b) => a[0] - b[0]);
}
const files = {
  squad: 'sbps/races/allies/soldiers/hedgefire_elite_mortar_section.rgd',
  crew: 'ebps/races/allies/soldiers/hedgefire_mortar_ranger.rgd',
  bar: 'ebps/races/allies/soldiers/hedgefire_mortar_bar_ranger.rgd',
  thompson: 'ebps/races/allies/soldiers/hedgefire_mortar_assault_ranger.rgd',
  officer: 'ebps/races/allies/soldiers/hedgefire_mortar_officer.rgd',
  gun: 'ebps/props/hedgefire_heavy_mortar.rgd',
  automatic: 'weapon/allies/ballistic_weapon/mortar/hedgefire_heavy_mortar.rgd',
  barrageWeapon: 'weapon/allies/ballistic_weapon/mortar/hedgefire_heavy_mortar_barrage.rgd',
  smokeWeapon: 'weapon/allies/ballistic_weapon/mortar/hedgefire_heavy_mortar_smoke.rgd',
  barrage: 'abilities/hedgefire_heavy_mortar_barrage.rgd',
  smoke: 'abilities/hedgefire_heavy_mortar_smoke.rgd',
  leadership: 'abilities/hedgefire_mortar_officer_leadership.rgd',
};
const strings = [
  config.name,
  'Six elite US soldiers with an officer, powerful small arms, 25-pounder shell damage and triple standard mortar range.',
  '3 Ranger crew, 1 BAR Ranger, 1 Thompson Ranger and 1 officer.',
  'Heavy Mortar',
  'Mobile heavy mortar with 25-pounder shell damage and matching artillery impacts. Explosions can harm friendly units.',
  'Heavy Mortar Barrage',
  'Fire four high-explosive rounds with 25-pounder damage and matching artillery impacts. Keep friendly troops clear.',
  '225 range. 35 munitions. 45-second recharge.',
  'Mortar Section Officer',
  'Ranger Mortar Crew',
  'Ranger BAR Escort',
  'Ranger Assault Escort',
  'Long-Range Smoke Barrage',
  'Lay a smoke screen at triple standard mortar range.',
  'Section Leadership',
  'Officer leadership reduces suppression and improves sight for nearby allied infantry.',
  'Only one Elite Mortar Section at a time.',
];
const ONE_AT_A_TIME = 16;
const id = offset => config.localization_first_id + offset;
const squad = new Asset('sbps/races/allies/soldiers/mortar_section.rgd', files.squad);
const officerTemplate = new Asset('ebps/races/allies/soldiers/officer_lieutenant.rgd');
const howitzer = new Asset(config.damage_source);
const impact = new Asset(config.impact_fx_source);
const actors = [
  ['crew', 9, 'weapon/allies/small_arms/single_fire/rifle/ranger_m1_garand_rifle.rgd'],
  ['bar', 10, 'weapon/allies/small_arms/machine_gun/light_machine_gun/m1918_browning_automatic_rifle.rgd'],
  ['thompson', 11, 'weapon/allies/small_arms/machine_gun/sub_machine_gun/m1_thompson_smg.rgd'],
  ['officer', 8, 'weapon/allies/small_arms/machine_gun/sub_machine_gun/m1_thompson_smg.rgd'],
].map(([key, nameId, weapon]) => {
  const asset = new Asset('ebps/races/allies/soldiers/ranger.rgd', files[key]);
  asset.set('combat_ext.hardpoints.hardpoint_01.weapon_table.weapon_01.weapon', ref(weapon));
  asset.set('cost_ext.time_cost.cost.manpower', config.manpower / config.human_count);
  asset.set('cost_ext.time_cost.cost.munition', config.munition / config.human_count);
  asset.set('cost_ext.time_cost.cost.fuel', config.fuel / config.human_count);
  asset.set('cost_ext.time_cost.time_seconds', config.production_seconds / config.human_count);
  asset.set('population_ext.personnel_pop', config.population / config.human_count);
  asset.set('ui_ext.screen_name', id(nameId));
  // Avoid inheriting a grenade action requiring the Riflemen grenade upgrade.
  for (const item of asset.get('ability_ext.abilities').entries) if (item.name !== '$REF') item.value = '';
  if (key === 'officer') {
    // Animator names resolve through ABP files, not through mesh-folder presence.
    // The native Officer_Lieutenant ABP bundles motion trees, weapons and mesh.
    asset.copy('entity_blueprint_ext.animator', officerTemplate);
    asset.copy('ui_ext.icon_name', officerTemplate);
    asset.set('ability_ext.abilities.ability_01', ref(files.leadership));
  }
  return asset;
});
const loadout = squad.get('squad_loadout_ext.unit_list');
for (const item of loadout.entries) if (item.name !== '$REF') {
  const unit = item.value;
  entry(entry(unit, 'type').value, 'type').value = '';
  entry(unit, 'num').value = 0;
  entry(unit, 'max').value = 0;
}
function unit(slot, entity, count, type) {
  const prefix = 'squad_loadout_ext.unit_list.' + slot;
  squad.set(prefix + '.type.type', ref(entity));
  squad.set(prefix + '.type.$REF', 'type_loadout\\' + type + '.lua');
  squad.set(prefix + '.num', count).set(prefix + '.max', count);
}
unit('unit_01', files.crew, config.crew_count, 'unit');
unit('unit_02', files.gun, 1, 'sync_weapon');
unit('unit_03', files.bar, config.bar_escorts, 'unit');
unit('unit_04', files.thompson, config.thompson_escorts, 'unit');
unit('unit_05', files.officer, config.officers, 'unit');
assert.equal(config.crew_count + config.bar_escorts + config.thompson_escorts + config.officers, config.human_count);
squad.set('squad_ui_ext.screen_name', id(0)).set('squad_ui_ext.help_text', id(1)).set('squad_ui_ext.extra_text', id(2));
squad.set('squad_ui_ext.ui_group_position', config.production_ui_position);
squad.set('squad_ui_ext.icon_name', config.unit_icon);
squad.set('squad_ui_ext.hotkey_name', '').set('squad_ui_ext.selection_group', config.unit_selection_group);
squad.set('squad_ui_ext.ui_unit_ratings.vs_structures', 8).set('squad_ui_ext.ui_unit_ratings.vs_infantry', 9);
squad.set('squad_reinforce_ext.time_cost_percentage.cost_percentage', config.reinforcement_cost_fraction);
// Use the native six-man formation rather than the original three-man wedge.
const rangerSquad = new Asset('sbps/races/allies/soldiers/ranger_team.rgd');
squad.copy('squad_formation_ext', rangerSquad);
// Recruitment rules (user decisions, 2026-11-26). Offered only with the Infantry Company
// doctrine: its commander tree's lock upgrade gates the button with usage_and_display, as the
// stock M18 Hellcat is gated by its upgrade. One section at a time: required_squad with
// max_squad_cap, as the stock Wehrmacht officer limits itself.
const requirements = lib.fieldAt(squad.data, ['squad_requirement_ext', 'requirement_table']).value;
for (const slot of ['required_2', 'required_3']) {
  assert.equal(lib.field(lib.field(requirements, slot).value, '$REF').value, 'requirements\\required_none.lua', `${slot} must be free in the template`);
}
const doctrine = lib.replaceNode(requirements, 'required_2', lib.instance('requirements\\required_player_upgrade.lua'));
lib.setField(doctrine, 'upgrade_name', config.doctrine_upgrade);
lib.setField(doctrine, 'is_present', true);
lib.setField(doctrine, 'reason', 'usage_and_display');
const cap = lib.replaceNode(requirements, 'required_3', lib.instance('requirements\\required_squad.lua'));
lib.setField(cap, 'squad_name', ref(files.squad));
lib.setField(cap, 'max_squad_cap', config.max_at_once);
lib.setField(cap, 'reason', 'usage');
lib.setField(cap, 'ui_name', id(ONE_AT_A_TIME));
const gun = new Asset('ebps/props/m2_60mm_mortar.rgd', files.gun);
// The team-weapon crew ceiling also limits reinforcement, independently of SBPS.
gun.set('team_weapon_ext.max_capture_crew_size', config.human_count);
for (const [hardpoint, weapon] of [[1, files.automatic], [2, files.barrageWeapon], [3, files.smokeWeapon]]) {
  gun.set(`combat_ext.hardpoints.hardpoint_0${hardpoint}.weapon_table.weapon_01.weapon`, ref(weapon));
}
gun.set('ability_ext.abilities.ability_01', ref(files.barrage));
gun.set('ability_ext.abilities.ability_02', ref(files.smoke));
// The stock prop also exposes the Axis smoke action for captured use. Point it
// to this same custom smoke action so every firing path has matching range.
gun.set('ability_ext.abilities.ability_03', ref(files.smoke));
gun.set('ui_ext.screen_name', id(3)).set('ui_ext.help_text', id(4));
// Crew flight (scripts/lib/crew-flight.js; build-crew-flight.js --check verifies it): the stock prop
// kills its last man when it is abandoned; the heavy mortar keeps him, and the rule sends him away.
assert(crewFlight.apply(files.gun, gun.data), `${files.gun}: the crew flight layer must apply to the heavy mortar`);
const weapons = [
  ['automatic', 'weapon/allies/ballistic_weapon/mortar/m2_60mm_mortar.rgd'],
  ['barrageWeapon', 'weapon/allies/ballistic_weapon/mortar/m2_60mm_mortar_barrage.rgd'],
  ['smokeWeapon', 'weapon/allies/ballistic_weapon/mortar/smoke_m2_60mm_mortar.rgd'],
].map(([key, base]) => {
  const weapon = new Asset(base, files[key]);
  weapon.set('weapon_bag.range.max', weapon.get('weapon_bag.range.max') * config.range_multiplier);
  for (const range of ['short', 'medium', 'long', 'distant']) {
    const route = 'weapon_bag.range.mid.' + range;
    weapon.set(route, weapon.get(route) * config.range_multiplier);
  }
  weapon.set('weapon_bag.name', key === 'smokeWeapon' ? 'Heavy Mortar Smoke' : 'Heavy Mortar HE');
  if (key !== 'smokeWeapon') {
    for (const field of ['damage', 'area_effect', 'penetration', 'target_table', 'critical_table', 'deflection']) {
      weapon.copy('weapon_bag.' + field, howitzer);
    }
    weapon.copy('weapon_bag.fx_munition_name', impact);
    weapon.set('weapon_bag.ui_name', id(3)).set('weapon_bag.help_text', id(4));
    const [minimum, maximum] = key === 'automatic' ? config.automatic_cooldown_seconds : config.barrage_cooldown_seconds;
    weapon.set('weapon_bag.cooldown.duration.min', minimum).set('weapon_bag.cooldown.duration.max', maximum);
  }
  return weapon;
});
const barrage = new Asset('abilities/ally_sync_mortar_barrage.rgd', files.barrage);
barrage.set('ability_bag.range', barrage.get('ability_bag.range') * config.range_multiplier);
barrage.set('ability_bag.action_list.start_target_actions.action_01.num_salvo', config.barrage_shells);
barrage.set('ability_bag.cost.munition', config.barrage_munition);
barrage.set('ability_bag.recharge_time', config.barrage_recharge_seconds);
// The AI fires it as the other mortars' (docs/ai-usage.md).
assert(aiTactics.apply(files.barrage, barrage.data), `${files.barrage}: the AI tactics layer must apply to the heavy mortar's barrage`);
barrage.set('ability_bag.ui_info.screen_name', id(5)).set('ability_bag.ui_info.help_text', id(6)).set('ability_bag.ui_info.extra_text', id(7));
const smoke = new Asset('abilities/ally_mortar_smoke_barrage.rgd', files.smoke);
smoke.set('ability_bag.range', smoke.get('ability_bag.range') * config.range_multiplier);
smoke.set('ability_bag.ui_info.screen_name', id(12)).set('ability_bag.ui_info.help_text', id(13));
const leadership = new Asset('abilities/ally_leadership_officer.rgd', files.leadership);
leadership.set('ability_bag.action_list.start_target_actions.action_01.area_info.radius', config.leadership_radius);
leadership.set('ability_bag.ui_info.screen_name', id(14)).set('ability_bag.ui_info.help_text', id(15));
const building = new Asset(config.production_building);
const slot = 'spawner_ext.squad_table.' + config.production_table_slot;
assert.equal(building.get(slot), '', 'The selected production table slot must be free in vanilla');
building.set(slot, ref(files.squad));
const assets = [squad, ...actors, gun, ...weapons, barrage, smoke, leadership, building];
// Five-star veterancy (docs/veterancy.md): the section is a US mortar squad, so it carries the
// squad layer too, read against this build's own gun and abilities (build-veterancy.js --check
// verifies it).
const ownData = new Map(assets.map(asset => [asset.file, asset.data]));
veterancy.apply(files.squad, squad.data, relative => ownData.get(relative) ?? veterancy.defaultResolve(relative));
// The squad weapons layer (scripts/lib/squad-weapons.js): a mortar team holds no items, so it
// returns null and changes nothing.
squadWeapons.apply(files.squad, squad.data);
// The weapon production layer (scripts/lib/weapon-production.js): the section is no shop's own
// button, so it returns null and changes nothing; the Weapon Support Center makes Blitzkrieg's US
// machine gun and mortar teams after its own squads, this section among them (owner, 2026-12-07).
weaponProduction.apply(files.squad, squad.data);
blitzkriegVehicles.apply(files.squad, squad.data);
assert(weaponProduction.apply(config.production_building, building.data)?.kind === 'team building',
  `${config.production_building}: the weapon production layer no longer lists teams here; check this build's slot`);
// The Blitzkrieg vehicles layer (scripts/lib/blitzkrieg-vehicles.js): the Weapon Support Center sells
// the US tanks' research Blitzkrieg sells there (HVSS, advanced self repair).
blitzkriegVehicles.apply(config.production_building, building.data);
// The infantry behaviour layer (scripts/lib/infantry-behaviour.js): a mortar team names the weapon
// team plan, so it returns null and changes nothing.
infantryBehaviour.apply(files.squad, squad.data);
sniperSpotter.apply(files.squad, squad.data);
smartRetreat.apply(files.squad, squad.data);
// The garrison height (scripts/lib/garrison-occupants.js; build-garrison-occupants.js --check verifies it).
garrisonOccupants.applySquad(files.squad, squad.data);
const plan = assets.map(asset => ({asset, bytes: asset.encode()}));
// The UCS file is shared with other features; this build owns only its ID range.
assert.equal(config.localization_first_id, localization.firstId('elite-mortar'), 'Elite mortar strings must start at its reserved range');
const fragment = JSON.stringify(strings.map((text, i) => [id(i), text]));
for (const {asset, bytes} of plan) {
  const filename = path.join(destination, asset.file);
  if (fs.existsSync(filename)) {
    const current = fs.readFileSync(filename);
    const known = previous?.assets.find(item => item.file === asset.file)?.sha256;
    assert(current.equals(bytes) || current.equals(asset.original) || sha(current) === known,
      `Review independently modified source before rebuilding: ${asset.file}`);
  }
}
for (const {asset, bytes} of plan) {
  const filename = path.join(destination, asset.file);
  fs.mkdirSync(path.dirname(filename), {recursive: true});
  fs.writeFileSync(filename, bytes);
}
// Revision 3 appended the one-at-a-time message to the 16 strings of revision 2, which it replaces.
localization.writeFeatureStrings('elite-mortar', strings, [strings.slice(0, ONE_AT_A_TIME).map((text, i) => [id(i), text])]);
const manifest = {config, files, localization: {file: 'Locale/English/Hedgefire.ucs', first_id: id(0), count: strings.length, fragment_sha256: sha(Buffer.from(fragment))},
  assets: plan.map(({asset, bytes}) => ({file: asset.file, template: asset.base, template_sha256: sha(asset.original), sha256: sha(bytes), bytes: bytes.length})),
  game_started: false, runtime_validation: {Skirmish: 'Pending', Campaign: 'Pending; mission availability varies', LAN: 'Pending identical-mod match'}};
fs.writeFileSync(manifestPath, JSON.stringify(manifest, null, 2) + '\n');
console.log(JSON.stringify({ok: true, name: config.name, rgd_files: assets.length, human_members: config.human_count,
  max_range: weapons[0].get('weapon_bag.range.max'), damage: weapons[0].get('weapon_bag.damage.min'),
  blast_radius: weapons[0].get('weapon_bag.area_effect.area_info.radius'), impact_fx: weapons[0].get('weapon_bag.fx_munition_name'),
  production_building: config.production_building, game_started: false}, null, 2));
