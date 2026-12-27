"""The game's archives (SGA version 4) read without loading them whole: their list of files, and one file at a time."""
from __future__ import annotations

import hashlib
from pathlib import Path
import struct
import zlib

HEADER_SALT = b'DFC9AF62-FC1B-4180-BC27-11CCE87D3EFF'  # goes before the tables in the header's checksum
STORED = 0  # an entry's flags; every other value is compressed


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
