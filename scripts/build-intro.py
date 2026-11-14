"""Build Hedgefire's start-up intro (docs/hedgefire-design.md, section 8).

The AlynGame mark resolves over smoke and embers with a gradient glint, then the Hedgefire title
appears over the burning hedgerow on the sound's impact. The house video server makes only the two
scenes (design/hedgefire/intro/); both marks are overlaid here from their exact PNGs, so neither
brand is redrawn by a model. The game plays the result as its optional intro, and the four stock
intros are replaced by a one-frame blank clip. Needs Pillow and tools/ffmpeg:

    tools\\art-venv\\Scripts\\python.exe scripts\\build-intro.py mark --font satoshi-900.woff2
    tools\\art-venv\\Scripts\\python.exe scripts\\build-intro.py build

`mark` composes design/hedgefire/alyngame/alyngame-mark.png and alyngame-mark-frame.png (the font
is the one alyngo.com serves, /fonts/satoshi-900.woff2; its licence does not allow keeping it here).
`build` reads design/hedgefire/intro/intro.json and writes workspace/Hedgefire/Movies/:
alyngame_intro.avi (1280x720 MPEG-4 ASP with FourCC DXGM and MP3, as the stock intros; no
metadata), blank.avi and the five *Intro.lua overrides.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import importlib.util
import json
import math
from pathlib import Path
import struct
import subprocess
import sys
import tempfile

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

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

SIZE = (1280, 720)
FPS = '30000/1001'
FPS_VALUE = 30000 / 1001
INTRO_FILE = 'alyngame_intro.avi'
BLANK_FILE = 'blank.avi'
SOUND_NAME = 'alyngame'
STOCK_INTROS = ('RelicIntro.lua', 'ThqIntro.lua', 'NvidiaIntro.lua', 'DivxIntro.lua')

# AlynGo's brand on alyngo.com: page background, text colour; the mark carries its own gradient.
BRAND_BACKGROUND = (4, 8, 12)
BRAND_TEXT = (233, 241, 238)
GLINT_COLOUR = (214, 250, 255)
MARK_WIDTH = 560
WORDMARK_WIDTH = 620
TITLE_CENTRE_Y = 200
COVER = f'scale={SIZE[0]}:{SIZE[1]}:force_original_aspect_ratio=increase,crop={SIZE[0]}:{SIZE[1]},setsar=1'
CLEAN = ['-map_metadata', '-1', '-fflags', '+bitexact', '-flags:v', '+bitexact', '-flags:a', '+bitexact']


@dataclass(frozen=True)
class IntroSpec:
    mark_scene: Path
    title_scene: Path
    mark: Path
    wordmark: Path
    mark_seconds: float
    title_seconds: float
    title_at: float | None = None  # seconds into the title scene; None = its loudest moment (the impact)


def load_spec(path: Path) -> IntroSpec:
    data = json.loads(path.read_text(encoding='utf-8'))
    folder = path.parent
    return IntroSpec(
        mark_scene=(folder / data['mark_scene']).resolve(),
        title_scene=(folder / data['title_scene']).resolve(),
        mark=(folder / data['mark']).resolve(),
        wordmark=(folder / data['wordmark']).resolve(),
        mark_seconds=float(data['mark_seconds']),
        title_seconds=float(data['title_seconds']),
        title_at=data.get('title_at'),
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

    What the engine's DivX decoder plays cleanly, found by in-game probes (docs/intro.md): two passes
    at the stock intros' rate (about 4 Mbit/s) with a small buffer, a keyframe every half second and
    at the cut, no B-frames (the stock files pack them, which ffmpeg cannot), no scene-change
    keyframe bursts."""
    target.parent.mkdir(parents=True, exist_ok=True)
    keyframes = ['-force_key_frames', f'{cut:.3f}'] if cut is not None else []
    video = ['-vf', f'{COVER},fps={FPS},format=yuv420p', '-c:v', 'mpeg4', '-vtag', 'DXGM', '-bf', '0', '-g', '15',
             '-sc_threshold', '1000000000', *keyframes, '-b:v', '4000k', '-maxrate', '4500k', '-bufsize', '500k']
    with tempfile.TemporaryDirectory(prefix='hedgefire-avi-') as work:
        log = Path(work) / 'pass'
        run('-i', source, '-map', '0:v:0', *video, '-pass', '1', '-passlogfile', log, '-an', '-f', 'null', 'NUL')
        run('-i', source, '-map', '0:v:0', '-map', '0:a:0', *video, '-pass', '2', '-passlogfile', log,
            '-c:a', 'libmp3lame', '-b:a', '160k', '-ar', '48000', '-ac', '2', *CLEAN, target)


