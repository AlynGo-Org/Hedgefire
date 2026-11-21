"""Build Hedgefire's start-up intro (docs/hedgefire-design.md, section 8).

A traced route leads from a wartime survey map to the same road in Normandy.
The game plays the film as its optional intro, and the four stock intros
play a one-frame blank clip. Needs Pillow and tools/ffmpeg:

    tools\\art-venv\\Scripts\\python.exe scripts\\build-intro.py mark
    tools\\art-venv\\Scripts\\python.exe scripts\\build-intro.py build

`mark` combines the AlynGame emblem and lettering in design/hedgefire/alyngame/ into
alyngame-mark.png and alyngame-mark-frame.png.
`build` reads design/hedgefire/intro/intro.json and writes workspace/Hedgefire/Movies/:
alyngame_intro.avi (1280x720 MPEG-4 ASP with FourCC DXGM and MP3, as the stock intros; no
metadata), blank.avi and the five *Intro.lua overrides.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile

from PIL import Image

import map_intro

KIT = Path(__file__).resolve().parents[1]
FFMPEG = KIT / 'tools' / 'ffmpeg' / 'ffmpeg.exe'
FFPROBE = KIT / 'tools' / 'ffmpeg' / 'ffprobe.exe'
DESIGN = KIT / 'design' / 'hedgefire'
INTRO_SPEC = DESIGN / 'intro' / 'intro.json'
MOVIES = KIT / 'workspace' / 'Hedgefire' / 'Movies'

SOUND_DATA = KIT / 'workspace' / 'Hedgefire' / 'Data' / 'sound'
# The stock Relic intro's sound definition: extracted from the installed game's
# Engine\Archives\Engine.sga into the git-ignored reference/ folder the first time it is needed.
ENGINE_ARCHIVE = KIT.parent / 'Engine' / 'Archives' / 'Engine.sga'
SOUND_TEMPLATE_ENTRY = 'sound/intromovies/relic.bsc'
SOUND_TEMPLATE = KIT / 'reference' / 'Engine' / 'sound' / 'intromovies' / 'relic.bsc'

SIZE = map_intro.SIZE
FPS = map_intro.FPS
INTRO_FILE = 'alyngame_intro.avi'
BLANK_FILE = 'blank.avi'
SOUND_NAME = 'alyngame'
STOCK_INTROS = ('RelicIntro.lua', 'ThqIntro.lua', 'NvidiaIntro.lua', 'DivxIntro.lua')

BRAND_BACKGROUND = (27, 24, 18)
COVER = f'scale={SIZE[0]}:{SIZE[1]}:force_original_aspect_ratio=increase,crop={SIZE[0]}:{SIZE[1]},setsar=1'
CLEAN = ['-map_metadata', '-1', '-fflags', '+bitexact', '-flags:v', '+bitexact', '-flags:a', '+bitexact']


def load_spec(path: Path) -> map_intro.Film:
    data = json.loads(path.read_text(encoding='utf-8'))
    folder = path.parent
    return map_intro.Film(
        map_plate=(folder / data['map_plate']).resolve(),
        field_plate=(folder / data['field_plate']).resolve(),
        hedge=(folder / data['hedge']).resolve(),
        studio=(folder / data['studio']).resolve(),
        title=(folder / data['title']).resolve(),
        map_seconds=float(data['map_seconds']),
        field_seconds=float(data['field_seconds']),
    )


def run(*args: object) -> bytes:
    return subprocess.run([str(FFMPEG), '-v', 'error', '-y', *map(str, args)], check=True, capture_output=True).stdout


def lua_text(movie: str, audio: str = '') -> str:
    return f'movie = "{movie}"\naudio = "{audio}"\n'


def write_lua_overrides(folder: Path) -> list[Path]:
    """OptionalIntro.lua plays the AlynGame intro with its sound from the game's sound banks (the
    engine does not play a movie's own sound); the stock intros play the silent blank clip."""
    folder.mkdir(parents=True, exist_ok=True)
    descriptors = [('OptionalIntro.lua', INTRO_FILE, f'IntroMovies/{SOUND_NAME}'), *((stock, BLANK_FILE, '') for stock in STOCK_INTROS)]
    written = []
    for name, movie, audio in descriptors:
        path = folder / name
        path.write_text(lua_text(movie, audio), encoding='ascii', newline='\n')
        written.append(path)
    return written


