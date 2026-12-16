'use strict';
// Validate the built unit and its recruitment/firing graph without starting CoH.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const {crc32} = require('node:zlib');
const localization = require('./lib/localization');
const weaponProduction = require('./lib/weapon-production');
const blitzkriegVehicles = require('./lib/blitzkrieg-vehicles');
const kit = path.resolve(__dirname, '..');
const game = path.dirname(kit);
const suite = path.join(kit, 'tools/rgd-suite');
const dist = path.join(suite, 'bundled/rgd-tools/dist');
const {createAndLoadDictionaries} = require(path.join(dist, 'dictionary'));
const {parseRgd} = require(path.join(dist, 'reader'));
const dict = createAndLoadDictionaries([path.join(suite, 'dictionaries/RGD_DIC.TXT')]);
const source = path.join(kit, 'workspace/Hedgefire/DataAttrib/attrib');
const vanilla = path.join(kit, 'reference/vanilla/Data/attrib');
const manifest = JSON.parse(fs.readFileSync(path.join(kit, 'reports/elite-mortar-build.json'), 'utf8'));
const config = manifest.config;
const files = manifest.files;
assert.deepEqual(config, JSON.parse(fs.readFileSync(path.join(kit, 'config/elite-mortar.json'), 'utf8')));
const sha = bytes => crypto.createHash('sha256').update(bytes).digest('hex');
const ref = file => file.replace(/\.rgd$/, '.lua').replaceAll('/', '\\');
const unpack = table => Object.fromEntries(table.entries.map(item => [item.name,
  [100, 101].includes(item.type) ? unpack(item.value) : item.value]));
