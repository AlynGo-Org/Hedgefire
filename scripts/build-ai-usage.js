'use strict';
// The AI uses everything (docs/ai-usage.md; settings: config/ai-usage.json).
//
//   node scripts/build-ai-usage.js --write   write this build's files and the report
//   node scripts/build-ai-usage.js --check   verify the mod source
//
// Writes:
// - the stock abilities that take the AI tactics layer (scripts/lib/ai-tactics.js) and that no other build writes;
// - abilities/hedgefire_ai_<ability>.rgd, an AI player's copy of an officer's order that brings a glider or a plane (`orders.landings`, `orders.passes`);
// - Data/scar/hedgefire_ai_orders.scar from scripts/templates/ai-orders.scar: per squad of the four armies, the orders
//   of `orders` it has (scripts/lib/ai-content.js reads them from the mod), and the mod's scarutil.scar;
// - reports/ai-usage-verification.json (with --write).
// It runs after the builds that write squads and abilities. --check also proves that nothing new is forgotten: every
// order of the four armies' squads that the AI is not told to use stands in `orders` or, with its reason, in `left_off`. A tactic
// that names no class tells it nothing (ai_officer_calls, 2026-12-24).
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./lib/rgd-edit');
const scarutil = require('./lib/scarutil');
const aiTactics = require('./lib/ai-tactics');
const companyCommanders = require('./lib/company-commanders');
const commandCards = require('./lib/command-cards');
const {RACES, read, at, inventory, isMark} = require('./lib/ai-content');

const args = process.argv.slice(2);
assert(args.length === 1 && ['--write', '--check'].includes(args[0]), 'Use --write or --check');
const write = args[0] === '--write';
const MODULE = 'Data/scar/hedgefire_ai_orders.scar';
const TEMPLATE = 'scripts/templates/ai-orders.scar';
const REPORT = path.join(lib.kit, 'reports/ai-usage-verification.json');
const previous = fs.existsSync(REPORT) ? JSON.parse(fs.readFileSync(REPORT, 'utf8')) : null;
const previousFiles = new Map((previous?.files ?? []).map(item => [item.file, item.sha256]));
const {config} = aiTactics;
const {orders} = config;
const failures = [];
const file = name => `abilities/${name}.rgd`;
const lua = relative => relative.replace(/\.rgd$/, '.lua');
const dataPath = relative => path.join(lib.places.source, 'Hedgefire', relative);
const inSource = relative => fs.existsSync(path.join(lib.source, relative));

// --- The tactics of the stock files ------------------------------------------------------------------------
const abilityFiles = [];
for (const relative of aiTactics.groups.keys()) {
  if (!fs.existsSync(path.join(lib.vanilla, relative))) continue;  // a copy: its own build applies the layer
  const original = lib.readVanilla(relative);
  const data = structuredClone(lib.parse(original).gameData);
  if (!aiTactics.apply(relative, data)) continue;
  companyCommanders.regate(relative, data);  // a stock order a commander node opens (the Victor Target)
  const candidate = lib.rebuild(original, data);
  const current = inSource(relative) ? lib.readSource(relative) : null;
  if (current && !current.equals(original) && !current.equals(candidate) && lib.sha(current) !== previousFiles.get(relative)) continue;  // another build's
  abilityFiles.push({relative, candidate});
}

// --- An officer's glider or plane, called by his player -----------------------------------------------------------------
// The conditions put to the squad go (the rule asks them); its price, recharge and what it does stay.
const NONE = 'requirements\\required_none.lua';
const byPlayer = new Map();  // the squad's order -> {twin, kind, rank, and what the settings say}
for (const [kind, {ability: name, ...told}] of [...orders.landings.map(one => ['landing', one]), ...orders.passes.map(one => ['pass', one])]) {
  assert(read(file(name)) && read(told.lands ?? told.needs), `config/ai-usage.json ${kind}: ${name}, ${told.lands ?? told.needs}`);
  const relative = file(`hedgefire_ai_${name}`);
  const original = lib.readSource(file(name));
  const data = structuredClone(lib.parse(original).gameData);
  const asked = at(data, 'ability_bag.requirements').entries.filter(row => row.value?.entries);
  const rank = Math.max(0, ...asked.map(row => at(row.value, 'veterancy_rank') ?? 0));
  for (const row of asked) if (row.value.reference !== NONE) row.value = lib.instance(NONE);
  byPlayer.set(file(name), {twin: relative, kind, rank, ...told});
  abilityFiles.push({relative, candidate: lib.rebuild(original, data)});
}

