"""Read SGA v4 UI assets without loading full game archives into memory."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import struct
import zlib

KIT = Path(__file__).resolve().parents[1]
GAME = KIT.parent
OUT = KIT / 'reference' / 'ui-originals'


class Sga:
    def __init__(self, path):
        self.path = path
        with path.open('rb') as stream:
            header = stream.read(184)
            assert header[:8] == b'_ARCHIVE' and struct.unpack_from('<I', header, 8)[0] == 4
            size, self.offset = struct.unpack_from('<II', header, 172)
            self.data = stream.read(size)
        expected = header[156:172]
        actual = hashlib.md5(b'DFC9AF62-FC1B-4180-BC27-11CCE87D3EFF' + self.data).digest()
        assert actual == expected, f'Archive header checksum mismatch: {path}'
        _, _, dirs, dir_count, files, file_count, strings, _ = struct.unpack_from('<IHIHIHIH', self.data)
        def string(offset):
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
            self.entries.append({'path': full, 'offset': offset, 'compressed': compressed, 'size': size})

    def extract(self, entry):
        with self.path.open('rb') as stream:
            stream.seek(self.offset + entry['offset'])
            data = stream.read(entry['compressed'])
        if entry['compressed'] != entry['size']:
            data = zlib.decompress(data)
        assert len(data) == entry['size']
        relative = PurePosixPath(entry['path'])
        assert not relative.is_absolute() and '..' not in relative.parts
        target = OUT / self.path.stem / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        return target


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--extract', action='store_true')
    parser.add_argument('--pattern', default=r'(?i)(loading|loadscreen|splash|mainmenu|main_menu|frontend|background|title|shell)')
    args = parser.parse_args()
    results = []
    archives = ['WW2/Archives/WW2Data.sga', 'WW2/Archives/WW2Art.sga',
                'WW2/Archives/WW2ArtHigh.sga', 'Engine/Archives/Engine.sga']
    for archive in archives:
        source = Sga(GAME / archive)
        for entry in source.entries:
            if re.search(args.pattern, entry['path']):
                item = {'archive': archive, **entry}
                if args.extract:
                    item['extracted'] = str(source.extract(entry))
                results.append(item)
    (KIT / 'reports' / 'ui-asset-index.json').write_text(json.dumps(results, indent=2))
    print(json.dumps({'matched': len(results), 'paths': [item['path'] for item in results[:50]]}, indent=2))