const read = (file, root = source) => unpack(parseRgd(fs.readFileSync(path.join(root, file)), dict).gameData);
const checks = [];
function check(label, fn) { fn(); checks.push(label); }
check('All generated files match the build manifest, preserve native headers and have valid CRCs', () => {
  for (const item of manifest.assets) {
    const bytes = fs.readFileSync(path.join(source, item.file));
    const native = fs.readFileSync(path.join(vanilla, item.template));
    assert.equal(sha(bytes), item.sha256);
    assert.equal(sha(native), item.template_sha256);
    const current = parseRgd(bytes, dict), original = parseRgd(native, dict);
    assert.deepEqual(current.header, original.header);
    assert.equal(current.chunks.length, original.chunks.length);
    assert.equal(current.chunks[0].descriptorString, original.chunks[0].descriptorString);
    assert.equal(crc32(current.chunks[0].data), current.chunks[0].crc);
    assert(bytes.subarray(0, 48).equals(native.subarray(0, 48)));
    assert(bytes.subarray(52, 64).equals(native.subarray(52, 64)));
  }
});
const squad = read(files.squad), gun = read(files.gun);
const loadouts = Object.entries(squad.squad_loadout_ext.unit_list).filter(([key, value]) => key !== '$REF' && value.type.type);
const humanUnits = loadouts.filter(([, unit]) => unit.type.$REF === 'type_loadout\\unit.lua');
const weaponUnits = loadouts.filter(([, unit]) => unit.type.$REF === 'type_loadout\\sync_weapon.lua');
const totals = {members: 0, manpower: 0, munition: 0, fuel: 0, population: 0, production_seconds: 0};
check('Six human loadout slots and a matching six-person team-weapon reinforcement ceiling', () => {
  assert.equal(weaponUnits.length, 1);
  assert.equal(weaponUnits[0][1].num, 1);
  assert.equal(weaponUnits[0][1].type.type, ref(files.gun));
  for (const [, unit] of humanUnits) {
    assert.equal(unit.num, unit.max);
    const actor = read(unit.type.type.replaceAll('\\', '/').replace(/\.lua$/, '.rgd'));
    totals.members += unit.num;
    for (const resource of ['manpower', 'munition', 'fuel']) totals[resource] += unit.num * actor.cost_ext.time_cost.cost[resource];
    totals.population += unit.num * actor.population_ext.personnel_pop;
    totals.production_seconds += unit.num * actor.cost_ext.time_cost.time_seconds;
    assert.equal(actor.health_ext.hitpoints, 65);
    assert.equal(actor.type_ext.type_target_weapon.$REF, 'type_target_weapon\\tp_infantry_riflemen_elite.lua');
  }
  assert.equal(totals.members, config.human_count);
  assert.equal(gun.team_weapon_ext.max_capture_crew_size, totals.members);
  assert.equal(gun.team_weapon_ext.min_capture_crew_size, 2);
  // A one-member loss must leave room under both the role maximum and gun cap.
  for (const [, lostRole] of humanUnits) {
    assert(totals.members - 1 < gun.team_weapon_ext.max_capture_crew_size);
    assert(lostRole.num - 1 < lostRole.max);
  }
  for (const name of ['manpower', 'munition', 'fuel', 'population', 'production_seconds']) assert.equal(totals[name], config[name]);
  assert.equal(squad.squad_reinforce_ext.time_cost_percentage.cost_percentage, config.reinforcement_cost_fraction);
});
check('Composition is three Ranger crew, two distinct armed escorts, and exactly one US officer', () => {
  const count = file => humanUnits.find(([, unit]) => unit.type.type === ref(file))?.[1].num;
  assert.equal(count(files.crew), 3);
  assert.equal(count(files.bar), 1);
  assert.equal(count(files.thompson), 1);
  assert.equal(count(files.officer), 1);
  for (const key of ['crew', 'bar', 'thompson']) assert.equal(read(files[key]).entity_blueprint_ext.animator, 'Races\\Allies\\Soldiers\\Ranger');
  assert.equal(read(files.officer).entity_blueprint_ext.animator, read('ebps/races/allies/soldiers/officer_lieutenant.rgd', vanilla).entity_blueprint_ext.animator);
  assert.match(read(files.bar).combat_ext.hardpoints.hardpoint_01.weapon_table.weapon_01.weapon, /m1918_browning_automatic_rifle/);
  assert.match(read(files.thompson).combat_ext.hardpoints.hardpoint_01.weapon_table.weapon_01.weapon, /m1_thompson_smg/);
  assert.match(read(files.officer).combat_ext.hardpoints.hardpoint_01.weapon_table.weapon_01.weapon, /m1_thompson_smg/);
  assert.equal(read(files.officer).ability_ext.abilities.ability_01, ref(files.leadership));
  const leadership = read(files.leadership).ability_bag;
  assert.equal(leadership.activation, 'always_on');
  assert.equal(leadership.action_list.start_target_actions.action_01.area_info.radius, 12);
  assert.equal(leadership.action_list.start_target_actions.action_01.die_with_creator, true);
});
check('The new production option uses a free slot, leaves all existing building data intact, and is offered only with the Infantry Company doctrine and one at a time', () => {
  // Without Blitzkrieg's vehicles' research in it (scripts/lib/blitzkrieg-vehicles.js; build-blitzkrieg-vehicles.js
  // --check verifies that).
  const building = unpack(blitzkriegVehicles.strip(parseRgd(fs.readFileSync(path.join(source, config.production_building)), dict).gameData));
  const original = read(config.production_building, vanilla);
  assert.equal(original.spawner_ext.squad_table[config.production_table_slot], '');
  assert.equal(building.spawner_ext.squad_table[config.production_table_slot], ref(files.squad));
  const position = squad.squad_ui_ext.ui_group_position;
  for (const squadRef of Object.values(original.spawner_ext.squad_table)) {
    if (typeof squadRef === 'string' && squadRef.startsWith('sbps\\')) {
      const existing = read(squadRef.replaceAll('\\', '/').replace(/\.lua$/, '.rgd'), vanilla);
      assert.notEqual(existing.squad_ui_ext.ui_group_position, position);
    }
  }
  building.spawner_ext.squad_table[config.production_table_slot] = '';
  // The weapon production layer's teams after it (Blitzkrieg's US machine gun and mortar teams, owner,
  // 2026-12-07; scripts/lib/weapon-production.js), each once, in slots the stock building leaves empty.
  for (const team of weaponProduction.teamsIn(config.production_building)) {
    const slots = Object.keys(building.spawner_ext.squad_table).filter(slot => building.spawner_ext.squad_table[slot] === ref(team.squad));
    assert.equal(slots.length, 1, `${team.squad}: listed ${slots.length} times`);
    if (slots[0] in original.spawner_ext.squad_table) building.spawner_ext.squad_table[slots[0]] = '';
    else delete building.spawner_ext.squad_table[slots[0]];
  }
  assert.deepEqual(building, original);
  // Revision 3 (user decisions, 2026-11-26): the template's requirements plus two in free slots.
  const requirements = structuredClone(squad.squad_requirement_ext);
  const template = read('sbps/races/allies/soldiers/mortar_section.rgd', vanilla).squad_requirement_ext;
  const doctrine = requirements.requirement_table.required_2, cap = requirements.requirement_table.required_3;
  assert.equal(doctrine.$REF, 'requirements\\required_player_upgrade.lua');
  assert.equal(doctrine.upgrade_name, config.doctrine_upgrade);
  assert.equal(doctrine.is_present, true);
  assert.equal(doctrine.reason, 'usage_and_display');
  assert(fs.existsSync(path.join(vanilla, config.doctrine_upgrade.replaceAll('\\', '/').replace(/\.lua$/, '.rgd'))), 'The doctrine lock upgrade must exist');
  assert.equal(cap.$REF, 'requirements\\required_squad.lua');
  assert.equal(cap.squad_name, ref(files.squad));
  assert.equal(cap.max_squad_cap, config.max_at_once);
  assert.equal(cap.reason, 'usage');
  requirements.requirement_table.required_2 = template.requirement_table.required_2;
  requirements.requirement_table.required_3 = template.requirement_table.required_3;
  assert.deepEqual(requirements, template);
  assert.equal(squad.squad_ui_ext.icon_name, config.unit_icon);
  const texture = path.join(kit, 'workspace/Hedgefire/Data/art/ui/ingame', config.unit_icon.replaceAll('\\', '/') + '.rgt');
  assert(fs.existsSync(texture), 'The custom production icon must be exported');
  const iconReport = JSON.parse(fs.readFileSync(path.join(kit, 'reports/elite-mortar-icon-verification.json'), 'utf8'));
  assert.equal(sha(fs.readFileSync(texture)), iconReport.texture_sha256);
  assert.deepEqual(iconReport.dimensions, [64, 64]);
  assert.deepEqual(iconReport.alpha_extrema, [0, 255]);
  assert.equal(iconReport.dds_rgt_decoded_pixels_identical, true);
  assert.equal(iconReport.storage_vertical_flip_applied, true);
  assert.equal(iconReport.native_orientation_verified, true);
});
check('The icon basename resolves its build, portrait and symbol resources and uses native mortar UI grouping', () => {
  const icon = squad.squad_ui_ext.icon_name;
  assert.equal(squad.squad_ui_ext.selection_group, 'mortar');
  assert.equal(squad.squad_ui_ext.selection_group, config.unit_selection_group);
  assert.equal(squad.squad_ui_ext.badge_texture_name, 'allied');
  const basename = icon.split('\\').at(-1);
  const root = path.join(kit, 'workspace/Hedgefire');
  const report = JSON.parse(fs.readFileSync(path.join(kit, 'reports/elite-mortar-icon-verification.json'), 'utf8'));
  assert.equal(report.ui_family_complete, true);
  assert.equal(report.ui_resource_revision, config.ui_resource_revision);
  for (const [role, folder, suffix, dimensions] of [
    ['production', 'units', '', [64, 64]],
    ['portrait', 'portraits', '_portrait', [104, 72]],
    ['symbol', 'symbols', '_symbol', [36, 36]],
  ]) {
    const relative = `Data/art/ui/ingame/${folder}/${basename}${suffix}.rgt`;
    const asset = report.ui_family[role];
    assert.equal(asset.target, 'workspace/Hedgefire/' + relative);
    assert.deepEqual(asset.dimensions, dimensions);
    const bytes = fs.readFileSync(path.join(root, relative));
    assert.equal(sha(bytes), asset.sha256);
    if (role !== 'production') assert.deepEqual(bytes, fs.readFileSync(path.join(kit, asset.source)));
  }
});
check('Automatic fire, HE barrage and smoke resolve to custom weapons with matching triple range', () => {
  for (const [hardpoint, key] of [[1, 'automatic'], [2, 'barrageWeapon'], [3, 'smokeWeapon']]) {
    assert.equal(gun.combat_ext.hardpoints['hardpoint_0' + hardpoint].weapon_table.weapon_01.weapon, ref(files[key]));
    const weapon = read(files[key]).weapon_bag;
    assert.equal(weapon.range.max, 225);
    assert.equal(weapon.range.min, 15);
    assert.deepEqual([weapon.range.mid.short, weapon.range.mid.medium, weapon.range.mid.long, weapon.range.mid.distant], [60, 120, 225, 225]);
  }
  for (const [key, hardpoint] of [['barrage', 2], ['smoke', 3]]) {
    const ability = read(files[key]).ability_bag;
    assert.equal(ability.range, 225);
    assert.equal(ability.action_list.start_target_actions.action_01.use_hardpoint, hardpoint);
  }
  assert.equal(gun.ability_ext.abilities.ability_01, ref(files.barrage));
  assert.equal(gun.ability_ext.abilities.ability_02, ref(files.smoke));
  const barrage = read(files.barrage).ability_bag;
  assert.equal(barrage.cost.munition, 35);
  assert.equal(barrage.recharge_time, 45);
  assert.equal(barrage.action_list.start_target_actions.action_01.num_salvo, 4);
  assert.equal(read(files.smokeWeapon).weapon_bag.damage.max, read('weapon/allies/ballistic_weapon/mortar/smoke_m2_60mm_mortar.rgd', vanilla).weapon_bag.damage.max);
});
check('Both HE paths use the same native 25-pounder donor for damage and impact effects', () => {
  const howitzer = read(config.damage_source, vanilla).weapon_bag;
  assert.equal(config.damage_source, config.impact_fx_source);
  for (const key of ['automatic', 'barrageWeapon']) {
    const weapon = read(files[key]).weapon_bag;
    for (const name of ['damage', 'area_effect', 'penetration', 'target_table', 'critical_table', 'deflection']) assert.deepEqual(weapon[name], howitzer[name]);
    assert.equal(weapon.damage.min, 125);
    assert.equal(weapon.area_effect.area_info.radius, 7);
    assert.equal(weapon.fx_munition_name, read(config.impact_fx_source, vanilla).weapon_bag.fx_munition_name);
    assert.equal(weapon.fx_munition_name, 'shell_artillery');
    assert.equal(weapon.projectile.projectile, 'ebps\\projectile\\m2_60mm_mortar_round.lua');
  }
  const nativeTeamWeapon = read('ebps/props/m2_60mm_mortar.rgd', vanilla).team_weapon_ext;
  const customTeamWeapon = structuredClone(gun.team_weapon_ext);
  customTeamWeapon.max_capture_crew_size = nativeTeamWeapon.max_capture_crew_size;
  // Crew flight (scripts/lib/crew-flight.js): the heavy mortar keeps its last man where the stock
  // prop kills him; the rest of its team weapon is the native prop's.
  const kills = actions => Object.values(actions).filter(action => action?.$REF === 'action\\critical_action\\make_dead.lua').length;
  assert(kills(nativeTeamWeapon.on_abandon_action.critical_actions) > 0);
  assert.equal(kills(customTeamWeapon.on_abandon_action.critical_actions), 0);
  customTeamWeapon.on_abandon_action = nativeTeamWeapon.on_abandon_action;
  assert.deepEqual(customTeamWeapon, nativeTeamWeapon);
});
const references = {checked: 0, inherited_missing: [], new_missing: []};
check('All new blueprint references resolve; inherited reference warnings remain visible', () => {
  function values(value) { return Object.values(value).flatMap(item => item && typeof item === 'object' ? values(item) : [item]); }
  for (const asset of manifest.assets) {
    const inherited = new Set(values(read(asset.template, vanilla)));
    for (const value of values(read(asset.file))) {
      if (typeof value !== 'string' || !/^(ebps|sbps|weapon|abilities|slot_item|upgrade)\\.*\.lua$/i.test(value)) continue;
      references.checked++;
      const relative = value.replaceAll('\\', '/').replace(/\.lua$/i, '.rgd');
      if (!fs.existsSync(path.join(source, relative)) && !fs.existsSync(path.join(vanilla, relative))) {
        const issue = {file: asset.file, reference: value};
        (inherited.has(value) ? references.inherited_missing : references.new_missing).push(issue);
      }
    }
  }
  assert.equal(references.new_missing.length, 0, JSON.stringify(references.new_missing));
});
let localizationCount = 0;
check('Custom English strings resolve and their IDs do not collide with installed base-game English files', () => {
  // The UCS file is shared between features; verify this feature's own ID range.
  const bytes = fs.readFileSync(path.join(kit, 'workspace/Hedgefire', manifest.localization.file));
  assert.equal(bytes.readUInt16LE(0), 0xfeff);
  const strings = new Map(bytes.toString('utf16le').replace(/^\ufeff/, '').trim().split(/\r?\n/).map(line => {
    const index = line.indexOf('\t');
    return [Number(line.slice(0, index)), line.slice(index + 1)];
  }));
  const own = localization.featureEntries('elite-mortar', strings);
  assert.equal(sha(Buffer.from(JSON.stringify(own))), manifest.localization.fragment_sha256);
  assert.equal(own.length, manifest.localization.count);
  for (const text of strings.values()) assert(!/[\u0600-\u06ff]/u.test(text));
  for (const asset of manifest.assets) {
    function walk(value) { for (const [key, item] of Object.entries(value)) {
      if (item && typeof item === 'object') walk(item);
      else if (['screen_name', 'help_text', 'extra_text', 'ui_name'].includes(key) && typeof item === 'number' && item >= config.localization_first_id) assert(strings.has(item));
    } }
    walk(read(asset.file));
  }
  const folders = ['CoH/Engine/Locale/English', 'Engine/Locale/English', 'WW2/Locale/English', 'DLC1/Locale/English', 'DLC2/Locale/English', 'DLC3/Locale/English', 'CoH/WW2/Locale/English'];
  function walkFiles(folder) { return fs.readdirSync(folder, {withFileTypes: true}).flatMap(item => item.isDirectory() ? walkFiles(path.join(folder, item.name)) : [path.join(folder, item.name)]); }
  for (const folder of folders) {
    const full = path.join(game, folder);
    if (!fs.existsSync(full)) continue;
    for (const file of walkFiles(full).filter(file => /\.ucs$/i.test(file))) {
      localizationCount++;
      for (const line of fs.readFileSync(file).toString('utf16le').replace(/^\ufeff/, '').split(/\r?\n/)) {
        assert(!strings.has(Number(line.split('\t', 1)[0])), `Localization ID collision: ${file}`);
      }
    }
  }
  assert(localizationCount > 0);
});
const report = {ok: true, checks, totals, rgd_files: manifest.assets.length, references, original_english_files_checked: localizationCount,
  custom_localization_entries: manifest.localization.count, game_started: false,
  runtime_validation: {Skirmish: 'Pending: recruit, count, reinforce, fire all modes, retreat and lose officer',
    Campaign: 'Pending: fresh US mission with available Weapons Support Center; scripts may restrict recruitment',
    LAN: 'Pending: identical files on every peer, lobby and match test'}};
fs.writeFileSync(path.join(kit, 'reports/elite-mortar-verification.json'), JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify({...report, references: {checked: references.checked, inherited_missing: references.inherited_missing.length, new_missing: references.new_missing.length}}, null, 2));
