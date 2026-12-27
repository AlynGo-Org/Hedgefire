'use strict';
// Blitzkrieg's weapons for Hedgefire (docs/blitzkrieg-weapons.md): the inventory of every distinct
// Blitzkrieg hand-held and team weapon, with the army that has it, its shop page and the stock weapon
// of its class that sets its scale. Reads local/reference/blitzkrieg (the patch layer over the base) against
// the stock data (local/reference/vanilla) and writes config/blitzkrieg-weapons.json, which the copying build
// (scripts/build-blitzkrieg-weapons.js) reads.
//
//   node scripts/inventory-blitzkrieg-weapons.js           write config/blitzkrieg-weapons.json
//   node scripts/inventory-blitzkrieg-weapons.js --check   verify it matches the reference data
//
// Hand-held: a Blitzkrieg-only slot item a squad holds as its own weapon (owner squad, weapon type
// squad, hardpoint 1, not a vehicle's mount) that a Blitzkrieg upgrade or squad gives; its army is that
// upgrade's or squad's. Out: abilities (accessory and player items: grenades, mines, barrages, the
// Panzerfaust), vehicle and position items, markers, items on a weapon a stock item already carries
// (that item's variants), the line infantry's own rifles, and an item on a team weapon's weapon (the
// team counts).
// Team: a Blitzkrieg-only entity with team_weapon_ext whose squad an army's Blitzkrieg building, gun
// position or call-in makes; a position's or decoy's gun folds into the mobile version of its weapon
// and brings its makers. Out: entities whose main weapon a stock team fires (its variants), and
// weapons no army makes (single and starting versions are placed by maps and scripts). Variants of
// one weapon count once: the suffixes below, "copy of", one weapon file, or equal statistics.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./lib/rgd-edit');

const check = process.argv.includes('--check');
const OUTPUT = path.join(lib.kit, 'config/blitzkrieg-weapons.json');
const BK_LAYERS = ['patch', 'base'].map(layer => path.join(lib.places.reference, 'blitzkrieg', layer, 'Data/attrib'));
const VARIANT = /(_single|_starting|_stellung|_fhq|_nest|_gunnest|_bunker|_emplacement|_mobile|_securement|_folded|_dummy|_commandos?|_fsj|_82nd|_gebirgs|_build|_callin|_brandtrupp|_no_slotsize|_no_icon|_ts)$/;
const VEHICLE_MOUNT = /turret|vehicle|halftrack|_mount|sidecar|carrier|dingo|cckw|tripod|stuka|calliope|_m21|scott|stuart/i;
const LINE_RIFLE = /garand|kar_?98|lee_enfield|carbine/i;
const SPECIAL_RIFLE = /sniper|scoped|_zf|sharpshooter|grenade|shotgun|trench/i;
const ARMY_FOLDERS = {allies: 'allies', allies_cw: 'allies_commonwealth', allies_commonwealth: 'allies_commonwealth', axis: 'axis',
  axis_pe: 'axis_panzer_elite', axis_panzer_elite: 'axis_panzer_elite'};
const SIDE = {allies: 'allied', allies_commonwealth: 'allied', axis: 'axis', axis_panzer_elite: 'axis'};
// A page holds ten weapons, the British HQ truck nine (its cell 5 is its build menu): docs/blitzkrieg-weapons.md.
// Keyed by side for the hand-held pages (the allied side's include the truck's) and by army for the
// heavy pages; "axis" is both the axis side and the Wehrmacht, ten either way.
const CAPACITY = {allied: 9, axis: 10, allies: 10, allies_commonwealth: 9, axis_panzer_elite: 10};

