"""The game's archives (SGA version 4): read without loading them whole, and written as the game's own Archive.exe writes them."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import hashlib
import os
from pathlib import Path
import struct
import zlib

HEADER_SALT = b'DFC9AF62-FC1B-4180-BC27-11CCE87D3EFF'  # goes before the tables in the header's checksum
CONTENT_SALT = b'E01519D6-2DB7-4640-AF54-0A23319C56C3'  # goes before everything behind the header in the other one
STORED, COMPRESSED = 0, 0x100  # an entry's flags; every other value than STORED is compressed
HEADER = struct.Struct('<8sI16s128s16sIII')  # magic, version, checksum of the content, name, checksum of the tables, their size, where the data begins, platform
TABLES = struct.Struct('<IHIHIHIH')          # where the drives, folders, files and names begin in the tables, and how many there are
DRIVE = struct.Struct('<64s64s5H')           # alias, name, folders from and to, files from and to, root folder
FOLDER = struct.Struct('<IHHHH')             # name, folders from and to, files from and to
FILE = struct.Struct('<IIIIIH')              # name, place, packed size, size, time, flags
NOTE = struct.Struct('<256sI')               # before each file's data: its name and the CRC-32 of its content


class Sga:
    """An archive. `entries`: each file's path under the archive's root, with '/', its place and its sizes; `index`: the same by lower-case path."""

    def __init__(self, path: Path):
        self.path = path
        with path.open('rb') as stream:
            header = stream.read(184)
            assert header[:8] == b'_ARCHIVE' and struct.unpack_from('<I', header, 8)[0] == 4, f'Not an SGA archive of version 4: {path}'
            size, self.offset = struct.unpack_from('<II', header, 172)
            self.data = stream.read(size)
        assert hashlib.md5(HEADER_SALT + self.data).digest() == header[156:172], f'Archive header checksum mismatch: {path}'
        _, _, dirs, dir_count, files, file_count, strings, _ = struct.unpack_from('<IHIHIHIH', self.data)

        def string(offset: int) -> str:
            start = strings + offset
            return self.data[start:self.data.index(0, start)].decode('utf-8')

        parents = {}
        for i in range(dir_count):
            name, _, _, first, last = struct.unpack_from('<IHHHH', self.data, dirs + i * 12)
            for j in range(first, last):
                parents[j] = string(name)
        self.entries = []
        for i in range(file_count):
            name, offset, compressed, size, _, flags = struct.unpack_from('<IIIIIH', self.data, files + i * 22)
            full = '/'.join(filter(None, [parents.get(i, '').replace('\\', '/'), string(name)]))
            self.entries.append({'path': full, 'offset': offset, 'compressed': compressed, 'size': size, 'flags': flags})
        self.index = {entry['path'].lower(): entry for entry in self.entries}

    def read(self, entry: dict) -> bytes:
        with self.path.open('rb') as stream:
            stream.seek(self.offset + entry['offset'])
            data = stream.read(entry['compressed'])
        if entry['flags'] != STORED:
            data = zlib.decompress(data)
        assert len(data) == entry['size'], f"{self.path.name}: {entry['path']} has {len(data)} bytes, not {entry['size']}"
        return data


def digest(salt: bytes, data: bytes) -> bytes:
    return hashlib.md5(salt + data).digest()


def write(target: Path, name: str, alias: str, root: Path, files: list[str], modified: int) -> None:
    """An archive of `files` (relative to `root`, with '/') at `target`. `name` is written into its header, `alias` is what the engine calls the root (data or
    attrib), `modified` is every file's time. The tables are those of the game's Archive.exe: names in lower case, a folder's children side by side, the files folder
    by folder from the root down; the data lies in the order of `files`. The same files give the same bytes."""
    names = [file.lower() for file in files]
    if not files:
        raise ValueError(f'{name}: no files')
    if len(files) > 0xFFFF:
        raise ValueError(f'{name}: {len(files)} files, and an archive holds 65,535')
    if len(set(names)) != len(names):
        raise ValueError(f'{name}: a file is named twice: ' + next(one for one in names if names.count(one) > 1))
    for one in names:
        if not one.isascii():
            raise ValueError(f'{name}: {one} is not an ASCII name')
        if any(len(part) > 255 for part in one.split('/')):
            raise ValueError(f'{name}: {one} has a name of more than 255 letters')

    # Folders: the root, then the children of each folder side by side, in the order the folders themselves stand.
    children: dict[str, set[str]] = {'': set()}
    for one in names:
        parts = one.split('/')[:-1]
        for depth in range(len(parts)):
            parent, folder = '/'.join(parts[:depth]), '/'.join(parts[:depth + 1])
            children.setdefault(parent, set()).add(folder)
            children.setdefault(folder, set())
    folders, below = [''], {}
    for folder in folders:
        below[folder] = (len(folders), len(folders) + len(children[folder]))
        folders += sorted(children[folder])
    # Files: folder by folder from the root down, by name.
    inside: dict[str, list[str]] = {}
    for one in names:
        inside.setdefault(one.rpartition('/')[0], []).append(one)
    order, span, stack = [], {}, ['']
    while stack:
        folder = stack.pop()
        own = sorted(inside.get(folder, []))
        span[folder] = (len(order), len(order) + len(own))
        order += own
        stack += sorted(children[folder], reverse=True)

    strings, at = bytearray(), {}
    for key, text in [*((('folder', folder), folder.replace('/', '\\')) for folder in folders), *((('file', one), one.rpartition('/')[2]) for one in order)]:
        at[key] = len(strings)
        strings += text.encode('ascii') + b'\0'
    folder_table = TABLES.size + DRIVE.size
    file_table = folder_table + len(folders) * FOLDER.size
    string_table = file_table + len(order) * FILE.size
    size = string_table + len(strings)

    def pack(file: str) -> tuple[bytes, int, int, int]:
        data = (root / file).read_bytes()
        packed = zlib.compress(data, 9)
        return (packed, COMPRESSED, len(data), zlib.crc32(data)) if len(packed) < len(data) or not data else (data, STORED, len(data), zlib.crc32(data))

    target.parent.mkdir(parents=True, exist_ok=True)
    placed, place, workers = {}, 0, max(2, os.cpu_count() or 2)
    with target.open('w+b') as stream, ThreadPoolExecutor(workers) as pool:
        stream.write(bytes(HEADER.size + size))
        for start in range(0, len(files), workers * 8):  # a few at a time: an archive's files need not all be in memory at once
            part = range(start, min(start + workers * 8, len(files)))
            for index, (data, flags, length, crc) in zip(part, pool.map(pack, (files[i] for i in part)), strict=True):
                stream.write(NOTE.pack(names[index].rpartition('/')[2].encode('ascii'), crc))
                stream.write(data)
                placed[names[index]] = (place + NOTE.size, len(data), length, flags)
                place += NOTE.size + len(data)
        tables = bytearray(TABLES.pack(TABLES.size, 1, folder_table, len(folders), file_table, len(order), string_table, len(folders) + len(order)))
        tables += DRIVE.pack(alias.encode('ascii'), alias.encode('ascii'), 0, len(folders), 0, len(order), 0)
        for folder in folders:
            tables += FOLDER.pack(at['folder', folder], *below[folder], *span[folder])
        for one in order:
            where, packed, length, flags = placed[one]
            tables += FILE.pack(at['file', one], where, packed, length, modified, flags)
        tables += strings
        content = hashlib.md5(CONTENT_SALT + tables)
        stream.seek(HEADER.size + size)
        while block := stream.read(8 << 20):
            content.update(block)
        stream.seek(0)
        stream.write(HEADER.pack(b'_ARCHIVE', 4, content.digest(), name.encode('utf-16-le'), digest(HEADER_SALT, bytes(tables)), size, HEADER.size + size, 1))
        stream.write(tables)
