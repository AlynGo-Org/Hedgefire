"""The two programs of the game as patches: made from what a build wrote, applied to the player's own file, and refused where the file is not the game's."""
import base64
import hashlib
import json
from pathlib import Path
import random
import struct
import unittest
import zlib

import kit
from places import GAME, KIT, SOURCE
import game_patch
from game_patch import PatchError

DATA = KIT / 'tests' / 'data' / 'patches'


def program(size=4096, sections=((512, 1024), (1536, 2048))):
    """A small file with the frame of a Windows program: one that is just large enough for what game_patch reads of it, then a signature behind the last section."""
    data = bytearray(random.Random(7).randbytes(size))
    data[:2] = b'MZ'
    struct.pack_into('<I', data, 0x3C, 0x80)
    data[0x80:0x84] = b'PE\0\0'
    struct.pack_into('<HH', data, 0x84, 0x14C, len(sections))
    struct.pack_into('<H', data, 0x84 + 16, 224)
    struct.pack_into('<H', data, 0x98, 0x10B)
    for index, (start, length) in enumerate(sections):
        struct.pack_into('<II', data, 0x98 + 224 + index * 40 + 16, length, start)
    return data


class PatchTests(unittest.TestCase):
    def setUp(self):
        self.stock = program()
        self.output = bytearray(self.stock[:3584])
        self.output[600:604] = b'ours'
        self.output[2000] ^= 0xFF
        self.output[0x98 + 64:0x98 + 68] = b'\x01\x02\x03\x04'   # the header's checksum
        self.output[0x98 + 96 + 32:0x98 + 96 + 40] = bytes(8)    # the entry of the signature, which is dropped
        self.output += b'the section behind the end' * 30
        self.earlier = bytearray(self.stock)
        self.earlier[601:603] = b'an'
        self.patch = game_patch.make('Game.exe', 'Game.exe', bytes(self.stock), bytes(self.output), [bytes(self.earlier)])

    def apply(self, data, patch=None):
        return game_patch.apply(patch or self.patch, bytes(data))

    def test_the_stock_file_and_an_earlier_build_give_the_same_result(self):
        self.assertEqual(self.apply(self.stock), bytes(self.output))
        self.assertEqual(self.apply(self.earlier), bytes(self.output))

    def test_what_is_ours_already_is_left_as_it_is(self):
        self.assertEqual(self.apply(self.output), bytes(self.output))

    def test_the_patch_holds_our_bytes_and_none_of_the_games(self):
        ours = sum(len(base64.b64decode(new)) for _, new, _ in self.patch['places'])
        self.assertLess(ours, 24)
        self.assertEqual(zlib.decompress(base64.b64decode(self.patch['append'])), b'the section behind the end' * 30)
        self.assertEqual(self.patch['keep'], 3584)
        self.assertNotIn(base64.b64encode(bytes(self.stock[560:640])).decode()[4:40], json.dumps(self.patch))

    def test_a_file_that_differs_elsewhere_is_taken_and_keeps_its_own_bytes(self):
        other = bytearray(self.stock)
        other[1200] ^= 0x55                      # code we do not touch
        other[0x98 + 64] ^= 0x55                 # its own checksum
        made = self.apply(other[:3584])          # and no signature
        self.assertEqual(made[1200], other[1200])
        self.assertEqual(made[600:604], b'ours')
        self.assertEqual(len(made), len(self.output))

    def test_a_file_that_is_not_the_games_is_refused_and_named(self):
        foreign = bytearray(self.stock)
        foreign[2000] ^= 0x0F
        with self.assertRaisesRegex(PatchError, 'Game.exe.*0x7D0'):
            self.apply(foreign)
        with self.assertRaisesRegex(PatchError, 'too short'):
            self.apply(self.stock[:3000])
        with self.assertRaisesRegex(PatchError, 'format 2'):
            self.apply(self.stock, {**self.patch, 'format': 2})

    def test_a_damaged_patch_is_noticed(self):
        places = json.loads(json.dumps(self.patch['places']))
        places[-1][1] = base64.b64encode(b'\0').decode()
        with self.assertRaisesRegex(PatchError, 'damaged'):
            self.apply(self.stock, {**self.patch, 'places': places})

    def test_an_earlier_build_that_differs_elsewhere_cannot_be_promised(self):
        self.earlier[1200] ^= 1
        with self.assertRaisesRegex(ValueError, '0x4B0'):
            game_patch.make('Game.exe', 'Game.exe', bytes(self.stock), bytes(self.output), [bytes(self.earlier)])


class SharedDataTests(unittest.TestCase):
    """The same files are read by the launcher's tests (launcher/tests, GamePatchTests), so that both sides mean the same by a patch."""

    def test_both_sides_agree_on_the_same_files(self):
        patch = json.loads((DATA / 'patch.json').read_text(encoding='utf-8'))
        result = (DATA / 'result.bin').read_bytes()
        self.assertEqual(game_patch.apply(patch, (DATA / 'stock.bin').read_bytes()), result)
        self.assertEqual(game_patch.apply(patch, (DATA / 'earlier.bin').read_bytes()), result)
        with self.assertRaises(PatchError):
            game_patch.apply(patch, (DATA / 'foreign.bin').read_bytes())


class RealTests(unittest.TestCase):
    """The patches of the mod: the game's own two programs become today's builds bit for bit."""

    @unittest.skipUnless((GAME / 'WW2Mod.dll').is_file(), 'the game is not installed')
    def test_the_games_own_files_become_our_builds(self):
        for name, base in (('RelicCOH', next(file for file in (GAME / 'RelicCOH.exe.original', GAME / 'RelicCOH.exe') if file.is_file())), ('HedgefireMod', GAME / 'WW2Mod.dll')):
            with self.subTest(name):
                patch = json.loads((SOURCE / 'patches' / f'{name}.json').read_text(encoding='utf-8'))
                stock = base.read_bytes()
                self.assertIn(hashlib.sha256(stock).hexdigest(), patch['known_bases'])
                self.assertEqual(hashlib.sha256(game_patch.apply(patch, stock)).hexdigest(), patch['result_sha256'])

    def test_no_place_holds_more_than_our_own_change(self):
        for file in (SOURCE / 'patches').glob('*.json'):
            patch = json.loads(file.read_text(encoding='utf-8'))
            self.assertLess(sum(len(base64.b64decode(new)) for _, new, _ in patch['places']), 8000, file.name)


def write_shared():
    """python test_game_patch.py --write-shared: makes the files both sides read."""
    case = PatchTests()
    case.setUp()
    foreign = bytearray(case.stock)
    foreign[2000] ^= 0x0F
    DATA.mkdir(parents=True, exist_ok=True)
    for name, data in (('stock.bin', case.stock), ('earlier.bin', case.earlier), ('foreign.bin', foreign), ('result.bin', case.output)):
        (DATA / name).write_bytes(bytes(data))
    game_patch.write(DATA / 'patch.json', case.patch)


if __name__ == '__main__':
    import sys
    write_shared() if '--write-shared' in sys.argv else unittest.main()
