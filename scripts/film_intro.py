"""Hedgefire's start-up film: generated shots cut together under the studio mark and the game title.

The film (docs/intro.md) is a run of cuts between generated clips, named with their stretches in
design/hedgefire/intro/intro.json. It runs at the clips' own 24 fps, so no frame is shown twice. A
cut is hard, or a flash: the one shot goes white and the next comes out of it. The AlynGame mark
rises over the first shot and the two-line title over the last, both from their exact PNGs (brands
are never drawn by a model). The sound is each shot's own sound, a score under the whole film and
three synthesized accents: a riser into the first cut, a low hit on it and a deeper one when the
title lands. One gain levels the whole mix, so what is quiet in it stays quiet.
"""
from __future__ import annotations

from array import array
from dataclasses import dataclass
import json
import math
from pathlib import Path
import random
import re
import subprocess
import tempfile
import wave

from PIL import Image, ImageChops, ImageDraw, ImageFilter

SIZE = (1280, 720)
FPS = '24'
FRAME_RATE = 24
SAMPLE_RATE = 48000
COVER = f'scale={SIZE[0]}:{SIZE[1]}:force_original_aspect_ratio=increase,crop={SIZE[0]}:{SIZE[1]},setsar=1'

# The studio mark over the first shot: its width in the frame, and the share of its time at full
# strength in which a glint crosses it. When it comes and goes is the film's own (Film.studio_times).
STUDIO_WIDTH = 600
STUDIO_GLINT = 0.73
# The title over the last shot: width, top line, and the stretch over which it lands.
TITLE_WIDTH = 650
TITLE_TOP = 60
TITLE_IN = (0.15, 0.42)
# What a flash between two shots goes to: the warm white of a muzzle flash.
WHITE = (255, 250, 240, 255)
# Rows of black at the top and at the bottom of every frame: the cinema's 1.85:1, and what hides that the game's player
# stops renewing the lowest eight or nine rows some seconds into a film. Whole macroblocks, so the edge costs no bits.
BARS = 16
# Seconds from black at the start and to black at the end; darkening of the frame corners.
OPENING = 0.25
CLOSING = 0.45
VIGNETTE = 0.22
# A shot's own sound runs this far into the next shot while it fades, so a cut is not a click.
SOUND_TAIL = 0.12
# Loudness of the finished film (LUFS) and its highest peak (-1.5 dBFS).
LOUDNESS = -16.0
PEAK = 0.84


@dataclass(frozen=True)
class Shot:
    clip: Path
    start: float
    seconds: float
    gain_db: float = 0.0
    # Seconds at its start in which the shot comes out of white, and at its end in which it goes white.
    from_white: float = 0.0
    to_white: float = 0.0
    # Seconds its own sound rings on into the next shot while it fades.
    sound_tail: float = SOUND_TAIL


@dataclass(frozen=True)
class Film:
    shots: tuple[Shot, ...]
    studio: Path
    title: Path
    score: Path | None = None
    score_gain_db: float = 0.0
    # Where the score starts in the film, so that its swell can land on a chosen cut.
    score_at: float = 0.0
    # Seconds into the film at which the studio mark begins to show, is there, begins to leave, is gone.
    studio_times: tuple[float, float, float, float] = (0.4, 1.2, 2.4, 2.7)


def load(path: Path) -> Film:
    """The film described by design/hedgefire/intro/intro.json (paths relative to that file)."""
    data = json.loads(path.read_text(encoding='utf-8'))
    folder = path.parent

    def local(name: str) -> Path:
        return (folder / name).resolve()

    def shot(item: dict) -> Shot:
        given = {key: float(item[key]) for key in ('gain_db', 'from_white', 'to_white', 'sound_tail') if key in item}
        return Shot(local(item['clip']), float(item['start']), float(item['seconds']), **given)

    shots = tuple(shot(item) for item in data['shots'])
    if len(shots) < 2:
        raise ValueError('The film needs at least two shots: the studio mark and the title each have their own.')
    score = local(data['score']) if data.get('score') else None
    times = tuple(float(value) for value in data['studio_times'])
    if len(times) != 4 or list(times) != sorted(times):
        raise ValueError('studio_times are four rising times: the mark begins to show, is there, begins to leave, is gone.')
    return Film(shots, local(data['studio']), local(data['title']), score, float(data.get('score_gain_db', 0.0)),
                float(data.get('score_at', 0.0)), times)


def frame_counts(film: Film) -> list[int]:
    return [max(1, round(shot.seconds * FRAME_RATE)) for shot in film.shots]


def cut_times(counts: list[int]) -> list[float]:
    """When each shot after the first begins, on the film's frame grid."""
    return [sum(counts[:index]) / FRAME_RATE for index in range(1, len(counts))]