def stock_sound_template() -> bytes:
    """relic.bsc from the installed game (cached in reference/, which is re-extracted, never tracked)."""
    if not SOUND_TEMPLATE.is_file():
        spec = importlib.util.spec_from_file_location('inspect_ui_assets', Path(__file__).with_name('inspect-ui-assets.py'))
        archives = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = archives
        spec.loader.exec_module(archives)
        archives.OUT = KIT / 'reference'
        sga = archives.Sga(ENGINE_ARCHIVE)
        entry = next(item for item in sga.entries if item['path'].lower() == SOUND_TEMPLATE_ENTRY)
        sga.extract(entry)
    return SOUND_TEMPLATE.read_bytes()


def sound_definition(template: bytes, name: str) -> bytes:
    """The stock intro sound definition naming another sound: its only reference to the sound is the
    length-prefixed string IntroMovies\\relic (the stock files hold no size that depends on it)."""
    old = b'IntroMovies\\relic'
    new = f'IntroMovies\\{name}'.encode('ascii')
    prefixed = struct.pack('<I', len(old)) + old
    if template.count(prefixed) != 1:
        raise ValueError('The template is not the stock relic.bsc sound definition.')
    return template.replace(prefixed, struct.pack('<I', len(new)) + new)


def write_sound(source: Path, target: Path) -> None:
    """The intro's sound as the game's bank format: an 'fssm' header (version 1, value 2) and an MP3
    stream, as sound/wav/intromovies/relic.smf (128 kbit/s, 44.1 kHz, stereo)."""
    mp3 = run('-i', source, '-vn', '-c:a', 'libmp3lame', '-b:a', '128k', '-ar', '44100', '-ac', '2', *CLEAN, '-f', 'mp3', '-')
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(b'fssm' + struct.pack('<II', 1, 2) + mp3)


def encode_avi(source: Path, target: Path, cut: float | None = None) -> None:
    """The stock intros' format: AVI, MPEG-4 ASP tagged DXGM, 1280x720 at 29.97 fps, MP3; no metadata.

    Encode near the stock rate in two passes, with frequent keyframes and no B-frames.
    Xvid preserves more of the moving landscape than native MPEG-4 with zero-motion prediction.
    See the playback probes in docs/intro.md."""
    target.parent.mkdir(parents=True, exist_ok=True)
    keyframes = ['-force_key_frames', f'{cut:.3f}'] if cut is not None else []
    video = ['-vf', f'{COVER},fps={FPS}', '-c:v', 'libxvid', '-me_quality', '5', '-trellis', '1',
             '-threads', '4', '-vtag', 'DXGM', '-pix_fmt', 'yuv420p', '-g', '15', '-bf', '0',
             *keyframes, '-b:v', '4000k', '-maxrate', '4500k', '-bufsize', '500k']
    with tempfile.TemporaryDirectory(prefix='hedgefire-avi-') as work:
        log = Path(work) / 'pass'
        inputs = ['-filter_threads', '2', '-i', source, '-map', '0:v:0']
        run(*inputs, *video, '-pass', '1', '-passlogfile', log, '-an', '-f', 'null', 'NUL')
        run(*inputs, '-map', '0:a:0', *video, '-pass', '2', '-passlogfile', log,
            '-c:a', 'libmp3lame', '-b:a', '160k', '-ar', '48000', '-ac', '2', *CLEAN, target)


