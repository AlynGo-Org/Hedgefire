'use strict';
// The AI uses everything (docs/ai-usage.md; settings: config/ai-usage.json).
//
//   node scripts/build-ai-usage.js --write   write this build's files and the report
//   node scripts/build-ai-usage.js --check   verify the mod source
//
// Writes:
// - the stock abilities that take the AI tactics layer (scripts/lib/ai-tactics.js) and that no other build writes;
// - Data/scar/hedgefire_ai_orders.scar from scripts/templates/ai-orders.scar: per squad of the four armies, the orders
//   of `orders` it has (scripts/lib/ai-content.js reads them from the mod), and the mod's scarutil.scar;
// - reports/ai-usage-verification.json (with --write).
// It runs after the builds that write squads and abilities. --check also proves that nothing new is forgotten: every
// order of the four armies' squads that the AI is not told to use stands in `orders` or, with its reason, in `left_off`.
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
const dataPath = relative => path.join(lib.kit, 'workspace/Hedgefire', relative);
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

// --- The orders of the SCAR rule ----------------------------------------------------------------------------
const listed = new Map();  // ability file -> {kind, when}
const list = (names, entry) => names.forEach(name => {
  assert(!listed.has(file(name)), `config/ai-usage.json: ${name} is listed twice`);
  assert(!aiTactics.groups.has(file(name)), `config/ai-usage.json: ${name} has a tactic and an order`);
  listed.set(file(name), entry);
});
orders.stands.forEach((stand, index) => list(stand.abilities, {kind: 'stands', when: stand.when, index}));
for (const kind of ['pages', 'follows', 'traps', 'bursts']) list(orders[kind], {kind});
for (const group of config.left_off) list(group.abilities, {kind: 'left_off'});
// An order one unit shows at a cell of its own (config/command-cards.json) is told as the order it stands for.
const cardVariants = commandCards.variants();
const boarders = new Set(orders.boarders);

const squads = new Map();  // squad file -> {stands, pages, follows, traps, bursts}
const used = new Set();
const unknown = new Map();
const blind = new Map();
for (const race of Object.keys(RACES)) {
  const found = inventory(race);
  for (const [squad, abilities] of Object.entries(found.abilities)) {
    for (const relative of abilities) {
      const known = cardVariants.get(relative) ?? relative;
      const entry = listed.get(known);
      if (entry) used.add(known);
      if (entry && entry.kind !== 'left_off') {
        const own = squads.get(squad) ?? {};
        // A squad two armies' inventories reach (a call-in of the other army of its side) is told once.
        if (!own[entry.kind]?.some(held => held.relative === relative)) (own[entry.kind] ??= []).push({relative, ...entry});
        squads.set(squad, own);
      }
      const told = (at(read(relative), 'ability_bag.ai_tactic.priority') ?? -1) >= 0;
      if (!entry && !told && !isMark(relative) && !aiTactics.groups.has(known)) unknown.set(relative, [...(unknown.get(relative) ?? []), squad]);
      // An order with a target that no filter of its tactic finds is never given (Blitzkrieg's pinning bursts, 2026-12-22).
      const aimed = at(read(relative), 'ability_bag.activation') === 'targeted' && !aiTactics.groups.has(known)
        && !['squad', 'position', 'entity'].some(kind => at(read(relative), `ability_bag.ai_tactic.${kind}_target_filter`));
      if (told && !entry && aimed) blind.set(relative, squad);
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
  for (const kind of ['stands', 'follows', 'traps', 'bursts']) {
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
const entries = [...squads].sort(([a], [b]) => (a < b ? -1 : 1)).map(([squad, own]) => {
  const parts = [`squad = BP_GetSquadBlueprint("${lua(squad)}")`];
  if (own.stands) {
    const stands = own.stands.sort((a, b) => a.index - b.index || (a.relative < b.relative ? -1 : 1));
    parts.push(`stands = {${stands.map(stand => `{when = "${stand.when}", ability = ${ability(stand.relative)}}`).join(', ')}}`);
  }
  for (const [kind, name] of [['pages', 'page'], ['follows', 'follow'], ['traps', 'trap'], ['bursts', 'burst']]) if (own[kind]) parts.push(`${name} = {ability = ${ability(own[kind][0].relative)}}`);
  if (own.board) parts.push('board = true');
  return `\t\t{${parts.join(', ')}},`;
});
const RESOURCES = {manpower: 'RT_Manpower', munition: 'RT_Munition', fuel: 'RT_Fuel'};
for (const supply of orders.supplies ?? []) {
  assert(read(file(supply.ability)), `config/ai-usage.json supplies: no ability ${supply.ability}`);
  assert(read(supply.building) && RESOURCES[supply.resource], `config/ai-usage.json supplies: ${supply.building}, ${supply.resource}`);
}
for (const strike of orders.strikes ?? []) {
  assert(read(file(strike.ability)), `config/ai-usage.json strikes: no ability ${strike.ability}`);
  for (const building of strike.buildings) assert(read(building), `config/ai-usage.json strikes: no building ${building}`);
}
const scarData = [
  ...Object.entries(orders.times).map(([name, value]) => `\t${name} = ${value},`),
  `\tsupplies = {`, ...(orders.supplies ?? []).map(supply => `\t\t{building = BP_GetEntityBlueprint("${lua(supply.building)}"), ability = ${ability(file(supply.ability))}, resource = "${RESOURCES[supply.resource]}", below = ${supply.below}, keep = ${supply.keep}},`), '\t},',
  `\tstrikes = {`, ...(orders.strikes ?? []).map(strike => `\t\t{buildings = {${strike.buildings.map(building => `BP_GetEntityBlueprint("${lua(building)}")`).join(', ')}}, ability = ${ability(file(strike.ability))}, keep = ${strike.keep}, range = ${strike.range}},`), '\t},',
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
