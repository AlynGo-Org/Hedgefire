"""Tests for scripts/sgb.py against the stock 2p_angoville farms scenario from WW2Data.sga."""
from pathlib import Path
import importlib.util
import tempfile
import unittest
import zlib

import sgb

KIT = Path(__file__).resolve().parents[1]
ARCHIVE = KIT.parent / 'WW2' / 'Archives' / 'WW2Data.sga'
STOCK = 'scenarios/mp/classic/2p_angoville farms/2p_angoville farms.sgb'


def extract_stock(target):
    spec = importlib.util.spec_from_file_location('inspect_ui_assets', Path(__file__).with_name('inspect-ui-assets.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    archive = module.Sga(ARCHIVE)
    entry = next(e for e in archive.entries if e['path'].lower() == STOCK)
    with ARCHIVE.open('rb') as stream:
        stream.seek(archive.offset + entry['offset'])
        data = stream.read(entry['compressed'])
    if entry['compressed'] != entry['size']:
        data = zlib.decompress(data)
    target.write_bytes(data)


@unittest.skipUnless(ARCHIVE.exists(), 'stock WW2Data.sga not installed')
class StockScenarioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.path = Path(cls.folder.name) / 'stock.sgb'
        extract_stock(cls.path)
        cls.scenario = sgb.load(cls.path)

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def test_stock_entities(self):
        entities = sgb.entities(self.scenario)
        self.assertEqual(len(entities), 701)
        self.assertEqual(entities[133980].owner, 0)
        self.assertEqual(entities[133992].owner, 1)
        self.assertEqual(entities[133980].blueprint, 'ebps\\gameplay\\starting_position_2')

    def test_terrain_grid_stock(self):
        self.assertEqual(sgb.terrain_grid(self.scenario), (513, 513))

    def test_patch_roundtrip(self):
        before = self.scenario.data
        rotation = (1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0)
        patched = sgb.patch_transforms(self.scenario, {133980: ((1.0, 2.0, 3.0), rotation)})
        self.assertEqual(len(patched), len(before))
        path = Path(self.folder.name) / 'patched.sgb'
        path.write_bytes(patched)
        entity = sgb.entities(sgb.load(path))[133980]
        self.assertEqual(entity.position, (1.0, 2.0, 3.0))
        self.assertEqual(entity.rotation, rotation)
        offset = sgb.entities(self.scenario)[133980].offset
        changed = [i for i in range(len(before)) if before[i] != patched[i]]
        self.assertTrue(all(offset + 8 <= i < offset + 56 for i in changed), changed[:5])


if __name__ == '__main__':
    unittest.main()
