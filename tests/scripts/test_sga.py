"""Archives written by sga.py: read back whole, the same tables as the game's own Archive.exe makes, and the same bytes every time."""
import os
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest
import zlib

import kit  # noqa: F401  (puts scripts/ on the path)
from places import GAME
import sga
from sga import Sga

PACKER = GAME / 'Archive.exe'
TIME = 1767225600
FILES = {
    'art/ui/icon.rgt': bytes(range(256)) * 4,
    'art/b.txt': b'b' * 300,
    'art/ui/a/z.bin': bytes(zlib.crc32(bytes([i % 251, i // 251])) & 0xFF for i in range(500)),
    'art/A.txt': b'A' * 40,
    'scar/one.scar': b'x',
    'scar/Two.SCAR': b'function Two() end\r\n' * 9,
    'empty.txt': b'',
    'zoo.txt': b'zoo',
}


def tables(path):
    """What an archive's tables say, without the places and packed sizes, which depend on the packer's compression."""
    data = path.read_bytes()
    size, _, platform = struct.unpack_from('<III', data, 172)
    head = data[184:184 + size]
    _, drives, folders, folder_count, files, file_count, strings, _ = struct.unpack_from('<IHIHIHIH', head)

    def string(offset):
        return head[strings + offset:head.index(0, strings + offset)].decode()
    return {
        'name': data[28:156].decode('utf-16-le').rstrip('\0'), 'platform': platform, 'drives': [struct.unpack_from('<64s64s5H', head, 24)] * drives,
        'folders': [(string(name), files_from, files_to) for name, _, _, files_from, files_to in (struct.unpack_from('<IHHHH', head, folders + i * 12) for i in range(folder_count))],
        'files': [(string(name), size, time) for name, _, _, size, time, _ in (struct.unpack_from('<IIIIIH', head, files + i * 22) for i in range(file_count))],
    }


class WriteTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='sga-test-')
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        for name, data in FILES.items():
            path = self.root / 'Data' / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)

    def write(self, name='try', files=None):
        target = self.root / f'{name}.sga'
        sga.write(target, name, 'data', self.root / 'Data', sorted(FILES) if files is None else files, TIME)
        return target

    def test_every_file_is_read_back_and_nothing_else_is_there(self):
        made = Sga(self.write())
        self.assertEqual({path: made.read(entry) for path, entry in made.index.items()}, {name.lower(): data for name, data in FILES.items()})
        self.assertEqual({entry['path'] for entry in made.entries}, {name.lower() for name in FILES})  # the game looks names up in lower case

    def test_the_sums_and_the_note_before_each_file_are_right(self):
        path = self.write()
        data = path.read_bytes()
        size, start = struct.unpack_from('<II', data, 172)
        self.assertEqual(data[12:28], sga.digest(sga.CONTENT_SALT, data[184:]))
        self.assertEqual(data[156:172], sga.digest(sga.HEADER_SALT, data[184:184 + size]))
        for entry in Sga(path).entries:
            at = start + entry['offset']
            self.assertEqual(data[at - 260:at - 4].rstrip(b'\0').decode(), entry['path'].rsplit('/', 1)[-1])
            self.assertEqual(struct.unpack('<I', data[at - 4:at])[0], zlib.crc32(FILES[next(name for name in FILES if name.lower() == entry['path'])]))

    def test_a_file_that_does_not_shrink_is_stored_as_it_is(self):
        flags = {entry['path']: (entry['flags'], entry['compressed']) for entry in Sga(self.write()).entries}
        self.assertEqual(flags['art/ui/a/z.bin'], (sga.STORED, 500))
        self.assertEqual(flags['art/b.txt'][0], sga.COMPRESSED)

    def test_the_same_files_make_the_same_bytes(self):
        first = self.write().read_bytes()
        os.utime(self.root / 'Data/zoo.txt')
        self.assertEqual(self.write().read_bytes(), first)

    def test_what_the_format_cannot_hold_is_refused(self):
        for files, words in ((['a.txt', 'A.TXT'], 'twice'), ([f'{n}.txt' for n in range(65_536)], '65,535'), ([f"{'n' * 256}.txt"], '255'), (['é.txt'], 'ASCII'), ([], 'no files')):
            with self.subTest(words), self.assertRaisesRegex(ValueError, words):
                self.write(files=files)
        self.assertFalse((self.root / 'try.sga').exists())

    @unittest.skipUnless(PACKER.is_file(), "the game's Archive.exe is not installed")
    def test_the_tables_are_those_of_the_games_own_tool(self):
        listing = self.root / 'files.txt'
        listing.write_text('\r\n'.join(['Archive name="try"', 'TOCStart name="data" alias="data" path="" relativeroot="Data"', 'FileSettingsStart defcompression="1"', 'FileSettingsEnd',
                                        *(name.replace('/', '\\') for name in sorted(FILES)), 'TOCEnd']) + '\r\n', encoding='ascii', newline='')
        for path in (self.root / 'Data').rglob('*'):
            os.utime(path, (TIME, TIME))
        subprocess.run([str(PACKER), '-a', str(self.root / 'game.sga'), '-c', str(listing), '-r', str(self.root)], check=True, capture_output=True)
        self.assertEqual(tables(self.write()), tables(self.root / 'game.sga'))


if __name__ == '__main__':
    unittest.main()
