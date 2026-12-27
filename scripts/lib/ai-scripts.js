'use strict';
// Hedgefire's copies of stock AI scripts (ai/*.ai in the game's data archive), each the stock file with
// the edits of config/ai-scripts.json, as Blitzkrieg ships its own changed AI scripts (BKData.sga). The
// mod's Data folder is read before the archive, so a copy replaces the stock file. Every build that owns
// an AI module writes these same texts, so each file has one source.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const lib = require('./rgd-edit');

const config = JSON.parse(fs.readFileSync(path.join(lib.kit, 'config/ai-scripts.json'), 'utf8'));

// The stock text of `file` (an entry of config.files), from the game's data archive.
function stock(file) {
  const {SgaArchive} = require(path.join(lib.places.tools, 'rgd-suite/bundled/rgd-tools/dist/sga'));
  return new SgaArchive(path.resolve(lib.places.game, config.stock_archive)).extractFile(file.stock_path).toString('latin1');
}

// `text` with one edit, its lines ending in `eol`: `lines` inserted after the whole line `after`, or
// `with` in place of the whole lines `replace`. What an edit names must occur exactly once.
function applyEdit(text, edit, eol, name) {
  const block = lines => lines.map(line => line + eol).join('');
  const find = (wanted, what) => {
    const at = text.indexOf(wanted);
    assert(at >= 0 && text.indexOf(wanted, at + 1) < 0, `${name}: ${what} must occur exactly once`);
    return at;
  };
  if (edit.after !== undefined) {
    const anchor = eol + edit.after + eol;
    const at = find(anchor, `the line ${JSON.stringify(edit.after)}`);
    return text.slice(0, at + anchor.length) + block(edit.lines) + text.slice(at + anchor.length);
  }
  const old = eol + block(edit.replace);
  const at = find(old, `the lines from ${JSON.stringify(edit.replace[0])}`);
  return text.slice(0, at + eol.length) + block(edit.with) + text.slice(at + old.length);
}

// The mod's copies, as [{relative, text}].
function build() {
  return config.files.map(file => {
    const original = stock(file);
    const eol = original.includes('\r\n') ? '\r\n' : '\n';
    return {relative: file.path, text: file.edits.reduce((text, edit) => applyEdit(text, edit, eol, file.path), original)};
  });
}

// True when an edit inserts the line `line`.
const imports = line => config.files.some(file => file.edits.some(edit => (edit.lines ?? []).includes(line)));

module.exports = {config, stock, applyEdit, build, imports};
