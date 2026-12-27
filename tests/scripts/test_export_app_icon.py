"""Tests for export-app-icon.py. Needs Pillow: run with local\\tools\\art-venv\\Scripts\\python.exe -m unittest test-export-app-icon."""
import importlib.util
from pathlib import Path
import sys
import tempfile
import unittest

from PIL import Image

from kit import SCRIPTS

SPEC = importlib.util.spec_from_file_location('export_app_icon', SCRIPTS.joinpath('export-app-icon.py'))
export_app_icon = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = export_app_icon
SPEC.loader.exec_module(export_app_icon)


class AppIconTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='app-icon-test-')
        self.root = Path(self.temporary.name)

    def tearDown(self):
        self.temporary.cleanup()

    def master(self, name, colour, size=512):
        path = self.root / name
        Image.new('RGBA', (size, size), colour).save(path)
        return path

    def frame_colour(self, ico, size):
        with Image.open(ico) as image:
            image.size = (size, size)
            image.load()
            return image.convert('RGBA').getpixel((size // 2, size // 2))

    def test_ico_has_all_sizes(self):
        ico = self.root / 'out' / 'app.ico'
        sizes = export_app_icon.make_ico(self.master('big.png', (200, 40, 20, 255)), ico)
        self.assertEqual(sizes, [16, 24, 32, 48, 64, 128, 256])

    def test_small_master_used_for_small_sizes(self):
        ico = self.root / 'app.ico'
        export_app_icon.make_ico(self.master('big.png', (255, 0, 0, 255)), ico, small=self.master('small.png', (0, 0, 255, 255), 64))
        self.assertEqual(self.frame_colour(ico, 16), (0, 0, 255, 255))
        self.assertEqual(self.frame_colour(ico, 32), (0, 0, 255, 255))
        self.assertEqual(self.frame_colour(ico, 48), (255, 0, 0, 255))
        self.assertEqual(self.frame_colour(ico, 256), (255, 0, 0, 255))

    def test_rejects_non_square_master(self):
        path = self.root / 'wide.png'
        Image.new('RGBA', (512, 256)).save(path)
        with self.assertRaises(ValueError):
            export_app_icon.make_ico(path, self.root / 'x.ico')


if __name__ == '__main__':
    unittest.main()
