"""The large files outside Git: packed the same each time, fetched whole or not at all."""
import io
from pathlib import Path
import tempfile
import unittest

import kit  # noqa: F401  (puts scripts/ on the path)
import content

NAMES = ['mod/Hedgefire/Archives/Maps/town.sga', 'mod/Hedgefire/Data/scenarios/wall.sgb']


class ContentTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='content-test-')
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.here, self.there = self.root / 'here', self.root / 'there'
        for index, name in enumerate(NAMES):
            (self.here / name).parent.mkdir(parents=True, exist_ok=True)
            (self.here / name).write_bytes(bytes([index]) * 5000)
        self.asset = self.root / 'maps-1.zip'
        self.config = content.pack('maps-1', self.asset, NAMES, self.here)

    def fetch(self, data=None):
        asked = []

        def opener(url):
            asked.append(url)
            return io.BytesIO(self.asset.read_bytes() if data is None else data)
        content.fetch(self.config, content.wrong(self.config, self.there), 'https://example.invalid/maps-1.zip', self.there, self.root / 'downloads', opener)
        return asked

    def test_what_is_packed_is_fetched_and_found_right(self):
        self.assertEqual(content.wrong(self.config, self.there), NAMES)
        self.assertEqual(self.fetch(), ['https://example.invalid/maps-1.zip'])
        self.assertEqual(content.wrong(self.config, self.there), [])
        (self.there / NAMES[0]).write_bytes(b'edited')
        self.assertEqual(content.wrong(self.config, self.there), [NAMES[0]])
        self.assertEqual(self.fetch(), [])  # the asset lies here already
        self.assertEqual(content.wrong(self.config, self.there), [])

    def test_the_same_files_make_the_same_asset(self):
        again = content.pack('maps-1', self.root / 'again/maps-1.zip', NAMES, self.here)
        self.assertEqual(again, self.config)

    def test_a_broken_download_leaves_nothing_behind(self):
        with self.assertRaisesRegex(content.ContentError, 'not the one of config/content.json'):
            self.fetch(self.asset.read_bytes()[:-9])
        self.assertFalse(any(path.is_file() for path in self.there.rglob('*')))
        self.assertFalse((self.root / 'downloads/maps-1.zip').exists())


if __name__ == '__main__':
    unittest.main()