// The stock weapon of each class, whose ranges a copy takes (by army, else by side).
const W = 'weapon/';
const REFERENCES = {
  'machine_gun:allied': W + 'allies/small_arms/machine_gun/light_machine_gun/m1918_browning_automatic_rifle',
  'machine_gun:axis': W + 'axis/small_arms/machine_gun/light_machine_gun/mg42_lmg',
  'submachine_gun:allied': W + 'allies/small_arms/machine_gun/sub_machine_gun/m1_thompson_smg',
  'submachine_gun:axis': W + 'axis/small_arms/machine_gun/sub_machine_gun/mp40_smg',
  'assault_rifle:axis': W + 'axis/small_arms/machine_gun/sub_machine_gun/mp44_assault_rifle',
  'scoped_rifle:allied': W + 'allies_cw/small_arms/single_fire/rifle/cw_lee_enfield_sharpshooter',
  'scoped_rifle:axis': W + 'allies_cw/small_arms/single_fire/rifle/cw_lee_enfield_sharpshooter',
  'shotgun:allied': W + 'allies/small_arms/machine_gun/sub_machine_gun/m1_thompson_smg',
  'anti_tank_launcher:allied': W + 'allies/ballistic_weapon/infantry_anti_tank_weapon/m1_bazooka_atw',
  'anti_tank_launcher:axis': W + 'axis/ballistic_weapon/infantry_anti_tank_weapon/panzerschreck_atw',
  'anti_tank_rifle:allied': W + 'boys_at_rifle',
  'anti_tank_rifle:axis': W + 'boys_at_rifle',
  'grenade_launcher:allied': W + 'allies_cw/small_arms/single_fire/rifle/cw_lee_enfield_rifle_grenade',
  'grenade_launcher:axis': W + 'allies_cw/small_arms/single_fire/rifle/cw_lee_enfield_rifle_grenade',
  'heavy_machine_gun:allied': W + 'allies/small_arms/machine_gun/heavy_machine_gun/m1917_browning_30_cal_hmg',
  'heavy_machine_gun:axis': W + 'axis/small_arms/machine_gun/heavy_machine_gun/mg42_hmg',
  'mortar:allies': W + 'allies/ballistic_weapon/mortar/m2_60mm_mortar',
  'mortar:allies_commonwealth': W + 'allies_cw/ballistic_weapon/mortar/cw_3inch_mortar',
  'mortar:axis': W + 'axis/ballistic_weapon/mortar/grw34_81mm_mortar',
  'anti_tank_gun:allied': W + 'allies/ballistic_weapon/anti_tank_gun/m1_57mm_atg',
  'anti_tank_gun:axis': W + 'axis/ballistic_weapon/anti_tank_gun/50mm_pak_38',
  'howitzer:allies': W + 'allies/ballistic_weapon/howitzer/m2a1_105mm_gun',
  'howitzer:allies_commonwealth': W + 'allies_cw/ballistic_weapon/howitzer/cw_25_pounder_howitzer',
  'howitzer:axis': W + 'allies/ballistic_weapon/howitzer/la_fiere_axis_m2a1_105mm_gun',
  'anti_aircraft_gun:allied': W + 'allies_cw/ballistic_weapon/tank_gun/cw_40mm_bofors_aa_gun',
  'anti_aircraft_gun:axis': W + 'axis_pe/ballistic_weapon/tank_gun/pe_flak38_20mm_luftwaffe',
  'rocket_launcher:axis': W + 'axis/ballistic_weapon/rockets/150mm_nebelwerfer',
};

const failures = [];
const verify = (ok, message) => { if (!ok) failures.push(message); };
// Sorting by code points, not the system's locale, so the output is the same on every machine.
const byCode = (a, b) => (a < b ? -1 : a > b ? 1 : 0);

// --- Reading ----------------------------------------------------------------------------------
const find = (table, name) => table?.entries?.find(entry => entry.name === name)?.value;
const walk = folder => fs.existsSync(folder) ? fs.readdirSync(folder, {withFileTypes: true}).flatMap(entry =>
  entry.isDirectory() ? walk(path.join(folder, entry.name)) : entry.name.endsWith('.rgd') ? [path.join(folder, entry.name)] : []) : [];