def smooth(value: float, start: float, end: float) -> float:
    if value <= start:
        return 0.0
    if value >= end:
        return 1.0
    x = (value - start) / (end - start)
    return x * x * (3 - 2 * x)


def scaled(image: Image.Image, width: int) -> Image.Image:
    return image.resize((width, max(1, round(image.height * width / image.width))), Image.Resampling.LANCZOS)


def artwork(path: Path, width: int) -> Image.Image:
    with Image.open(path) as source:
        return scaled(source.convert('RGBA'), width)


def with_opacity(image: Image.Image, opacity: float) -> Image.Image:
    if opacity >= 1:
        return image
    faded = image.copy()
    faded.putalpha(image.getchannel('A').point(lambda a: round(a * opacity)))
    return faded


def vignette() -> Image.Image:
    """The darkening of the frame's corners, as a mask for black: none within 45 % of the way from
    the centre to a corner, VIGNETTE in the corners."""
    small = Image.new('L', (128, 72), 0)
    corner = math.hypot(0.5, 0.5)
    for y in range(small.height):
        for x in range(small.width):
            distance = math.hypot((x + 0.5) / small.width - 0.5, (y + 0.5) / small.height - 0.5) / corner
            small.putpixel((x, y), round(255 * VIGNETTE * smooth(distance, 0.45, 1.0)))
    return small.resize(SIZE, Image.Resampling.BICUBIC)


def glint(mark: Image.Image, position: float) -> Image.Image:
    """A bright diagonal band across the mark at `position` (0 = left of it, 1 = right of it), as a mask."""
    band = Image.new('L', mark.size, 0)
    draw = ImageDraw.Draw(band)
    centre = -0.25 * mark.width + position * 1.5 * mark.width
    half = 0.07 * mark.width
    for offset in range(-round(half), round(half) + 1):
        level = round(235 * math.exp(-(offset / (half / 2)) ** 2))
        x = centre + offset
        draw.line([(x + 0.3 * mark.height, 0), (x - 0.3 * mark.height, mark.height)], fill=level, width=1)
    return ImageChops.multiply(band, mark.getchannel('A'))


def place_centred(frame: Image.Image, art: Image.Image, scale: float, opacity: float,
                  top: int | None = None) -> tuple[Image.Image, tuple[int, int]]:
    """`art` at `scale` and `opacity`, centred across the frame and either centred down it or on the
    line `top`; returns the art as drawn and where."""
    shown = art if scale == 1 else art.resize((round(art.width * scale), round(art.height * scale)), Image.Resampling.BICUBIC)
    x = (SIZE[0] - shown.width) // 2
    y = (SIZE[1] - shown.height) // 2 if top is None else top + (art.height - shown.height) // 2
    frame.alpha_composite(with_opacity(shown, opacity), (x, y))
    return shown, (x, y)


def shot_frames(shot: Shot, count: int, ffmpeg: Path):
    """The shot's frames at the film's size and rate, from its start in the clip."""
    command = [str(ffmpeg), '-v', 'error', '-ss', f'{shot.start:.3f}', '-i', str(shot.clip), '-an',
               '-vf', f'{COVER},fps={FPS}', '-frames:v', str(count), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    size = SIZE[0] * SIZE[1] * 3
    with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE) as process:
        for index in range(count):
            data = process.stdout.read(size)
            if len(data) < size:
                raise RuntimeError(f'{shot.clip.name} has {index} of {count} frames from {shot.start} s on.')
            yield Image.frombytes('RGB', SIZE, data).convert('RGBA')
        process.stdout.read()
        if process.wait():
            raise RuntimeError(process.stderr.read().decode(errors='replace').strip())


