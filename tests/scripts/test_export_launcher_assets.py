"""Tests for export-launcher-assets.py. Needs Pillow: run with local\\tools\\art-venv\\Scripts\\python.exe -m unittest test-export-launcher-assets."""
import importlib.util
from pathlib import Path
import sys
import tempfile
import unittest

from PIL import Image
from PIL.PngImagePlugin import PngInfo

from kit import SCRIPTS

SPEC = importlib.util.spec_from_file_location('export_launcher_assets', SCRIPTS.joinpath('export-launcher-assets.py'))
export_launcher_assets = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = export_launcher_assets
SPEC.loader.exec_module(export_launcher_assets)


class LauncherAssetTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='launcher-assets-test-')
        self.root = Path(self.temporary.name)

    def tearDown(self):
        self.temporary.cleanup()

    def test_background_covers_the_window_at_twice_its_size(self):
        source = self.root / 'background.png'
        info = PngInfo()
        info.add_text('Source', 'image-server')
        Image.new('RGB', (2752, 1536), (90, 120, 160)).save(source, pnginfo=info)
        target = self.root / 'out' / 'background.jpg'

        size = export_launcher_assets.export_background(source, target)

        self.assertEqual(size, (2200, 1240))
        with Image.open(target) as written:
            self.assertEqual(written.format, 'JPEG')
            self.assertEqual(written.size, (2200, 1240))
            self.assertNotIn('exif', written.info)
            self.assertNotIn('Source', written.info)

    def test_background_crop_keeps_the_centre(self):
        source = self.root / 'wide.png'
        image = Image.new('RGB', (4000, 1240), (255, 0, 0))
        image.paste((0, 0, 255), (1000, 0, 3000, 1240))
        image.save(source)
        target = self.root / 'background.jpg'

        export_launcher_assets.export_background(source, target)

        with Image.open(target) as written:
            red, green, blue = written.convert('RGB').getpixel((1100, 620))
            self.assertGreater(blue, 200)
            self.assertLess(red, 60)

    def test_every_master_gives_one_background_and_an_old_one_goes(self):
        masters, assets = self.root / 'masters', self.root / 'assets'
        masters.mkdir()
        assets.mkdir()
        for name in ('american', 'panzer-elite'):
            Image.new('RGB', (1672, 941), (90, 120, 160)).save(masters / f'{name}.png')
        for old in ('background.jpg', 'background-gone.jpg', 'wordmark.png'):
            (assets / old).write_bytes(b'old')

        sizes = export_launcher_assets.export_backgrounds(masters, assets)

        self.assertEqual(sizes, {'background-american.jpg': (2200, 1240), 'background-panzer-elite.jpg': (2200, 1240)})
        self.assertEqual(sorted(path.name for path in assets.iterdir()), ['background-american.jpg', 'background-panzer-elite.jpg', 'wordmark.png'])

    def test_no_master_at_all_is_an_error(self):
        with self.assertRaises(FileNotFoundError):
            export_launcher_assets.export_backgrounds(self.root, self.root)

    def test_wordmark_is_trimmed_to_its_letters_and_scaled(self):
        source = self.root / 'wordmark.png'
        image = Image.new('RGBA', (2736, 1536), (0, 0, 0, 0))
        image.paste((200, 200, 210, 255), (161, 475, 2615, 1058))
        image.save(source)
        target = self.root / 'wordmark-out.png'

        size = export_launcher_assets.export_wordmark(source, target)

        self.assertEqual(size[0], 880)
        self.assertEqual(size[1], round(583 * 880 / 2454))
        with Image.open(target) as written:
            self.assertEqual(written.mode, 'RGBA')
            self.assertEqual(written.getchannel('A').getbbox(), (0, 0) + size)
            self.assertEqual({key for key in written.info if key not in ('dpi',)}, set())

    def test_rejects_a_wordmark_without_transparency(self):
        source = self.root / 'flat.png'
        Image.new('RGB', (100, 40), (255, 255, 255)).save(source)
        with self.assertRaises(ValueError):
            export_launcher_assets.export_wordmark(source, self.root / 'x.png')


if __name__ == '__main__':
    unittest.main()
