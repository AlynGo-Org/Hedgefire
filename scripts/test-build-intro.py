"""Tests for build-intro.py. Needs Pillow and tools/ffmpeg: run with
tools\\art-venv\\Scripts\\python.exe -m unittest test-build-intro (from scripts)."""
import importlib.util
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

SPEC = importlib.util.spec_from_file_location('build_intro', Path(__file__).with_name('build-intro.py'))
build_intro = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = build_intro
SPEC.loader.exec_module(build_intro)

if not build_intro.FFMPEG.is_file():
    raise RuntimeError(f'These tests need ffmpeg in {build_intro.FFMPEG}; see reports/ffmpeg-provenance.json.')


def ffmpeg(*args):
    subprocess.run([str(build_intro.FFMPEG), '-v', 'error', '-y', *args], check=True)


def probe(path):
    output = subprocess.run(
        [str(build_intro.FFPROBE), '-v', 'error', '-show_format', '-show_streams', '-of', 'json', str(path)],
        check=True, capture_output=True, text=True).stdout
    return json.loads(output)


class BuildIntroTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='intro-test-')
        self.root = Path(self.temporary.name)

    def tearDown(self):
        self.temporary.cleanup()

    def clip(self, name, seconds, size='1920x1080', colour='blue', metadata=()):
        path = self.root / name
        extra = [item for key, value in metadata for item in ('-metadata', f'{key}={value}')]
        ffmpeg('-f', 'lavfi', '-i', f'testsrc2=size={size}:rate=24:duration={seconds}',
               '-f', 'lavfi', '-i', f'sine=frequency=330:sample_rate=32000:duration={seconds}',
               '-vf', f'drawbox=color={colour}@0.4:t=fill', '-shortest', *extra,
               '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-c:a', 'aac', str(path))
        return path

    def test_writes_five_lua_overrides(self):
        written = build_intro.write_lua_overrides(self.root)

        self.assertEqual(sorted(path.name for path in written),
                         ['DivxIntro.lua', 'NvidiaIntro.lua', 'OptionalIntro.lua', 'RelicIntro.lua', 'ThqIntro.lua'])
        self.assertEqual((self.root / 'OptionalIntro.lua').read_text(encoding='ascii'), 'movie = "alyngame_intro.avi"\naudio = "IntroMovies/alyngame"\n')
        for stock in ('RelicIntro.lua', 'ThqIntro.lua', 'NvidiaIntro.lua', 'DivxIntro.lua'):
            self.assertEqual((self.root / stock).read_text(encoding='ascii'), 'movie = "blank.avi"\naudio = ""\n')

    def test_encodes_dxgm_fourcc_at_1280x720(self):
        target = self.root / 'out' / 'intro.avi'

        build_intro.encode_avi(self.clip('source.mp4', 2), target)

        info = probe(target)
        video = next(stream for stream in info['streams'] if stream['codec_type'] == 'video')
        audio = next(stream for stream in info['streams'] if stream['codec_type'] == 'audio')
        self.assertEqual(info['format']['format_name'], 'avi')
        self.assertEqual((video['codec_name'], video['codec_tag_string']), ('mpeg4', 'DXGM'))
        self.assertEqual((video['width'], video['height'], video['pix_fmt']), (1280, 720, 'yuv420p'))
        self.assertEqual(video['r_frame_rate'], '30000/1001')
        self.assertEqual((audio['codec_name'], int(audio['sample_rate']), audio['channels']), ('mp3', 48000, 2))

    def test_sound_definition_renames_the_stock_sound(self):
        # The engine plays an intro's sound from its own banks, not from the AVI (heard in game,
        # 2026-11-14): sound/intromovies/<name>.bsc names sound/wav/intromovies/<name>.smf.
        template = b'easb\x00head' + struct.pack('<I', 17) + b'IntroMovies\\relic' + b'\x02tail'

        definition = build_intro.sound_definition(template, 'alyngame')

        self.assertEqual(definition, b'easb\x00head' + struct.pack('<I', 20) + b'IntroMovies\\alyngame' + b'\x02tail')
        with self.assertRaises(ValueError):
            build_intro.sound_definition(b'easb without the name', 'alyngame')

    def test_writes_the_sound_as_the_stock_mp3_bank_file(self):
        target = self.root / 'sound' / 'wav' / 'intromovies' / 'alyngame.smf'

        build_intro.write_sound(self.clip('source.mp4', 2), target)

        data = target.read_bytes()
        self.assertEqual(data[:12], b'fssm' + struct.pack('<II', 1, 2))
        mp3 = self.root / 'payload.mp3'
        mp3.write_bytes(data[12:])
        audio = probe(mp3)['streams'][0]
        self.assertEqual((audio['codec_name'], int(audio['sample_rate']), audio['channels']), ('mp3', 44100, 2))
        self.assertNotIn(b'Lavf', data)

    def test_keeps_the_stock_intros_bitrate_and_keyframes(self):
        # The engine's DivX decoder corrupted a 15 Mbit/s title scene without keyframes (probe run
        # 20261114T133126Z-frontend); the stock intros run at about 4 Mbit/s.
        source = self.root / 'busy.mp4'
        ffmpeg('-f', 'lavfi', '-i', 'testsrc2=size=1280x720:rate=30:duration=4', '-f', 'lavfi', '-i', 'sine=duration=4',
               '-vf', 'noise=alls=60:allf=t+u', '-c:v', 'libx264', '-crf', '10', '-c:a', 'aac', str(source))
        target = self.root / 'busy.avi'

        build_intro.encode_avi(source, target)

        rows = subprocess.run([str(build_intro.FFPROBE), '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                               'frame=pict_type,pkt_size', '-of', 'csv=p=0', str(target)],
                              check=True, capture_output=True, text=True).stdout.split()
        sizes = [int(row.split(',')[0]) for row in rows]
        keyframes = [index for index, row in enumerate(rows) if row.endswith(',I')]
        seconds = float(probe(target)['format']['duration'])
        self.assertLessEqual(sum(sizes) * 8 / seconds, 5_200_000)
        self.assertLessEqual(max(sizes), 192 * 1024)
        self.assertLessEqual(max(b - a for a, b in zip(keyframes, keyframes[1:] + [len(sizes)])), 60)

    def test_strips_metadata(self):
        source = self.clip('tagged.mp4', 1, metadata=(('title', 'Workstation-Name-7'), ('comment', 'made on Workstation-Name-7')))
        target = self.root / 'clean.avi'

        build_intro.encode_avi(source, target)

        self.assertNotIn(b'Workstation-Name-7', target.read_bytes())
        self.assertNotIn(b'Lavf', target.read_bytes())
        self.assertEqual(probe(target)['format'].get('tags', {}), {})

    def test_blank_is_one_silent_frame(self):
        target = self.root / 'blank.avi'

        build_intro.write_blank(target)

        streams = probe(target)['streams']
        self.assertEqual([stream['codec_type'] for stream in streams], ['video'])
        self.assertEqual((streams[0]['codec_tag_string'], streams[0]['width'], streams[0]['height']), ('DXGM', 1280, 720))
        self.assertEqual(int(streams[0]['nb_frames']), 1)

    def test_loudest_moment_finds_the_boom(self):
        boom = self.root / 'boom.mp4'
        ffmpeg('-f', 'lavfi', '-i', 'color=black:size=320x180:rate=24:duration=3',
               '-f', 'lavfi', '-i', "aevalsrc='if(between(t,1.2,1.4),0.9*sin(2*PI*60*t),0.02*sin(2*PI*440*t))':s=32000:d=3",
               '-c:v', 'libx264', '-c:a', 'aac', str(boom))

        moment = build_intro.loudest_moment(boom, within=2.5)

        self.assertAlmostEqual(moment, 1.2, delta=0.1)

    def test_compose_puts_the_mark_then_the_title(self):
        mark = self.root / 'mark.png'
        Image.new('RGBA', (400, 100), (16, 185, 129, 255)).save(mark)
        wordmark = self.root / 'wordmark.png'
        Image.new('RGBA', (800, 190), (200, 200, 210, 255)).save(wordmark)
        spec = build_intro.IntroSpec(
            mark_scene=self.clip('a.mp4', 5, colour='black'), title_scene=self.clip('b.mp4', 6, colour='orange'),
            mark=mark, wordmark=wordmark, mark_seconds=2.0, title_seconds=2.5, title_at=0.5)
        target = self.root / 'master.mp4'

        build_intro.compose(spec, target)

        info = probe(target)
        video = next(stream for stream in info['streams'] if stream['codec_type'] == 'video')
        self.assertEqual((video['width'], video['height']), (1280, 720))
        self.assertAlmostEqual(float(info['format']['duration']), 4.5, delta=0.15)
        frames = self.root / 'frames'
        frames.mkdir()
        ffmpeg('-ss', '1.4', '-i', str(target), '-frames:v', '1', str(frames / 'mark.png'))
        ffmpeg('-ss', '3.6', '-i', str(target), '-frames:v', '1', str(frames / 'title.png'))
        mark_pixel = Image.open(frames / 'mark.png').convert('RGB').getpixel((640, 360))
        title_pixel = Image.open(frames / 'title.png').convert('RGB').getpixel((640, build_intro.TITLE_CENTRE_Y))
        self.assertGreater(mark_pixel[1], mark_pixel[0] + 60)  # the green mark is in the middle
        self.assertGreater(min(title_pixel), 150)  # the light wordmark is over the title scene


if __name__ == '__main__':
    unittest.main()
