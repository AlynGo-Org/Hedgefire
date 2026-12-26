'use strict';
// The files the game sees: what lies in the mod's data folder, and what Hedgefire.module mounts of the stock game (its data folders and archives, maps aside), read
// from the archives' tables of contents. For the checks that ask whether a name a file holds leads anywhere.
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const {kit} = require('./rgd-edit');

const GAME = path.resolve(kit, '..');
const MODULE = path.join(GAME, 'Hedgefire.module');

// A path as the game compares them: lower case, forward slashes, no "data:" drive, no doubled slashes.
const norm = name => name.replace(/^data:/i, '').replace(/[\\/]+/g, '/').replace(/^\//, '').toLowerCase();
const stem = file => file.replace(/\.[^./]+$/, '');

// The files of an SGA version 4 archive, from its table of contents only (as scripts/inspect-ui-assets.py
// reads it), so a 1 GB archive costs a few megabytes.
function archiveFiles(file) {
  const fd = fs.openSync(file, 'r');
  try {
    const header = Buffer.alloc(184);
    fs.readSync(fd, header, 0, 184, 0);
    assert(header.toString('latin1', 0, 8) === '_ARCHIVE' && header.readUInt32LE(8) === 4, `${file}: not an SGA version 4 archive`);
    const data = Buffer.alloc(header.readUInt32LE(172));
    fs.readSync(fd, data, 0, data.length, 184);
    const digest = crypto.createHash('md5').update('DFC9AF62-FC1B-4180-BC27-11CCE87D3EFF').update(data).digest();
    assert(digest.equals(header.subarray(156, 172)), `${file}: table of contents checksum mismatch`);
    const [dirs, dirCount, files, fileCount, strings] = [data.readUInt32LE(6), data.readUInt16LE(10), data.readUInt32LE(12), data.readUInt16LE(16), data.readUInt32LE(18)];
    const string = offset => data.toString('utf8', strings + offset, data.indexOf(0, strings + offset));
    const parents = new Map();
    for (let i = 0; i < dirCount; i++) {
      const at = dirs + i * 12;
      for (let j = data.readUInt16LE(at + 8); j < data.readUInt16LE(at + 10); j++) parents.set(j, string(data.readUInt32LE(at)));
    }
    return Array.from({length: fileCount}, (_, i) => norm([parents.get(i), string(data.readUInt32LE(files + i * 22))].filter(Boolean).join('/')));
  } finally {
    fs.closeSync(fd);
  }
}

const filesUnder = root => fs.existsSync(root) ? fs.readdirSync(root, {recursive: true, withFileTypes: true})
  .filter(entry => entry.isFile()).map(entry => norm(path.relative(root, path.join(entry.parentPath, entry.name)))) : [];

// A set of paths, and of the same paths without their extensions.
class Place {
  constructor(name) { this.name = name; this.paths = new Set(); this.stems = new Set(); this.sources = []; }
  add(source, files) {
    this.sources.push(source);
    for (const file of files) { this.paths.add(file); this.stems.add(stem(file)); }
  }
  // The first of `candidates` (paths, or stems when `anyExtension`) this place holds.
  find(candidates, anyExtension) { return candidates.find(c => (anyExtension ? this.stems : this.paths).has(c)); }
}

// What Hedgefire.module mounts besides the mod's own folder: folders and archives.
function mounted() {
  const folders = [], archives = [];
  let section = '';
  for (const line of fs.readFileSync(MODULE, 'latin1').split(/\r?\n/)) {
    const header = /^\[(.+)\]/.exec(line.trim());
    if (header) { section = header[1].toLowerCase(); continue; }
    const value = /^(folder(?:\.\d+)?|archive\.\d+)\s*=\s*(.+)$/i.exec(line.trim());
    if (!value || !section.startsWith('data:')) continue;
    const relative = value[2].trim();
    if (/^hedgefire\\/i.test(relative) || /\\maps\\/i.test(relative)) continue;  // the mod's own folder; maps hold no art the mod names
    (value[1].toLowerCase().startsWith('archive') ? archives : folders).push(relative);
  }
  return {folders, archives};
}

// The stock game's files as Hedgefire sees them.
function stockFiles() {
  const stock = new Place('stock'), {folders, archives} = mounted();
  for (const relative of archives) {
    const file = path.join(GAME, `${relative.replaceAll('\\', '/')}.sga`);
    if (fs.existsSync(file)) stock.add(relative, archiveFiles(file));
  }
  for (const relative of folders) stock.add(relative, filesUnder(path.join(GAME, relative.replaceAll('\\', '/'))));
  return stock;
}

module.exports = {GAME, norm, stem, archiveFiles, filesUnder, Place, stockFiles};