const relativeTo = (root, file) => path.relative(root, file).split(path.sep).join('/').toLowerCase();
const toRelative = ref => ref.replaceAll('\\', '/').replace(/\.lua$/i, '.rgd').toLowerCase();
const stem = relative => relative.replace(/\.rgd$/, '');
const bkPath = relative => BK_LAYERS.map(root => path.join(root, relative)).find(file => fs.existsSync(file));
const stockHas = relative => fs.existsSync(path.join(lib.vanilla, relative));
const cache = new Map();
const readBk = relative => {
  const key = `bk:${relative}`;
  if (!cache.has(key)) { const file = bkPath(relative); cache.set(key, file ? lib.parse(fs.readFileSync(file)).gameData : null); }
  return cache.get(key);
};
const readStock = relative => {
  const key = `stock:${relative}`;
  if (!cache.has(key)) cache.set(key, stockHas(relative) ? lib.parse(lib.readVanilla(relative)).gameData : null);
  return cache.get(key);
};
const bkFiles = folder => [...new Set(BK_LAYERS.flatMap(root => walk(path.join(root, folder)).map(file => relativeTo(root, file))))].sort();
const strings = (table, out = []) => {
  for (const entry of table?.entries ?? []) {
    if (entry.name === '$REF') continue;
    if (entry.value && typeof entry.value === 'object') strings(entry.value, out);
    else if (typeof entry.value === 'string' && entry.value) out.push(entry.value);
  }
  return out;
};
// Every numeric leaf of a weapon file, the statistics two weapon files are compared by.
const numbers = (table, prefix = '', out = {}) => {
  for (const entry of table?.entries ?? []) {
    if (entry.name === '$REF') continue;
    const key = `${prefix}/${entry.name}`;
    if (entry.value && typeof entry.value === 'object') numbers(entry.value, key, out);
    else if (typeof entry.value === 'number' && !/ui_|icon|_fx|sound|anim/i.test(key)) out[key] = Number(entry.value.toPrecision(6));
  }
  return out;
};
const statistics = data => JSON.stringify(Object.entries(numbers(data)).sort(([a], [b]) => byCode(a, b)));
const armyOfFolder = relative => { const parts = relative.split('/'); return ARMY_FOLDERS[parts[1] === 'races' ? parts[2] : parts[1]]; };
const identity = relative => {
  let name = path.posix.basename(stem(relative)).replace(/^copy of /, '');
  while (VARIANT.test(name)) name = name.replace(VARIANT, '');
  return name;
};

// --- Hand-held weapons ----------------------------------------------------------------------------
const pageOf = weapon => {
  if (/infantry_anti_tank_weapon|boys_at_rifle|panzerbuchse|granatbuchse|_heat\b|grenade_launcher_heat/.test(weapon)) return 'anti_tank';
  if (/light_machine_gun|heavy_machine_gun/.test(weapon)) return 'machine_guns';
  if (/sub_machine_gun|single_fire\/rifle|flame_throwers/.test(weapon)) return 'rifles';
  return null;
};
const classOf = weapon => {
  if (/infantry_anti_tank_weapon/.test(weapon)) return 'anti_tank_launcher';
  if (/boys_at_rifle|panzerbuchse/.test(weapon)) return 'anti_tank_rifle';
  if (/granatbuchse|grenade_launcher/.test(weapon)) return 'grenade_launcher';
  if (/heavy_machine_gun|light_machine_gun/.test(weapon)) return 'machine_gun';
  if (/assault_rifle/.test(weapon)) return 'assault_rifle';
  if (/sub_machine_gun/.test(weapon)) return 'submachine_gun';
  if (/trench|shotgun/.test(weapon)) return 'shotgun';
  if (/sniper|scoped|_zf|sharpshooter/.test(weapon)) return 'scoped_rifle';
  return null;
};
const reference = (kind, army) => REFERENCES[`${kind}:${army}`] ?? REFERENCES[`${kind}:${SIDE[army]}`];