def write_blank(target: Path) -> None:
    """One black frame, no sound: what the stock intro descriptors play instead of their logos."""
    target.parent.mkdir(parents=True, exist_ok=True)
    run('-f', 'lavfi', '-i', f'color=black:size={SIZE[0]}x{SIZE[1]}:rate={FPS}', '-frames:v', '1',
        '-c:v', 'mpeg4', '-vtag', 'DXGM', '-q:v', '2', '-an', *CLEAN, target)


def compose_mark(emblem_png: Path, lettering_png: Path, target: Path) -> tuple[int, int]:
    """Build one AlynGame lockup for the loading screens and intro."""
    with Image.open(emblem_png) as source:
        emblem = source.convert('RGBA')
    with Image.open(lettering_png) as source:
        lettering = source.convert('RGBA')
    height = round(lettering.height * 1.20)
    emblem = emblem.resize((round(emblem.width * height / emblem.height), height), Image.Resampling.LANCZOS)
    gap = round(lettering.height * 0.25)
    lockup = Image.new('RGBA', (emblem.width + gap + lettering.width, height), (0, 0, 0, 0))
    lockup.alpha_composite(emblem, (0, 0))
    lockup.alpha_composite(lettering, (emblem.width + gap, (height - lettering.height) // 2))
    target.parent.mkdir(parents=True, exist_ok=True)
    lockup.save(target, optimize=True)
    frame = Image.new('RGB', (1920, 1080), BRAND_BACKGROUND)
    shown = scaled(lockup, 1000)
    frame.paste(shown, ((1920 - shown.width) // 2, (1080 - shown.height) // 2), shown)
    frame.save(target.with_name(target.stem + '-frame.png'), optimize=True)
    return lockup.size


def scaled(image: Image.Image, width: int) -> Image.Image:
    return image.resize((width, round(image.height * width / image.width)), Image.Resampling.LANCZOS)


def build(spec_path: Path = INTRO_SPEC, movies: Path = MOVIES, sound: Path = SOUND_DATA,
          preview: Path | None = None) -> dict:
    spec = load_spec(spec_path)
    definition = sound / 'intromovies' / f'{SOUND_NAME}.bsc'
    track = sound / 'wav' / 'intromovies' / f'{SOUND_NAME}.smf'
    with tempfile.TemporaryDirectory(prefix='hedgefire-intro-master-') as work:
        staging = Path(work)
        master = staging / 'intro.mp4'
        cut = map_intro.render(spec, master, FFMPEG)
        encode_avi(master, staging / INTRO_FILE, cut=cut)
        write_sound(master, staging / track.name)
        write_blank(staging / BLANK_FILE)
        (staging / definition.name).write_bytes(sound_definition(stock_sound_template(), SOUND_NAME))
        lua = write_lua_overrides(staging)
        for name, target in [(INTRO_FILE, movies / INTRO_FILE), (BLANK_FILE, movies / BLANK_FILE),
                             (track.name, track), (definition.name, definition),
                             *((path.name, movies / path.name) for path in lua)]:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(staging / name, target)
        if preview:
            preview.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(master, preview)
    return {'intro': str((movies / INTRO_FILE).relative_to(KIT)), 'sound': str(definition.relative_to(KIT)),
            'cut_at': round(cut, 3), 'lua': [path.name for path in lua]}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('mark', help='compose the AlynGame lockup from its game emblem and lettering')
    build_parser = commands.add_parser('build', help='build the intro, the blank clip and the descriptors')
    build_parser.add_argument('--preview', type=Path, help='also save the high-quality MP4 with sound')
    args = parser.parse_args(argv)
    if args.command == 'mark':
        studio = DESIGN / 'alyngame'
        size = compose_mark(studio / 'emblem.png', studio / 'lettering.png', studio / 'alyngame-mark.png')
        print(json.dumps({'mark': 'design/hedgefire/alyngame/alyngame-mark.png', 'size': list(size)}))
    else:
        print(json.dumps(build(preview=args.preview)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