def write_blank(target: Path) -> None:
    """One black frame, no sound: what the stock intro descriptors play instead of their logos."""
    target.parent.mkdir(parents=True, exist_ok=True)
    run('-f', 'lavfi', '-i', f'color=black:size={SIZE[0]}x{SIZE[1]}:rate={FPS}', '-frames:v', '1',
        '-c:v', 'mpeg4', '-vtag', 'DXGM', '-q:v', '2', '-an', *CLEAN, target)


def loudest_moment(source: Path, within: float, window: float = 0.05) -> float:
    """Onset of the loudest event in the first `within` seconds of the sound (the impact): the first
    short window that reaches half the energy of the loudest one."""
    rate = 8000
    pcm = run('-i', source, '-t', within, '-vn', '-ac', '1', '-ar', rate, '-f', 's16le', '-')
    samples = struct.unpack(f'<{len(pcm) // 2}h', pcm[:len(pcm) // 2 * 2])
    size = int(rate * window)
    energies = [sum(sample * sample for sample in samples[start:start + size]) for start in range(0, len(samples) - size + 1, size)]
    if not energies:
        return 0.0
    threshold = max(energies) / 2
    return next(index for index, energy in enumerate(energies) if energy >= threshold) * window


def compose_mark(mark_png: Path, font_path: Path, target: Path, font_size: int = 240) -> tuple[int, int]:
    """The AlynGame lockup set as alyngo.com sets AlynGo: the mark at 1.5x the type size, a gap of
    half the type size, then the name in Satoshi Black with -0.02 em tracking in the site's text colour."""
    font = ImageFont.truetype(str(font_path), font_size)
    text = 'AlynGame'
    tracking = -0.02 * font_size
    offsets = [font.getlength(text[:index]) + index * tracking for index in range(len(text) + 1)]
    ascent, descent = font.getmetrics()
    with Image.open(mark_png) as source:
        mark = source.convert('RGBA')
    mark = mark.crop(mark.getchannel('A').getbbox())
    mark_size = round(font_size * 1.5)
    mark = mark.resize((round(mark.width * mark_size / mark.height), mark_size), Image.Resampling.LANCZOS)
    gap = round(font_size * 0.5)
    height = max(mark.height, ascent + descent)
    canvas = Image.new('RGBA', (mark.width + gap + math.ceil(offsets[-1]) + font_size, height), (0, 0, 0, 0))
    canvas.alpha_composite(mark, (0, (height - mark.height) // 2))
    draw = ImageDraw.Draw(canvas)
    top = (height - ascent - descent) // 2
    for index, character in enumerate(text):
        draw.text((mark.width + gap + offsets[index], top), character, font=font, fill=BRAND_TEXT + (255,))
    lockup = canvas.crop(canvas.getchannel('A').getbbox())
    target.parent.mkdir(parents=True, exist_ok=True)
    lockup.save(target, optimize=True)
    frame = Image.new('RGB', (1920, 1080), BRAND_BACKGROUND)
    shown = scaled(lockup, 1000)
    frame.paste(shown, ((1920 - shown.width) // 2, (1080 - shown.height) // 2), shown)
    frame.save(target.with_name(target.stem + '-frame.png'), optimize=True)
    return lockup.size


def scaled(image: Image.Image, width: int) -> Image.Image:
    return image.resize((width, round(image.height * width / image.width)), Image.Resampling.LANCZOS)


def ramp(t: float, start: float, end: float) -> float:
    """0 before start, 1 after end, smooth in between."""
    if t <= start:
        return 0.0
    if t >= end:
        return 1.0
    x = (t - start) / (end - start)
    return x * x * (3 - 2 * x)


def with_opacity(image: Image.Image, opacity: float) -> Image.Image:
    faded = image.copy()
    faded.putalpha(image.getchannel('A').point(lambda alpha: round(alpha * opacity)))
    return faded


def render_mark_frames(mark_png: Path, count: int, folder: Path, seconds: float) -> None:
    """The lockup fades in, a gradient glint sweeps across it, then it fades out."""
    with Image.open(mark_png) as source:
        lockup = scaled(source.convert('RGBA'), MARK_WIDTH)
    x, y = (SIZE[0] - lockup.width) // 2, (SIZE[1] - lockup.height) // 2
    alpha = lockup.getchannel('A')
    band = round(lockup.height * 1.2)
    # A soft diagonal band, wider than it is bright, moved across the lockup and kept inside its shape.
    stripe = Image.new('L', (band * 2, lockup.height * 3), 0)
    stripe_draw = ImageDraw.Draw(stripe)
    for column in range(band * 2):
        stripe_draw.line([(column, 0), (column, stripe.height)], fill=round(230 * max(0.0, 1 - abs(column - band) / band) ** 2))
    stripe = stripe.rotate(-20, resample=Image.Resampling.BICUBIC, expand=False)
    fade_in, glint, fade_out = (0.11 * seconds, 0.30 * seconds), (0.37 * seconds, 0.59 * seconds), (0.85 * seconds, 0.96 * seconds)
    for index in range(count):
        t = index / FPS_VALUE
        opacity = ramp(t, *fade_in) * (1 - ramp(t, *fade_out))
        frame = Image.new('RGBA', SIZE, (0, 0, 0, 0))
        shown = lockup
        if glint[0] < t < glint[1]:
            progress = (t - glint[0]) / (glint[1] - glint[0])
            mask = Image.new('L', lockup.size, 0)
            mask.paste(stripe, (round(-band * 2 + progress * (lockup.width + band * 2)), -lockup.height))
            light = Image.new('RGBA', lockup.size, GLINT_COLOUR + (0,))
            light.putalpha(ImageChops.multiply(mask, alpha))
            shown = Image.alpha_composite(lockup, light)
        frame.alpha_composite(with_opacity(shown, opacity), (x, y))
        frame.save(folder / f'{index:04d}.png', compress_level=1)


def render_title_frames(wordmark_png: Path, count: int, folder: Path, title_at: float) -> None:
    """The wordmark lands on the impact: it fades in while settling from 106 % to its size, over a soft shadow."""
    with Image.open(wordmark_png) as source:
        wordmark = source.convert('RGBA')
    wordmark = scaled(wordmark.crop(wordmark.getchannel('A').getbbox()), WORDMARK_WIDTH)
    pad = 40
    shadow = Image.new('RGBA', (wordmark.width + pad * 2, wordmark.height + pad * 2), (0, 0, 0, 0))
    shadow_alpha = Image.new('L', shadow.size, 0)
    shadow_alpha.paste(wordmark.getchannel('A').point(lambda a: round(a * 0.6)), (pad, pad))
    shadow.putalpha(shadow_alpha.filter(ImageFilter.GaussianBlur(18)))
    title = shadow.copy()
    title.alpha_composite(wordmark, (pad, pad))
    for index in range(count):
        t = index / FPS_VALUE
        frame = Image.new('RGBA', SIZE, (0, 0, 0, 0))
        opacity = ramp(t, title_at, title_at + 0.5)
        if opacity > 0:
            scale = 1.06 - 0.06 * ramp(t, title_at, title_at + 0.8)
            shown = title.resize((round(title.width * scale), round(title.height * scale)), Image.Resampling.BICUBIC)
            frame.alpha_composite(with_opacity(shown, opacity), ((SIZE[0] - shown.width) // 2, TITLE_CENTRE_Y - shown.height // 2))
        frame.save(folder / f'{index:04d}.png', compress_level=1)


def compose(spec: IntroSpec, target: Path) -> float:
    """The intro as one high-quality MP4; returns where the title lands in the title scene."""
    title_at = spec.title_at if spec.title_at is not None else loudest_moment(spec.title_scene, within=2.5)
    a, b = spec.mark_seconds, spec.title_seconds
    with tempfile.TemporaryDirectory(prefix='hedgefire-intro-') as work:
        mark_frames, title_frames = Path(work) / 'mark', Path(work) / 'title'
        mark_frames.mkdir()
        title_frames.mkdir()
        render_mark_frames(spec.mark, math.ceil(a * FPS_VALUE) + 1, mark_frames, a)
        render_title_frames(spec.wordmark, math.ceil(b * FPS_VALUE) + 1, title_frames, title_at)
        stereo = 'aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo'
        graph = ';'.join([
            f'[0:v]trim=0:{a},setpts=PTS-STARTPTS,fps={FPS},{COVER},format=rgba[mark_scene]',
            # A hard cut on the impact; a dip to black there broke up in the engine's player (probe runs in docs/intro.md).
            f'[mark_scene][2:v]overlay=0:0:eof_action=pass,fade=t=in:st=0:d=0.4,format=yuv420p[mark_part]',
            f'[1:v]trim=0:{b},setpts=PTS-STARTPTS,fps={FPS},{COVER},format=rgba[title_scene]',
            f'[title_scene][3:v]overlay=0:0:eof_action=pass,fade=t=out:st={b - 0.6}:d=0.6,format=yuv420p[title_part]',
            f'[0:a]atrim=0:{a},asetpts=PTS-STARTPTS,{stereo},afade=t=in:d=0.4,afade=t=out:st={a - 0.5}:d=0.5[mark_sound]',
            f'[1:a]atrim=0:{b},asetpts=PTS-STARTPTS,{stereo},afade=t=in:d=0.05,afade=t=out:st={b - 0.8}:d=0.8[title_sound]',
            '[mark_part][mark_sound][title_part][title_sound]concat=n=2:v=1:a=1[video][joined]',
            f'[joined]loudnorm=I=-16:TP=-1.5:LRA=11,{stereo}[sound]',
        ])
        target.parent.mkdir(parents=True, exist_ok=True)
        run('-i', spec.mark_scene, '-i', spec.title_scene,
            '-framerate', FPS, '-i', mark_frames / '%04d.png', '-framerate', FPS, '-i', title_frames / '%04d.png',
            '-filter_complex', graph, '-map', '[video]', '-map', '[sound]',
            '-c:v', 'libx264', '-crf', '12', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', *CLEAN, target)
    return title_at


def build(spec_path: Path = INTRO_SPEC, movies: Path = MOVIES, sound: Path = SOUND_DATA) -> dict:
    spec = load_spec(spec_path)
    with tempfile.TemporaryDirectory(prefix='hedgefire-intro-master-') as work:
        master = Path(work) / 'intro.mp4'
        title_at = compose(spec, master)
        encode_avi(master, movies / INTRO_FILE, cut=spec.mark_seconds)
        write_sound(master, sound / 'wav' / 'intromovies' / f'{SOUND_NAME}.smf')
    definition = sound / 'intromovies' / f'{SOUND_NAME}.bsc'
    definition.parent.mkdir(parents=True, exist_ok=True)
    definition.write_bytes(sound_definition(stock_sound_template(), SOUND_NAME))
    write_blank(movies / BLANK_FILE)
    lua = write_lua_overrides(movies)
    return {'intro': str((movies / INTRO_FILE).relative_to(KIT)), 'sound': str(definition.relative_to(KIT)),
            'title_at': round(title_at, 2), 'lua': [path.name for path in lua]}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest='command', required=True)
    mark = commands.add_parser('mark', help='compose the AlynGame lockup from the AlynGo mark and Satoshi Black')
    mark.add_argument('--font', type=Path, required=True)
    commands.add_parser('build', help='build the intro, the blank clip and the descriptors')
    args = parser.parse_args(argv)
    if args.command == 'mark':
        size = compose_mark(DESIGN / 'alyngame' / 'alyngo-mark-2048.png', args.font, DESIGN / 'alyngame' / 'alyngame-mark.png')
        print(json.dumps({'mark': 'design/hedgefire/alyngame/alyngame-mark.png', 'size': list(size)}))
    else:
        print(json.dumps(build()))
    return 0


if __name__ == '__main__':
    sys.exit(main())