const stockItems = new Set(walk(path.join(lib.vanilla, 'slot_item')).map(file => relativeTo(lib.vanilla, file)));
// The weapon files the stock game already offers as items: a Blitzkrieg item on one of them is that
// item's variant. A stock weapon file that no stock item carries (the M3 grease gun and the Sten arm
// stock crews) is new as an item.
const stockItemWeapons = new Set([...stockItems].map(relative => {
  const file = find(find(find(readStock(relative), 'slot_item_bag'), 'weapon'), 'weapon');
  return file ? toRelative(file) : null;
}).filter(Boolean));
const upgrades = bkFiles('upgrade');
const squadFiles = bkFiles('sbps');
const givers = new Map(); // slot item -> [{upgrade or squad, army}]
for (const relative of [...upgrades, ...squadFiles]) {
  const army = armyOfFolder(relative);
  if (!army) continue;
  for (const text of strings(readBk(relative))) {
    if (!/^slot_item\\/i.test(text)) continue;
    const item = toRelative(text);
    if (!givers.has(item)) givers.set(item, []);
    givers.get(item).push({by: relative, army});
  }
}
const excluded = [];
const out = (item, reason) => { excluded.push({item, reason}); return null; };
const teamWeaponFiles = new Set(); // filled below, for items that fire a team weapon's weapon
const handCandidates = bkFiles('slot_item').filter(relative => !stockItems.has(relative)).map(relative => {
  const bag = find(readBk(relative), 'slot_item_bag');
  const weapon = find(bag, 'weapon');
  const file = find(weapon, 'weapon') ? toRelative(find(weapon, 'weapon')) : '';
  if (!file) return out(relative, 'no weapon (a marker or an ability)');
  if (find(bag, 'owner_type') !== 'squad' || find(weapon, 'type') !== 'squad') return out(relative, 'an ability item (accessory or player)');
  if (find(bag, 'hardpoint') !== 1 || VEHICLE_MOUNT.test(file)) return out(relative, 'a vehicle or position mount');
  if (stockItemWeapons.has(file)) return out(relative, `a stock item's weapon (${stem(file)})`);
  if (/single_fire\/rifle/.test(file) && LINE_RIFLE.test(file) && !SPECIAL_RIFLE.test(file)) return out(relative, 'a line infantry rifle');
  const given = givers.get(relative) ?? [];
  if (!given.length) return out(relative, 'given to no squad by a Blitzkrieg upgrade or squad');
  return {item: relative, weapon: file, given, ground: find(bag, 'drop_item_entity') ? toRelative(find(bag, 'drop_item_entity')) : null,
    slot_size: find(bag, 'slot_size'), stats: statistics(readBk(file))};
}).filter(Boolean);

