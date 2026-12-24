'use strict';
// The AI functions attribute files name, and the AI scripts that define them (docs/blitzkrieg-architecture.md,
// "Copying from Blitzkrieg", rule 12): shared by scripts/build-blitzkrieg-ai.js, which copies Blitzkrieg's,
// and scripts/check-blitzkrieg-references.js, which refuses a name no AI script of the mod or the stock game
// defines. A squad or ability names its AI tactic demand and its target and tactic filters by whole strings;
// the AI calls them by name, and one it lacks stops that AI player's scripts ("Fatal AI Error").
const fs = require('node:fs');
const path = require('node:path');
const lib = require('./rgd-edit');

// AITacticDemand_: the demand of a player's own ability; Blitzkrieg names one on a soldier's order too (the HQ glider's, which stopped the British AI on 2026-12-24).
const AI_NAME = /^((?:AI)?TacticDemand|TacticFilter|EntityTargetFilter|SquadTargetFilter|PositionTargetFilter|AbilityFilter)_[A-Za-z0-9_]+$/;
const GAME = path.resolve(lib.kit, '..');
const STOCK_ARCHIVE = 'WW2/Archives/WW2Data.sga';
const OWN_AI = path.join(lib.kit, 'workspace/Hedgefire/Data/ai');

// Every AI function name the attribute files under `root` hold, with the files (relative) that name it.
function namesIn(root) {
  const names = new Map();
  const walk = dir => fs.readdirSync(dir, {withFileTypes: true})
    .flatMap(entry => entry.isDirectory() ? walk(path.join(dir, entry.name)) : entry.name.endsWith('.rgd') ? [path.join(dir, entry.name)] : []);
  for (const file of walk(root)) {
    const relative = path.relative(root, file).replaceAll('\\', '/');
    (function scan(table) {
      for (const entry of table.entries ?? []) {
        if (entry.value?.entries) scan(entry.value);
        else if (typeof entry.value === 'string' && AI_NAME.test(entry.value)) {
          names.set(entry.value, [...new Set([...(names.get(entry.value) ?? []), relative])]);
        }
      }
    })(lib.parse(fs.readFileSync(file)).gameData);
  }
  return names;
}

// The texts of the ai/*.ai scripts of `archives` (paths under the game folder; the first that holds a
// path wins), by lower-case path.
function archiveScripts(archives) {
  const {SgaArchive} = require(path.join(lib.kit, 'tools/rgd-suite/bundled/rgd-tools/dist/sga'));
  const texts = new Map();
  for (const relative of archives) {
    const archive = new SgaArchive(path.join(GAME, relative));
    for (const file of archive.listFiles()) {
      const name = file.path.replaceAll('\\', '/').toLowerCase();
      if (/^data\/ai\/.*\.ai$/.test(name) && !texts.has(name)) texts.set(name, archive.extractFile(file.path).toString('latin1'));
    }
  }
  return texts;
}
// The mod's own AI scripts (Data/ai), but `except`, by path.
const ownScripts = (except = null) => new Map(fs.readdirSync(OWN_AI).filter(name => name.endsWith('.ai') && path.join(OWN_AI, name) !== except)
  .map(name => [`data/ai/${name}`, fs.readFileSync(path.join(OWN_AI, name), 'latin1')]));

// The functions a set of scripts defines: name -> {file, text}.
function functionsOf(texts) {
  const found = new Map();
  for (const [file, text] of texts) {
    for (const match of text.matchAll(/^function\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(/gm)) if (!found.has(match[1])) found.set(match[1], {file, text});
  }
  return found;
}

module.exports = {AI_NAME, GAME, STOCK_ARCHIVE, OWN_AI, namesIn, archiveScripts, ownScripts, functionsOf};