// --- The orders of the SCAR rule ----------------------------------------------------------------------------
const listed = new Map();  // ability file -> {kind, when}
const list = (names, entry) => names.forEach(name => {
  assert(!listed.has(file(name)), `config/ai-usage.json: ${name} is listed twice`);
  assert(!aiTactics.groups.has(file(name)), `config/ai-usage.json: ${name} has a tactic and an order`);
  listed.set(file(name), entry);
});
orders.stands.forEach((stand, index) => list(stand.abilities, {kind: 'stands', when: stand.when, index}));
for (const kind of ['pages', 'follows', 'traps', 'bursts', 'points']) list(orders[kind], {kind});
const GATHER = new RegExp(orders.gathers);
for (const group of config.left_off) list(group.abilities, {kind: 'left_off'});
// An order one unit shows at a cell of its own (config/command-cards.json) is told as the order it stands for.
const cardVariants = commandCards.variants();
const boarders = new Set(orders.boarders);

const squads = new Map();  // squad file -> {stands, pages, follows, traps, bursts, points, gathers, landing, pass}
const used = new Set();
const unknown = new Map();
const blind = new Map();
const drawn = new Map();
for (const race of Object.keys(RACES)) {
  const found = inventory(race);
  for (const [squad, abilities] of Object.entries(found.abilities)) {
    for (const relative of abilities) {
      const known = cardVariants.get(relative) ?? relative;
      const called = byPlayer.get(known);
      if (called) squads.set(squad, {...(squads.get(squad) ?? {}), [called.kind]: called});
      const entry = listed.get(known) ?? (GATHER.test(known) ? {kind: 'gathers'} : undefined);
      if (entry) used.add(known);
      if (entry && entry.kind !== 'left_off') {
        const own = squads.get(squad) ?? {};
        // A squad two armies' inventories reach (a call-in of the other army of its side) is told once.
        if (!own[entry.kind]?.some(held => held.relative === relative)) (own[entry.kind] ??= []).push({relative, ...entry});
        squads.set(squad, own);
      }
      const tactic = at(read(relative), 'ability_bag.ai_tactic');
      const told = (at(tactic, 'priority') ?? -1) >= 0 && (at(tactic, 'class_list')?.entries ?? []).some(row => row.name !== '$REF' && row.value);
      if (!entry && !told && !isMark(relative) && !aiTactics.groups.has(known) && !aiTactics.groups.has(relative)) unknown.set(relative, [...(unknown.get(relative) ?? []), squad]);
      // An order with a target that no filter of its tactic finds is never given (Blitzkrieg's pinning bursts, 2026-12-22).
      const aimed = at(read(relative), 'ability_bag.activation') === 'targeted' && !aiTactics.groups.has(known)
        && !['squad', 'position', 'entity'].some(kind => at(read(relative), `ability_bag.ai_tactic.${kind}_target_filter`));
      if (told && !entry && aimed) blind.set(relative, squad);
      // A targeted order that asks for a direction is refused to a squad: no order to one carries it (docs/blitzkrieg-architecture.md, measured in game).
      if (told && !entry && !called && at(read(relative), 'ability_bag.activation') === 'targeted' && at(read(relative), 'ability_bag.ui_direction_required') === true) drawn.set(relative, squad);
    }
  }
}
// An order on the second page of a squad that has no page button is one nobody can give, a player neither: the Stormtrooper
// backup squad's "follow" of Blitzkrieg. The rule leaves it out; the report lists it.
const SECOND_PAGE = 'upgrade\\ability_lock_out_submenue.lua';
const onSecondPage = relative => (at(read(relative), 'ability_bag.requirements')?.entries ?? []).some(({value}) => value?.entries
  && at(value, 'upgrade_name') === SECOND_PAGE && at(value, 'is_present') === true && /display/.test(at(value, 'reason') ?? ''));
