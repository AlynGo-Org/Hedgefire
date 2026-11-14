"""Tests for import-art.py (standard library only). Every name and value here is made up."""
import importlib.util
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest
import zlib

SPEC = importlib.util.spec_from_file_location('import_art', Path(__file__).with_name('import-art.py'))
import_art = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = import_art
SPEC.loader.exec_module(import_art)


def chunk(kind: bytes, data: bytes) -> bytes:
    return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))


def png(*extra: bytes) -> bytes:
    header = chunk(b'IHDR', struct.pack('>IIBBBBB', 1, 1, 8, 6, 0, 0, 0))
    pixels = chunk(b'IDAT', zlib.compress(b'\x00\x10\x20\x30\x40'))
    return b'\x89PNG\r\n\x1a\n' + header + b''.join(extra) + pixels + chunk(b'IEND', b'')


SIDECAR = {
    'model': 'qwen-image-2.1', 'model_name': 'Qwen Image', 'seed': 7, 'width': 1024, 'height': 576,
    'aspect_ratio': '16:9', 'quality': 'high', 'native_prompt': 'A hedgerow at dusk.', 'request': 'hedgerow',
    'negative_prompt': '', 'transparent': False, 'created': '2026-11-14T10:00:00', 'caller': 'cli@made-up-laptop',
    'file': 'C:/Users/someone/Pictures/out.png', 'references': ['C:/Users/someone/ref.png'], 'effort': {'mode': 'high'},
}


class ImportArtTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='import-art-test-')
        self.root = Path(self.temporary.name)

    def tearDown(self):
        self.temporary.cleanup()

    def test_strips_text_chunks_and_keeps_pixels(self):
        text = chunk(b'tEXt', b'aie\x00{"caller": "cli@made-up-laptop"}')
        itext = chunk(b'iTXt', b'Comment\x00\x00\x00\x00\x00made-up-laptop')
        gamma = chunk(b'gAMA', struct.pack('>I', 45455))
        source = png(text, gamma, itext)
        result = import_art.strip_png_text(source)
        self.assertNotIn(b'made-up-laptop', result)
        self.assertIn(gamma, result)
        self.assertEqual(result, png(gamma))

    def test_rejects_non_png(self):
        with self.assertRaises(ValueError):
            import_art.strip_png_text(b'GIF89a not a png')

    def test_sidecar_keeps_only_allowed_keys(self):
        clean = import_art.sanitize_sidecar(SIDECAR)
        self.assertEqual(set(clean), {'prompt', 'negative_prompt', 'model', 'seed', 'aspect_ratio', 'quality',
                                      'width', 'height', 'transparent', 'created'})
        self.assertEqual(clean['prompt'], 'A hedgerow at dusk.')
        self.assertEqual(clean['created'], '2026-11-14')
        self.assertNotIn('made-up-laptop', json.dumps(clean))

    def test_import_image_writes_clean_png_and_sidecar(self):
        source = self.root / 'in' / 'shot.png'
        source.parent.mkdir()
        source.write_bytes(png(chunk(b'tEXt', b'aie\x00made-up-laptop')))
        source.with_suffix('.json').write_text(json.dumps(SIDECAR), encoding='utf-8')
        destination = self.root / 'out' / 'loading-a.png'
        record = import_art.import_image(source, destination)
        self.assertEqual(destination.read_bytes(), png())
        self.assertEqual(json.loads(destination.with_suffix('.json').read_text(encoding='utf-8')), record)
        self.assertEqual(record['seed'], 7)

    def test_import_image_without_sidecar_writes_none(self):
        source = self.root / 'plain.png'
        source.write_bytes(png())
        destination = self.root / 'out' / 'plain.png'
        self.assertEqual(import_art.import_image(source, destination), {})
        self.assertFalse(destination.with_suffix('.json').exists())


if __name__ == '__main__':
    unittest.main()
