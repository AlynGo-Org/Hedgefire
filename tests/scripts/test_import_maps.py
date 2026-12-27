"""The importer of Blitzkrieg's maps, on small archives of its kind."""
from pathlib import Path
import struct
import tempfile
import unittest

import kit
import relic_chunky as chunky
import sga
from sga import Sga

maps = kit.load('import-maps')

INFO = 'HeaderInfo =\n{\n\tscenarioname = "%s",\n\tscenariodescription = "%s",\n\tmaxplayers = %d,\n\tmodname = "%s",\n}\n'
CONFIG = {'folder': 'Hedgefire/Archives/Maps', 'section': 'data:common:01', 'sources': ['Maps', 'Maps2'], 'texts': 'texts.ucs', 'modname': 'RelicCOH',
          'prefixes': ['^BK MOD TIP: *', '^EF - PvP: *'], 'titles': {}, 'left_out': {'test_map': 'a test'}}
MODULE = '[global]\r\nName = Hedgefire\r\n\r\n[data:common:01]\r\nfolder = Hedgefire\\Data\r\n\r\n[data:common:02]\r\narchive.01 = WW2\\Archives\\WW2Data\r\n'


class MapTests(unittest.TestCase):
    def test_exact_scenery_names_change_only_in_the_correct_chunk(self):
        before, after = r'ebps\winter_tree', r'ebps\tree'
        pair = chunky.pack(before) + chunky.pack(before + '_01')
        head = chunky.SIGNATURE + struct.pack('<5I', 3, 1, 36, 28, 1)
        chunks = [chunky.Chunk(b'DATA', cid, 1, bytes(8), b'', pair) for cid in (b'EBPT', b'ANIM', b'INFO', b'POSN')]
        original = chunky.write(chunky.Chunky(head, chunks))
        changed = maps.scenery(original, {'ebps/winter_tree': 'ebps/tree'})
        self.assertEqual([c.data for c in chunky.read(changed).chunks], [chunky.pack(after) + chunky.pack(before + '_01'), pair, pair, pair])
        self.assertEqual(maps.scenery(original, {}), original)
        with self.assertRaises(ValueError):
            maps.scenery(original, {'ebps/missing': 'ebps/tree'})

    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='maps-test-')
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        (self.root / 'texts.ucs').write_text('7\tEF - PvP: Vienna\r\n8\tA city\r\n', encoding='utf-16')

    def archive(self, name, files):
        folder = self.root / 'loose' / name
        for path, data in files.items():
            (folder / path).parent.mkdir(parents=True, exist_ok=True)
            (folder / path).write_bytes(data if isinstance(data, bytes) else data.encode('cp1252'))
        sga.write(self.root / f'{name}.sga', name.rsplit('/', 1)[-1], 'data', folder, sorted(files), 1)

    def town(self, name, title='Town (4)', players=4, mod='Blitzkrieg', text='', **more):
        return {f'scenarios/mp/{name}.sgb': f'the ground of {name}', f'scenarios/mp/{name}.info': INFO % (title, text, players, mod), f'scenarios/mp/{name}_mm.tga': f'the picture of {name}', **more}

    def make(self, scenario):
        entry = maps.inventory(CONFIG, self.root)[scenario]
        target = self.root / 'made.sga'
        maps.make(scenario, entry, CONFIG, self.root, target, maps.ucs(self.root / 'texts.ucs'))
        made = Sga(target)
        return entry, {path: made.read(item) for path, item in made.index.items()}

    def test_a_map_is_listed_under_the_games_name_and_with_a_plain_title(self):
        self.archive('Maps/4p_saint', self.town('4p_saint', 'BK MOD TIP: Saint-Lô (4)'))
        entry, files = self.make('4p_saint')
        self.assertEqual(entry, {'from': 'Maps/4p_saint.sga', 'title': 'Saint-Lô (4)'})
        info = files['scenarios/mp/4p_saint.info'].decode('cp1252')
        self.assertIn('modname = "RelicCOH"', info)
        self.assertIn('scenarioname = "Saint-Lô (4)"', info)
        self.assertEqual(files['scenarios/mp/4p_saint.sgb'], b'the ground of 4p_saint')

    def test_a_number_becomes_the_text_it_stands_for_and_the_players_are_named(self):
        self.archive('Maps/2p_vienna', self.town('2p_vienna', '$7', 2, 'Eastern_Front', '$8'))
        entry, files = self.make('2p_vienna')
        self.assertEqual(entry['title'], 'Vienna (2)')
        self.assertIn('scenariodescription = "A city"', files['scenarios/mp/2p_vienna.info'].decode('cp1252'))

    def test_two_maps_of_one_archive_part_and_share_what_belongs_to_neither(self):
        self.archive('Maps/both', {**self.town('6p_trun', 'Trun (6)', 6), **self.town('6p_trun_revised', 'Trun (6) *Revised*', 6), 'art/ground.dds': b'grass', 'scenarios/mp/6p_trun.sgb.bak': b'old'})
        _, files = self.make('6p_trun')
        self.assertEqual(sorted(files), ['art/ground.dds', 'scenarios/mp/6p_trun.info', 'scenarios/mp/6p_trun.sgb', 'scenarios/mp/6p_trun_mm.tga'])
        self.assertIn('scenarios/mp/6p_trun_revised_mm.tga', self.make('6p_trun_revised')[1])

    def test_of_two_copies_the_one_that_can_be_read_is_taken(self):
        self.archive('Maps/a', self.town('4p_town', 'Town (4)'))
        self.archive('Maps2/b', self.town('4p_town', 'Town (4)'))
        path = self.root / 'Maps/a.sga'
        data, entry = bytearray(path.read_bytes()), Sga(path).index['scenarios/mp/4p_town_mm.tga']
        data[Sga(path).offset + entry['offset'] + 3] ^= 0xFF
        broken = self.root / 'Maps/a.sga'
        broken.write_bytes(data)
        self.assertFalse(maps.readable(Sga(broken), entry) and entry['flags'])
        self.assertIn(maps.inventory(CONFIG, self.root)['4p_town']['from'], ('Maps2/b.sga', 'Maps/a.sga' if not entry['flags'] else 'Maps2/b.sga'))

    def test_two_maps_with_one_title_are_an_error_and_a_left_out_one_is_not_there(self):
        self.archive('Maps/a', self.town('4p_one', 'Town (4)'))
        self.archive('Maps/t', self.town('test_map', 'Test'))
        self.assertEqual(list(maps.inventory(CONFIG, self.root)), ['4p_one'])
        self.archive('Maps/b', self.town('4p_two', 'Town (4)'))
        with self.assertRaisesRegex(ValueError, 'two maps with one title: Town'):
            maps.inventory(CONFIG, self.root)

    def test_the_module_names_them_once_however_often_it_is_written(self):
        config = {**CONFIG, 'maps': {'4p_one': {}, '8p_chambois (8)': {}}}
        text = maps.module_text(MODULE, config)
        self.assertIn('folder = Hedgefire\\Data\r\narchive.01 = Hedgefire\\Archives\\Maps\\4p_one\r\narchive.02 = Hedgefire\\Archives\\Maps\\8p_chambois_8\r\n', text)
        self.assertEqual(maps.module_text(text, config), text)
        self.assertNotIn('4p_one', maps.module_text(text, {**config, 'maps': {'8p_chambois (8)': {}}}))

    def test_a_map_without_a_playable_overview_is_refused_before_packaging(self):
        files = self.town('4p_town')
        files.pop('scenarios/mp/4p_town_mm.tga')
        self.archive('Maps/a', files)
        with self.assertRaisesRegex(ValueError, '4p_town.*overview'):
            self.make('4p_town')

    def test_an_explicit_overview_source_requires_identical_ground_art(self):
        town = self.town('4p_town')
        town['scenarios/mp/4p_town.tga'] = b'ground'
        other = self.town('4p_other', 'Other')
        other['scenarios/mp/4p_other.tga'] = b'ground'
        self.archive('Maps/a', town)
        self.archive('Maps/b', other)
        config = {**CONFIG, 'maps': maps.inventory(CONFIG, self.root), 'overviews': {'4p_town': '4p_other'}}
        entry = config['maps']['4p_town']
        entry['damaged'] = ['scenarios/mp/4p_town_mm.tga']
        target = self.root / 'made.sga'
        maps.make('4p_town', entry, config, self.root, target, {})
        made = Sga(target)
        self.assertEqual(made.read(made.index['scenarios/mp/4p_town_mm.tga']), b'the picture of 4p_other')
        self.assertEqual(made.read(made.index['scenarios/mp/4p_town.sgb']), b'the ground of 4p_town')
        other['scenarios/mp/4p_other.tga'] = b'other ground'
        self.archive('Maps/b', other)
        with self.assertRaisesRegex(ValueError, 'ground'):
            maps.make('4p_town', entry, config, self.root, target, {})


if __name__ == '__main__':
    unittest.main()