def frames(film: Film, counts: list[int], ffmpeg: Path):
    studio = artwork(film.studio, STUDIO_WIDTH)
    title = artwork(film.title, TITLE_WIDTH)
    shadow = Image.new('RGBA', title.size, (0, 0, 0, 0))
    shadow.putalpha(title.getchannel('A').point(lambda a: round(a * 0.65)))
    margin = 24
    title_shadow = Image.new('RGBA', (title.width + 2 * margin, title.height + 2 * margin), (0, 0, 0, 0))
    title_shadow.alpha_composite(shadow, (margin, margin + 4))
    title_shadow = title_shadow.filter(ImageFilter.GaussianBlur(9))
    # A warm flash around the letters while the title lands, with the hit in the sound.
    title_glow = Image.new('RGBA', title_shadow.size, (255, 236, 200, 0))
    glow_alpha = Image.new('L', title_shadow.size, 0)
    glow_alpha.paste(title.getchannel('A'), (margin, margin))
    title_glow.putalpha(glow_alpha.filter(ImageFilter.GaussianBlur(14)).point(lambda a: min(255, round(a * 1.6))))
    darkening = vignette()
    black = Image.new('RGBA', SIZE, (0, 0, 0, 255))
    white = Image.new('RGBA', SIZE, WHITE)
    shows, there, leaves, gone = film.studio_times
    total = sum(counts)
    number = 0
    last = len(film.shots) - 1
    for index, (shot, count) in enumerate(zip(film.shots, counts)):
        for step, frame in enumerate(shot_frames(shot, count, ffmpeg)):
            fraction = (step + 0.5) / count
            within = step / FRAME_RATE
            frame.paste(black, (0, 0), darkening)
            # The last frame of a shot that goes white is white, and so is the first of one that comes out of it.
            flash = 0.0
            if shot.from_white:
                flash = 1 - smooth(within, 0, shot.from_white)
            if shot.to_white:
                flash = max(flash, smooth(within, (count - 1) / FRAME_RATE - shot.to_white, (count - 1) / FRAME_RATE))
            if flash > 0:
                frame = Image.blend(frame, white, flash)
            if index == 0:
                opacity = smooth(within, shows, there) * (1 - smooth(within, leaves, gone))
                if opacity > 0:
                    scale = 0.965 + 0.035 * smooth(within, shows, leaves)
                    shown, at = place_centred(frame, studio, scale, opacity)
                    position = (within - there) / max(1 / FRAME_RATE, STUDIO_GLINT * (leaves - there))
                    if 0 < position < 1:
                        light = Image.new('RGBA', shown.size, (255, 247, 230, 255))
                        frame.paste(light, at, glint(shown, position).point(lambda v: round(v * opacity)))
            if index == last:
                opacity = smooth(fraction, *TITLE_IN)
                if opacity > 0:
                    # The shadow follows the letters, so a half-faded title never reads as dark letters.
                    scale = 1.03 - 0.03 * opacity
                    x = (SIZE[0] - title_shadow.width) // 2
                    frame.alpha_composite(with_opacity(title_shadow, opacity ** 2.5), (x, TITLE_TOP - margin))
                    place_centred(frame, title, scale, opacity, top=TITLE_TOP)
                    glow = 0.55 * math.sin(math.pi * opacity)
                    if glow > 0.01:
                        frame.alpha_composite(with_opacity(title_glow, glow), (x, TITLE_TOP - margin))
            seconds = number / FRAME_RATE
            end = total / FRAME_RATE
            fade = smooth(seconds, 0, OPENING) * (1 - smooth(seconds, end - CLOSING, end - 0.5 / FRAME_RATE))
            if fade < 1:
                frame = Image.blend(black, frame, fade)
            number += 1
            frame.paste((0, 0, 0, 255), (0, 0, SIZE[0], BARS))
            frame.paste((0, 0, 0, 255), (0, SIZE[1] - BARS, SIZE[0], SIZE[1]))
            yield frame.convert('RGB')


