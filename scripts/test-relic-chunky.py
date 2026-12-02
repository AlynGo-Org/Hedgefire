"""Tests for scripts/relic_chunky.py against the stock weapon models in WW2ArtHigh.sga.

    cd scripts; python -m unittest test-relic-chunky
"""
from pathlib import Path
import runpy
import unittest
import zlib

import relic_chunky as rc

KIT = Path(__file__).resolve().parents[1]
ARCHIVE = KIT.parent / 'WW2' / 'Archives' / 'WW2ArtHigh.sga'
WEAPONS = 'art/models/races/{}/soldiers/weapons/{}'


def stock_files(pattern):
    sga = runpy.run_path(str(KIT / 'scripts/inspect-ui-assets.py'))['Sga'](ARCHIVE)
    out = {}
    with ARCHIVE.open('rb') as stream:
        for entry in sga.entries:
            path = entry['path'].replace('\\', '/').lower()
            if pattern(path):
                stream.seek(sga.offset + entry['offset'])
                data = stream.read(entry['compressed'])
                out[path] = zlib.decompress(data) if entry['compressed'] != entry['size'] else data
    return out


@unittest.skipUnless(ARCHIVE.exists(), 'stock WW2ArtHigh.sga not installed')
class StockModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = stock_files(lambda path: '/soldiers/weapons/' in path and path.endswith(('.rgo', '.rgm'))
                                or path in ('art/models/races/common/base/basemotion.rgo',
                                            'art/models/races/common/weapons/heavy_machine_guns_sync.rgo'))

    def test_every_stock_weapon_model_writes_back_byte_for_byte(self):
        self.assertGreater(len(self.files), 90)
        for path, data in self.files.items():
            with self.subTest(path=path):
                self.assertEqual(rc.write(rc.read(data)), data)

    def test_every_condition_kind_writes_back(self):
        seen = set()
        for path, data in self.files.items():
            if not path.endswith('.rgo'):
                continue
            for chunk, _ in rc.walk(rc.read(data).chunks):
                if chunk.cid == b'CNBP' and len(chunk.data) > 4:
                    conditions, rest = rc.read_conditions(chunk.data)
                    seen.update(c.kind for c in conditions)
                    self.assertEqual(rc.write_conditions(conditions, rest), chunk.data, path)
        self.assertEqual(seen, {1, 2, 3, 4})

    def test_variables_and_selectors_write_back(self):
        data = self.files[WEAPONS.format('axis', 'mg42_heavy_tripod.rgo')]
        chunky = rc.read(data)
        for chunk, _ in rc.walk(chunky.chunks):
            if chunk.cid == b'DTBP':
                events, variables, rest = rc.read_variables(chunk.data)
                self.assertEqual(events, ['death', 'nis_overheat_00'])
                self.assertIn(rc.Variable('_hmg_show_mesh', ['off', 'on'], 'off'), variables)
                self.assertEqual(rc.write_variables(events, variables, rest), chunk.data)
            if chunk.cid == b'MSD ' and chunk.version == 2:
                self.assertEqual(rc.write_selector(*rc.read_selector(chunk.data)), chunk.data)

    def test_what_shows_a_model(self):
        shows = lambda race, name: rc.shown_by(rc.read(self.files[WEAPONS.format(race, name)]))
        self.assertIn('boys_at_rifle_visible', shows('commonwealth', 'boys_at_rifle.rgo'))  # "!= off"
        self.assertIn('leeenfield_visible', shows('commonwealth', 'lee_enfield_mk1.rgo'))
        self.assertEqual(shows('axis', 'g43 sniper rifle.rgo'), {'g43_visible'})
        self.assertEqual(shows('allies', 'flamethrower.rgo'), shows('axis', 'flamethrower.rgo'))
        sync = shows('axis', 'mg42_heavy_tripod_sync.rgo')
        self.assertEqual(sync, {'_carried_hmg_show_mesh', 'mg42_tripod_visible'})

    def test_a_selector_with_its_conditions(self):
        chunky = rc.read(self.files[WEAPONS.format('axis', 'mg42_heavy_tripod_sync.rgo')])
        gun = rc.selectors(chunky)[0]
        self.assertEqual(gun.name, 'carried_hmg_gun_mesh')
        self.assertIn('carried_ax_mg42', gun.meshes)
        self.assertEqual([str(c) for c in gun.conditions],
                         ['_carried_hmg_show_mesh == on', 'heavymachinegun_state != invisible', 'mg42_tripod_visible == on'])


class FormatTests(unittest.TestCase):
    def test_not_a_chunky_file(self):
        with self.assertRaises(ValueError):
            rc.read(b'RIFF' + bytes(60))

    def test_a_chunk_past_its_parent(self):
        header = rc.SIGNATURE + (3).to_bytes(4, 'little') + (1).to_bytes(4, 'little') + (36).to_bytes(4, 'little') \
            + (28).to_bytes(4, 'little') + (1).to_bytes(4, 'little')
        chunk = b'DATAXXXX' + (1).to_bytes(4, 'little') + (99).to_bytes(4, 'little') + bytes(12)
        with self.assertRaises(ValueError):
            rc.read(header + chunk)

    def test_conditions_round_trip(self):
        conditions = [rc.Condition(2, False, 'a_visible', 'on'), rc.Condition(1, True, 'death', None),
                      rc.Condition(4, False, 'pivot_angle', bytes(range(8)))]
        body = rc.write_conditions(conditions, bytes(12))
        self.assertEqual(rc.read_conditions(body), (conditions, bytes(12)))

    def test_an_unknown_condition_kind(self):
        with self.assertRaises(ValueError):
            rc.read_conditions((1).to_bytes(4, 'little') + (9).to_bytes(4, 'little') + b'\0' + (1).to_bytes(4, 'little') + b'x')


if __name__ == '__main__':
    unittest.main()