const unreachable = [];
for (const [squad, own] of squads) {
  if (own.pages) continue;
  for (const kind of ['stands', 'follows', 'traps', 'bursts', 'points', 'gathers']) {
    for (const entry of own[kind] ?? []) if (onSecondPage(entry.relative)) unreachable.push({squad, order: entry.relative});
    if (own[kind]) own[kind] = own[kind].filter(entry => !onSecondPage(entry.relative));
    if (!own[kind]?.length) delete own[kind];
  }
  if (!Object.keys(own).length) squads.delete(squad);
}
for (const boarder of boarders) {
  assert(read(boarder), `config/ai-usage.json: no squad ${boarder}`);
  squads.set(boarder, {...(squads.get(boarder) ?? {}), board: true});
}
for (const [relative, who] of unknown) failures.push(`${relative}: the AI is not told to use it (${who.slice(0, 3).join(', ')}); give it a tactic, an order or a reason in config/ai-usage.json`);
for (const [relative, squad] of blind) failures.push(`${relative}: the AI is told to use it, and no filter of its tactic finds a target (${squad}): config/ai-usage.json tactics`);
for (const [relative, squad] of drawn) failures.push(`${relative}: the AI is told to use it, and no order to a squad carries the direction it asks for (${squad}): config/ai-usage.json landings, passes or left_off`);
for (const [relative, entry] of listed) if (!used.has(relative)) failures.push(`config/ai-usage.json: no squad of the four armies has ${relative} (${entry.kind})`);

// Every aircraft of the mod and the stock game.
const planes = new Set();
for (const root of [lib.vanilla, lib.source]) {
  const folder = path.join(root, 'ebps/races');
  for (const name of fs.existsSync(folder) ? fs.readdirSync(folder, {recursive: true}) : []) {
    const relative = `ebps/races/${name.replaceAll('\\', '/')}`.toLowerCase();
    if (new RegExp(orders.planes).test(relative)) planes.add(relative);
  }
}
assert(planes.size, 'config/ai-usage.json orders.planes matches no entity');

