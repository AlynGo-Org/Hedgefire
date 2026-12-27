"""Tests for import-art.py (standard library only). Every name and value here is made up."""
import importlib.util
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest
import zlib

from kit import SCRIPTS

SPEC = importlib.util.spec_from_file_location('import_art', SCRIPTS.joinpath('import-art.py'))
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

    def test_video_sidecar_keeps_only_what_reproduces_the_clip(self):
        record = import_art.sanitize_video_sidecar(VIDEO_SIDECAR)

        self.assertEqual(record['prompts'], ['Embers rise through smoke.'])
        self.assertEqual(record['created'], '2026-11-14')
        self.assertEqual((record['model'], record['seed'], record['fps'], record['audio_gain_db']), ('ltx-2.5', 1114, 30.0, 6.9))
        for dropped in ('caller', 'file', 'references', 'bytes', 'title'):
            self.assertNotIn(dropped, record)
        self.assertNotIn('made-up-laptop', json.dumps(record))

    @unittest.skipUnless(import_art.FFMPEG.is_file(), 'needs local/tools/ffmpeg (reports/ffmpeg-provenance.json)')
    def test_import_video_remuxes_without_metadata(self):
        import subprocess
        source = self.root / 'clip.mp4'
        subprocess.run([str(import_art.FFMPEG), '-v', 'error', '-f', 'lavfi', '-i', 'testsrc2=size=320x180:rate=30:duration=1',
                        '-metadata', 'comment=made on made-up-laptop', '-c:v', 'libx264', str(source)], check=True)
        source.with_suffix('.json').write_text(json.dumps(VIDEO_SIDECAR), encoding='utf-8')
        destination = self.root / 'out' / 'scene.mp4'

        record = import_art.import_video(source, destination)

        self.assertNotIn(b'made-up-laptop', destination.read_bytes())
        self.assertNotIn(b'made-up-laptop', destination.with_suffix('.json').read_bytes())
        self.assertEqual(record['seed'], 1114)


VIDEO_SIDECAR = {
    'model': 'ltx-2.5', 'model_name': 'LTX-2.5', 'mode': 'text', 'seed': 1114, 'quality': 'high', 'aspect_ratio': '16:9',
    'fps': 30.0, 'segments': 1, 'segment_frames': [153], 'prompt_mode': 'native', 'request': 'Embers rise.',
    'shots': None, 'native_prompts': ['Embers rise through smoke.'], 'negative_prompt': None, 'audio_requested': True,
    'audio_gain_db': 6.9, 'references': {'images': ['C:/Users/someone/still.png'], 'videos': [], 'audios': []},
    'title': 'scene', 'seconds': 129.6, 'created': '2026-11-14T15:13:43', 'caller': 'cli@made-up-laptop',
    'file': 'E:/server/outputs/clip.mp4', 'width': 1920, 'height': 1088, 'frames': 153, 'duration_s': 5.1,
    'audio': True, 'bytes': 5613691,
}


if __name__ == '__main__':
    unittest.main()