// --- Team weapons -----------------------------------------------------------------------------------
const stockEntities = new Set(walk(path.join(lib.vanilla, 'ebps')).map(file => relativeTo(lib.vanilla, file)));
// The weapons the stock teams fire: a Blitzkrieg team on one of them is that team's variant. A stock
// weapon that no stock team fires (the Maxson's quad .50, the M16 half-track's) is new as a team.
const stockTeamWeapons = new Set([...stockEntities].flatMap(relative => {
  const data = readStock(relative);
  return find(data, 'team_weapon_ext') ? strings(find(data, 'combat_ext')).filter(text => /^weapon\\/i.test(text)).map(toRelative) : [];
}));
const POSITION = /(_nest|_gunnest|_stellung|_emplacement|_bunker|_dummy)$/;
const squads = squadFiles.map(relative => {
  const units = find(find(readBk(relative), 'squad_loadout_ext'), 'unit_list');
  const entities = (units?.entries ?? []).filter(entry => entry.name !== '$REF')
    .map(entry => find(find(entry.value, 'type'), 'type')).filter(Boolean).map(toRelative);
  return {relative, entities};
});
// Who makes each squad: an army's building or vehicle that names it (a production building's squad
// table, or a gun position an engineer builds, which makes its crewed team: Blitzkrieg's
// machine_gun_nest_50cal, quad_trailer_gun_nest, mortar_gun_nest, flak38_gun_nest), or an ability
// (a call-in). Not a team weapon's own entity, and not a position a map places (_starting).
const makers = new Map();
const addMaker = (squad, by, army) => { if (!makers.has(squad)) makers.set(squad, []); makers.get(squad).push({by, army}); };
for (const relative of bkFiles('ebps').filter(file => /^ebps\/races\//.test(file) && !/_starting\.rgd$/.test(file))) {
  const data = readBk(relative);
  if (find(data, 'team_weapon_ext')) continue;
  for (const text of strings(data)) if (/^sbps\\/i.test(text)) addMaker(toRelative(text), relative, armyOfFolder(relative));
}
for (const relative of bkFiles('abilities')) {
  for (const text of strings(readBk(relative))) {
    if (/^sbps\\races\\/i.test(text)) addMaker(toRelative(text), relative, armyOfFolder(toRelative(text)));
  }
}
const mainWeapon = list => list.find(file => !/barrage|smoke|incendiary|victor|airburst|canister|_he$|steilfeuer|feuerleit|nebel$|fern|overwatch|dummy|tread_breaker|_aa$|_aa_|starting/.test(stem(file))) ?? list[0];
const teamClass = file => {
  if (/heavy_machine_gun|light_machine_gun/.test(file)) return 'heavy_machine_gun';
  if (/\/mortar\//.test(file)) return 'mortar';
  if (/anti_tank_gun/.test(file) && /leig|infantry_gun/i.test(file)) return 'howitzer';
  if (/anti_tank_gun/.test(file)) return 'anti_tank_gun';
  if (/howitzer/.test(file)) return 'howitzer';
  if (/rockets/.test(file)) return 'rocket_launcher';
  if (/flak|bofors|quad_50|_aa/.test(file)) return 'anti_aircraft_gun';
  return null;
};
// A position's or decoy's gun is not a team of its own, but its army has the weapon: it folds into the
// mobile version of the same weapon and brings its makers. A gun its crew cannot move (team_weapon_type
// tp_stationary, as the stock Bofors, Flakvierling and 3-inch emplacement) is a position whatever its
// name: Blitzkrieg's Maxson, 107 mm mortar, Flak 38 and Flak 43, which its gun nests make where an
// engineer builds them; a shop made the Maxson and it vanished, and its 107 mm could never leave the
// shop (blitzkrieg_teams, runs 20261206T141949Z and 143936Z).
const STATIONARY = 'tp_stationary';
const teamCandidates = bkFiles('ebps').filter(relative => !stockEntities.has(relative) && find(readBk(relative), 'team_weapon_ext')).map(relative => {
  if (/\/buildings\//.test(relative)) return out(relative, 'a building (an emplacement)');
  const weapons = [...new Set(strings(find(readBk(relative), 'combat_ext')).filter(text => /^weapon\\/i.test(text)).map(toRelative))];
  if (!weapons.length) return out(relative, 'fires no weapon');
  if (stockTeamWeapons.has(mainWeapon(weapons))) return out(relative, `a stock team's weapon (${stem(mainWeapon(weapons))})`);
  weapons.forEach(file => teamWeaponFiles.add(file));
  const carriers = squads.filter(squad => squad.entities.includes(relative)).map(squad => squad.relative);
  const made = carriers.flatMap(squad => (makers.get(squad) ?? []).map(maker => ({squad, ...maker})));
  const stationary = find(find(readBk(relative), 'team_weapon_ext'), 'team_weapon_type') === STATIONARY;
  return {entity: relative, weapons, main: mainWeapon(weapons), carriers, made, position: stationary || POSITION.test(stem(path.posix.basename(relative))),
    stats: statistics(readBk(mainWeapon(weapons)))};
}).filter(Boolean);

// --- Folding variants ----------------------------------------------------------------------------
// One weapon: one identity, one weapon file or equal statistics; groups joined until none share a key.
const join = (list, keys) => {
  let groups = list.map(item => [item]);
  for (let changed = true; changed;) {
    changed = false;
    for (let a = 0; a < groups.length && !changed; a++) {
      for (let b = a + 1; b < groups.length && !changed; b++) {
        if (groups[a].some(x => groups[b].some(y => keys.some(key => key(x) === key(y))))) {
          groups[a] = [...groups[a], ...groups.splice(b, 1)[0]];
          changed = true;
        }
      }
    }
  }
  return groups;
};
const handGroups = join(handCandidates.filter(candidate => {
  if (teamWeaponFiles.has(candidate.weapon)) { out(candidate.item, `fires a team weapon's weapon (${stem(candidate.weapon)}): the team counts`); return false; }
  return true;
}), [item => identity(item.item), item => item.weapon, item => item.stats]);
const teamGroups = join(teamCandidates, [team => identity(team.entity), team => team.main, team => team.stats]);

const primaryOf = (group, isPrimary) => group.find(isPrimary) ?? group[0];
const handHeld = handGroups.map(group => {
  const main = primaryOf([...group].sort((a, b) => byCode(a.item, b.item)), item => !VARIANT.test(stem(path.posix.basename(item.item))) && !/copy of/.test(item.item));
  const armies = [...new Set(group.flatMap(item => item.given.map(given => given.army)))].sort();
  const kind = classOf(main.weapon);
  const sides = [...new Set(armies.map(army => SIDE[army]))];
  return {
    id: identity(main.item), page: pageOf(main.weapon), class: kind, armies, list: sides.length === 1 ? sides[0] : sides.join('+'),
    item: main.item, weapon: main.weapon, ground: main.ground, slot_size: main.slot_size,
    variants: group.filter(item => item !== main).map(item => item.item).sort(),
    given_by: [...new Set(group.flatMap(item => item.given.map(given => given.by)))].sort(),
    reference: sides.length === 1 ? reference(kind, armies[0]) && toRelative(reference(kind, armies[0]) + '.lua') : null,
  };
}).sort((a, b) => byCode(a.list, b.list) || byCode(a.page, b.page) || byCode(a.id, b.id));
const team = teamGroups.flatMap(group => {
  const mobile = group.filter(item => !item.position);
  const made = group.flatMap(item => item.made);
  if (!mobile.length || !made.length) {
    group.forEach(item => out(item.entity, !mobile.length ? "only a position's or a decoy's gun (its crew cannot move it)" : 'no army makes a squad that carries it (placed by maps or scripts, or captured)'));
    return [];
  }
  // Each army that makes it gets its own entry (heavy weapons are sold by that army's shop only), on
  // the mobile entity a squad of that army carries; its squads are the ones the army makes, else its
  // other squads of that weapon, never a recrewing (capture) squad.
  return [...new Set(made.map(entry => entry.army))].sort().flatMap(army => {
    const own = mobile.filter(item => item.carriers.some(squad => armyOfFolder(squad) === army)).sort((a, b) => byCode(a.entity, b.entity));
    if (!own.length) { verify(false, `${army} ${identity(group[0].entity)}: no squad of that army carries a mobile version`); return []; }
    const main = primaryOf(own, item => !VARIANT.test(stem(path.posix.basename(item.entity))));
    const ownSquads = [...new Set(own.flatMap(item => item.carriers))].filter(squad => armyOfFolder(squad) === army && !/heavy_weapon_capture_squad|_starting|_nest|_stellung|_emplacement|_bunker/.test(squad)).sort(byCode);
    const madeSquads = ownSquads.filter(squad => made.some(entry => entry.squad === squad));
    const kind = teamClass(main.main);
    return [{
      id: identity(main.entity), army, page: 'heavy', class: kind, entity: main.entity, weapon: main.main,
      squads: madeSquads.length ? madeSquads : ownSquads,
      made_by: [...new Set(made.filter(entry => entry.army === army).map(entry => entry.by))].sort(byCode),
      variants: group.filter(item => item !== main).map(item => item.entity).sort(byCode),
      reference: reference(kind, army) ? toRelative(reference(kind, army) + '.lua') : null,
    }];
  });
}).sort((a, b) => byCode(a.army, b.army) || byCode(a.id, b.id));
for (const entry of team) verify(entry.squads.length > 0, `${entry.army} ${entry.id}: no squad of that army carries it`);

// Blitzkrieg's own version of each reference (its patch or base layer, else the stock file it inherits).
for (const entry of [...handHeld, ...team]) {
  entry.blitzkrieg_reference = entry.reference && bkPath(entry.reference) ? 'blitzkrieg' : 'stock';
}

// --- Checks ---------------------------------------------------------------------------------------
for (const entry of [...handHeld, ...team]) {
  verify(entry.page, `${entry.id}: no page`);
  verify(entry.class, `${entry.id}: no class for ${entry.weapon}`);
  verify(entry.reference && stockHas(entry.reference), `${entry.id}: no stock reference weapon for ${entry.class} (${entry.armies ?? entry.army})`);
}
for (const entry of handHeld) verify(!entry.list.includes('+'), `${entry.id}: given by both sides (${entry.armies})`);
// Every page fits its shops: the stock weapons' pages by the same rule, plus the copies.
const shops = lib.readConfig('weapon-production.json');
const stockPages = {};
// The shops' own weapons only: the copies (a `blitzkrieg` hand-held weapon, a team with its `squad`) are
// counted from this inventory below.
for (const weapon of shops.weapons.filter(w => !w.blitzkrieg && !w.squad)) {
  const data = readStock(weapon.items[0]) ?? lib.parse(lib.readSource(weapon.items[0])).gameData;
  const file = toRelative(find(find(find(data, 'slot_item_bag'), 'weapon'), 'weapon'));
  const page = pageOf(file);
  verify(page, `stock ${weapon.id}: no page for ${file}`);
  const key = `${weapon.list}:${page}`;
  stockPages[key] = (stockPages[key] ?? 0) + 1;
}
const pages = {};
for (const [key, count] of Object.entries(stockPages)) pages[key] = {stock: count, blitzkrieg: 0};
for (const entry of handHeld) {
  const key = `${entry.list}:${entry.page}`;
  pages[key] ??= {stock: 0, blitzkrieg: 0};
  pages[key].blitzkrieg += 1;
}
for (const entry of team) {
  const key = `${entry.army}:heavy`;
  pages[key] ??= {stock: 0, blitzkrieg: 0};
  pages[key].blitzkrieg += 1;
}
for (const [key, count] of Object.entries(pages)) {
  const capacity = CAPACITY[key.split(':')[0]];
  count.capacity = capacity;
  verify(count.stock + count.blitzkrieg <= capacity, `page ${key}: ${count.stock + count.blitzkrieg} weapons for ${capacity} cells`);
}
// The design's cases (docs/blitzkrieg-weapons.md, the owner's list of 2026-12-05).
const has = (list, id, armyOrList) => list.some(entry => entry.id === id && (entry.army === armyOrList || entry.list === armyOrList));
for (const id of ['allies_m3_grease_gun', 'allies_m1919a6_lmg_item', 'allies_m1941_lmg_item', 'allies_m12_shotgun']) verify(has(handHeld, id, 'allied'), `${id}: missing`);
for (const id of ['axis_mg34', 'axis_stg44_zf4', 'axis_pzb39']) verify(has(handHeld, id, 'axis'), `${id}: missing`);
verify(has(handHeld, 'cw_sten_smg', 'allied'), 'the Sten: missing');
for (const id of ['m2hb_50cal_hmg', 'm1919a4_30cal_hmg', 'm1_80mm_mortar', 'm3_37mm_at_gun', 'm5_76mm_towed_at_gun'])
  verify(has(team, id, 'allies'), `US ${id}: missing`);
for (const id of ['37mm_pak36', '75mm_pak40', '88mm_pak43', '75mm_leig18']) verify(has(team, id, 'axis'), `Wehrmacht ${id}: missing`);
// In Blitzkrieg the Panzer Elite's Kampfgruppe Kompanie makes the 50 and 120 mm mortars, not the Wehrmacht.
for (const id of ['300mm_nebelwerfer', 'granatewerfer_36_50mm_mortar', 'granatewerfer_42_120mm_mortar', '75mm_pak40'])
  verify(has(team, id, 'axis_panzer_elite'), `Panzer Elite ${id}: missing`);
for (const id of ['cw_2inch_mortar', 'cw_4_2_inch_mortar', '1897_75mm_atg', 'm1a1_75mm_howitzer']) verify(has(team, id, 'allies_commonwealth'), `British ${id}: missing`);
// Positions, decoys and stock teams' variants stay out; so do the guns their crews cannot move.
verify(!team.some(entry => /mg42_hmg|25_pounder|cw_3inch|flakvierling|m5_76mm$/.test(entry.id)), "a position, a decoy or a stock team's variant counted");
verify(!team.some(entry => /m55_maxson|m2_107mm_mortar|flak38_2cm|flak43/.test(entry.id)), 'a gun its crew cannot move counted');
verify(!handHeld.some(entry => /grenades|mine|barrage|panzerfaust/.test(entry.id)), 'an ability counted as a weapon');

const result = {
  version: 1,
  note: 'Written by scripts/inventory-blitzkrieg-weapons.js from local/reference/blitzkrieg (5.3.6, the patch layer over the base) against the stock data; docs/blitzkrieg-weapons.md. Edit the script, not this file.',
  hand_held: handHeld, team, pages,
  excluded: excluded.sort((a, b) => byCode(a.item, b.item) || byCode(a.reason, b.reason)),
};
const text = JSON.stringify(result, null, 2) + '\n';
if (failures.length) {
  console.error(failures.map(failure => `FAIL ${failure}`).join('\n'));
  process.exit(1);
}
if (check) {
  assert(fs.existsSync(OUTPUT) && fs.readFileSync(OUTPUT, 'utf8') === text, 'config/blitzkrieg-weapons.json differs from the reference data; run without --check');
} else {
  fs.writeFileSync(OUTPUT, text);
}
console.log(JSON.stringify({ok: true, mode: check ? 'checked' : 'written', hand_held: handHeld.length, team: team.length, pages}, null, 2));