def clip_sound(path: Path, start: float, seconds: float, ffmpeg: Path) -> array:
    """Stereo 16-bit samples at SAMPLE_RATE from the clip, silence where it has none."""
    command = [str(ffmpeg), '-v', 'error', '-ss', f'{start:.3f}', '-t', f'{seconds:.3f}', '-i', str(path), '-vn',
               '-ac', '2', '-ar', str(SAMPLE_RATE), '-f', 's16le', '-']
    result = subprocess.run(command, check=True, capture_output=True)
    samples = array('h')
    samples.frombytes(result.stdout[:len(result.stdout) // 4 * 4])
    return samples


def mix_in(mix: list[float], samples: array, at: int, gain: float, fade_in: int, fade_out: int, keep: int | None = None) -> None:
    """Add stereo `samples` into `mix` from frame `at`, faded in and out over the given frames."""
    frames_count = len(samples) // 2 if keep is None else min(keep, len(samples) // 2)
    for frame in range(frames_count):
        target = at + frame
        if target * 2 + 1 >= len(mix):
            break
        envelope = gain * min(1.0, (frame + 1) / max(1, fade_in), (frames_count - frame) / max(1, fade_out))
        mix[target * 2] += envelope * samples[frame * 2] / 32768
        mix[target * 2 + 1] += envelope * samples[frame * 2 + 1] / 32768


def accents(mix: list[float], first_cut: float, title_lands: float, total: int) -> None:
    """A riser into the first cut, a low hit on it, and a deeper hit with a ring when the title lands."""
    randomizer = random.Random(1944)
    low = high = 0.0
    rise_start = max(0.0, first_cut - 1.1)
    for frame in range(round(rise_start * SAMPLE_RATE), min(total, round(first_cut * SAMPLE_RATE))):
        t = frame / SAMPLE_RATE
        progress = min(1.0, max(0.0, (t - rise_start) / (first_cut - rise_start)))
        white = randomizer.uniform(-1, 1)
        low += (0.02 + 0.5 * progress ** 2) * (white - low)
        high += 0.6 * (white - high)
        level = 0.16 * progress ** 2.4
        mix[frame * 2] += level * (low + 0.25 * (white - high))
        mix[frame * 2 + 1] += level * (low - 0.25 * (white - high))
    for at, depth, length, ring in ((first_cut, (74.0, 41.0), 1.3, 0.0), (title_lands, (58.0, 31.0), 2.4, 0.05)):
        phase = 0.0
        for frame in range(round(at * SAMPLE_RATE), min(total, round((at + length) * SAMPLE_RATE))):
            t = frame / SAMPLE_RATE - at
            frequency = depth[1] + (depth[0] - depth[1]) * math.exp(-t / 0.18)
            phase += math.tau * frequency / SAMPLE_RATE
            boom = 0.55 * math.sin(phase) * math.exp(-t / (length / 3.2))
            crack = 0.22 * randomizer.uniform(-1, 1) * math.exp(-t / 0.035)
            shimmer = ring * math.exp(-t / 0.9) * sum(math.sin(math.tau * f * t + k) for k, f in enumerate((523.3, 659.3, 784.0, 1046.5)))
            mix[frame * 2] += boom + crack + shimmer
            mix[frame * 2 + 1] += boom + 0.9 * crack + shimmer


def write_sound(film: Film, counts: list[int], target: Path, ffmpeg: Path) -> None:
    total_frames = round(sum(counts) / FRAME_RATE * SAMPLE_RATE)
    mix = [0.0] * (total_frames * 2)
    start = 0
    for shot, count in zip(film.shots, counts):
        seconds = count / FRAME_RATE
        samples = clip_sound(shot.clip, shot.start, seconds + shot.sound_tail, ffmpeg)
        mix_in(mix, samples, round(start / FRAME_RATE * SAMPLE_RATE), 10 ** (shot.gain_db / 20),
               fade_in=round(0.015 * SAMPLE_RATE), fade_out=round(shot.sound_tail * SAMPLE_RATE))
        start += count
    if film.score is not None:
        at = round(film.score_at * SAMPLE_RATE)
        score = clip_sound(film.score, 0.0, (total_frames - at) / SAMPLE_RATE, ffmpeg)
        mix_in(mix, score, at, 10 ** (film.score_gain_db / 20), fade_in=round(0.6 * SAMPLE_RATE),
               fade_out=round((CLOSING + 0.3) * SAMPLE_RATE))
    cuts = cut_times(counts)
    last_seconds = counts[-1] / FRAME_RATE
    accents(mix, cuts[0], cuts[-1] + TITLE_IN[0] * last_seconds, total_frames)
    samples = array('h', (round(32767 * math.tanh(value)) for value in mix))
    with wave.open(str(target), 'wb') as stream:
        stream.setparams((2, 2, SAMPLE_RATE, 0, 'NONE', 'not compressed'))
        stream.writeframes(samples.tobytes())


def loudness(sound: Path, ffmpeg: Path) -> float:
    """The loudness of the whole of a sound file in LUFS (EBU R 128)."""
    report = subprocess.run([str(ffmpeg), '-hide_banner', '-nostats', '-i', str(sound), '-af', 'ebur128', '-f', 'null', '-'],
                            check=True, capture_output=True).stderr.decode(errors='replace')
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', report)[-1])


def render(film: Film, target: Path, ffmpeg: Path) -> list[float]:
    """Render the master MP4 (H.264 and AAC, no metadata) and return the times of the cuts."""
    counts = frame_counts(film)
    duration = sum(counts) / FRAME_RATE
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='hedgefire-film-') as work:
        sound = Path(work) / 'sound.wav'
        write_sound(film, counts, sound, ffmpeg)
        gain = LOUDNESS - loudness(sound, ffmpeg)
        command = [str(ffmpeg), '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{SIZE[0]}x{SIZE[1]}',
                   '-r', FPS, '-i', '-', '-i', str(sound), '-map', '0:v', '-map', '1:a',
                   '-af', f'volume={gain:.2f}dB,alimiter=limit={PEAK}:level=disabled,atrim=duration={duration:.9f}',
                   '-c:v', 'libx264', '-crf', '13', '-preset', 'fast', '-pix_fmt', 'yuv420p',
                   '-c:a', 'aac', '-b:a', '256k', '-map_metadata', '-1', '-movflags', '+faststart', str(target)]
        with subprocess.Popen(command, stdin=subprocess.PIPE, stderr=subprocess.PIPE) as process:
            try:
                for frame in frames(film, counts, ffmpeg):
                    process.stdin.write(frame.tobytes())
            except BrokenPipeError:
                pass
            finally:
                process.stdin.close()
            message = process.stderr.read()
            if process.wait():
                raise RuntimeError(message.decode(errors='replace').strip())
    return cut_times(counts)