const ability = relative => `BP_GetAbilityBlueprint("${lua(relative)}")`;
const entity = relative => `BP_GetEntityBlueprint("${lua(relative)}")`;
// What an order names in the actions of one kind: where a squad gathers (retreat_action), what is set there (spawn_entity), whom a drop brings (paradrop_action).
function named(relative, action, field) {
  const found = [];
  (function walk(table) {
    for (const entry of table?.entries ?? []) {
      if (!entry.value?.entries) continue;
      const value = entry.value.reference === `action\\ability_action\\${action}.lua` ? at(entry.value, field) : null;
      if (value) found.push(value.replaceAll('\\', '/').replace(/\.lua$/i, '.rgd').toLowerCase());
      walk(entry.value);
    }
  })(at(read(relative), 'ability_bag.action_list'));
  assert(found.length, `${relative}: no ${action} names a ${field}`);
  return [...new Set(found)];
}
const page = relative => (onSecondPage(relative) ? ', page = 2' : (at(read(relative), 'ability_bag.requirements')?.entries ?? []).some(({value}) => value?.entries && at(value, 'upgrade_name') === SECOND_PAGE) ? ', page = 1' : '');
// An officer's retreat button disappears when its point stands. Mirror only an explicit
// NOT of a single required entity. Other gates can have different meanings.
function gatherOrder({relative}) {
  const to = named(relative, 'retreat_action', 'entity_type_to_retreat_to').map(entity);
  const exclusions = [];
  for (const {value} of at(read(relative), 'ability_bag.requirements')?.entries ?? []) {
    if (value?.reference !== 'requirements\\required_unary_expr.lua' || at(value, 'operation') !== 'not') continue;
    const active = at(value, 'requirement_table').entries.map(e => e.value).filter(node =>
      node?.reference && node.reference !== 'requirements\\required_none.lua');
    if (active.length !== 1 || active[0].reference !== 'requirements\\required_entity.lua') continue;
    const ref = at(active[0], 'entity_blueprint_name');
    if (ref && /_retreat_point\.lua$/i.test(ref)) exclusions.push(entity(ref.replaceAll('\\', '/').replace(/\.lua$/i, '.rgd')));
  }
  assert(exclusions.length <= 1, relative);
  const blocked = exclusions.length ? ', blocked_by = ' + exclusions[0] : '';
  return '{ability = ' + ability(relative) + ', to = {' + to.join(', ') + '}' + blocked + page(relative) + '}';
}
const entries = [...squads].sort(([a], [b]) => (a < b ? -1 : 1)).map(([squad, own]) => {
  const parts = [`squad = BP_GetSquadBlueprint("${lua(squad)}")`];
  if (own.stands) {
    const stands = own.stands.sort((a, b) => a.index - b.index || (a.relative < b.relative ? -1 : 1));
    parts.push(`stands = {${stands.map(stand => `{when = "${stand.when}", ability = ${ability(stand.relative)}}`).join(', ')}}`);
  }
  for (const [kind, name] of [['pages', 'page'], ['follows', 'follow'], ['traps', 'trap'], ['bursts', 'burst']]) if (own[kind]) parts.push(`${name} = {ability = ${ability(own[kind][0].relative)}}`);
  if (own.points) parts.push(`point = {ability = ${ability(own.points[0].relative)}, what = ${entity(named(own.points[0].relative, 'spawn_entity', 'entity_blueprint')[0])}${page(own.points[0].relative)}}`);
  if (own.gathers) parts.push('gathers = {' + own.gathers.map(gatherOrder).join(', ') + '}');
  if (own.landing) parts.push(`landing = {ability = ${ability(own.landing.twin)}, what = ${entity(own.landing.lands)}, keep = ${own.landing.keep}}`);
  if (own.pass) parts.push(`pass = {ability = ${ability(own.pass.twin)}, needs = BP_GetUpgradeBlueprint("${lua(own.pass.needs)}"), rank = ${own.pass.rank}, keep = ${own.pass.keep}, range = ${own.pass.range}}`);
  if (own.board) parts.push('board = true');
  return `\t\t{${parts.join(', ')}},`;
});
const RESOURCES = {manpower: 'RT_Manpower', munition: 'RT_Munition', fuel: 'RT_Fuel'};
for (const supply of orders.supplies ?? []) {
  assert(read(file(supply.ability)), `config/ai-usage.json supplies: no ability ${supply.ability}`);
  assert(read(supply.building) && RESOURCES[supply.resource], `config/ai-usage.json supplies: ${supply.building}, ${supply.resource}`);
}
for (const strike of [...orders.strikes, ...orders.drops]) {
  assert(read(file(strike.ability)), `config/ai-usage.json strikes: no ability ${strike.ability}`);
  assert(strike.buildings || read(strike.holds), `config/ai-usage.json strikes: ${strike.ability} on no building`);
  for (const building of strike.buildings ?? []) assert(read(building), `config/ai-usage.json strikes: no building ${building}`);
}
const on = strike => (strike.holds ? `holds = BP_GetUpgradeBlueprint("${lua(strike.holds)}")` : `buildings = {${strike.buildings.map(entity).join(', ')}}`);
const scarData = [
  ...Object.entries(orders.times).map(([name, value]) => `\t${name} = ${value},`),
  `\tsupplies = {`, ...(orders.supplies ?? []).map(supply => `\t\t{building = BP_GetEntityBlueprint("${lua(supply.building)}"), ability = ${ability(file(supply.ability))}, resource = "${RESOURCES[supply.resource]}", below = ${supply.below}, keep = ${supply.keep}},`), '\t},',
  `\tstrikes = {`, ...orders.strikes.map(strike => `\t\t{${on(strike)}, ability = ${ability(file(strike.ability))}, keep = ${strike.keep}, range = ${strike.range}${strike.aim ? `, aim = "${strike.aim}"` : ''}},`), '\t},',
  `\tdrops = {`, ...orders.drops.map(drop => `\t\t{${on(drop)}, ability = ${ability(file(drop.ability))}, brings = BP_GetSquadBlueprint("${lua(named(file(drop.ability), 'paradrop_action', 'squad_to_spawn')[0])}"), limit = ${drop.limit}, keep = ${drop.keep}},`), '\t},',
  `\tpage_mark = BP_GetUpgradeBlueprint("${SECOND_PAGE.replaceAll('\\', '/')}"),`,
  `\torders = {  -- ${entries.length} squads`, ...entries, '\t},',
  `\tplanes = {`, ...[...planes].sort().map(relative => `\t\tBP_GetEntityBlueprint("${lua(relative)}"),`), '\t},',
].join('\n') + '\n';
const DATA_MARK = '--@DATA@--\n';
const template = fs.readFileSync(path.join(lib.kit, TEMPLATE), 'latin1');
assert.equal(template.split(DATA_MARK).length, 2, `${TEMPLATE}: one ${DATA_MARK.trim()} line`);
assert(!template.includes('\r'), `${TEMPLATE}: LF line endings`);
const importLine = `import("${path.basename(MODULE)}")`;
assert(scarutil.imports(importLine), `config/scarutil.json lacks ${importLine}`);
const dataFiles = [{relative: MODULE, text: template.replace(DATA_MARK, () => scarData)}, {relative: scarutil.path, text: scarutil.build()}];

// --- Write or verify --------------------------------------------------------------------------------------------
if (write) {
  for (const {relative, candidate} of abilityFiles) {
    lib.writeSource(relative, candidate, inSource(relative) && lib.sha(lib.readSource(relative)) === previousFiles.get(relative) ? [lib.readSource(relative)] : []);
  }
  for (const {relative, text} of dataFiles) fs.writeFileSync(dataPath(relative), text, 'latin1');
}
for (const {relative, candidate} of abilityFiles) if (!inSource(relative) || !lib.readSource(relative).equals(candidate)) failures.push(`Source differs from the plan: ${relative}`);
for (const {relative, text} of dataFiles) if (!fs.existsSync(dataPath(relative)) || fs.readFileSync(dataPath(relative), 'latin1') !== text) failures.push(`${relative} differs from the plan`);
for (const relative of aiTactics.groups.keys()) {
  const raw = inSource(relative) ? lib.readSource(relative) : fs.existsSync(path.join(lib.vanilla, relative)) ? lib.readVanilla(relative) : null;
  if (!raw) failures.push(`${relative}: no such ability`);
  else if (aiTactics.apply(relative, structuredClone(lib.parse(raw).gameData))) failures.push(`${relative} lacks the AI tactics layer: rebuild the feature that writes it`);
}
if (write && !failures.length) {
  fs.writeFileSync(REPORT, JSON.stringify({ok: true, design: config.design, settings: 'config/ai-usage.json', tactics: aiTactics.groups.size, squads: entries.length, unreachable, planes: [...planes].sort(),
    files: abilityFiles.map(({relative, candidate}) => ({file: relative, sha256: lib.sha(candidate)})),
    data_files: dataFiles.map(({relative, text}) => ({file: relative, sha256: lib.sha(Buffer.from(text, 'latin1'))})),
    runtime_test: 'python scripts/run-runtime-test.py ai_orders --race <race> --win-condition zannihilate (tests/runtime/cases/ai_orders.scar); ai_usage (tests/runtime/cases/ai_usage.scar)'}, null, 2) + '\n');
}
if (failures.length) {
  console.error(failures.map(failure => `FAIL ${failure}`).join('\n'));
  process.exit(1);
}
console.log(JSON.stringify({ok: true, mode: write ? 'source written' : 'source verified', tactics: aiTactics.groups.size, stock_abilities_written: abilityFiles.length, squads: entries.length, unreachable: unreachable.length, planes: planes.size}, null, 2));
