"""Render the map-to-field title film and its original sound bed."""
from __future__ import annotations

from array import array
from dataclasses import dataclass
import math
from pathlib import Path
import random
import subprocess
import tempfile
import wave

from PIL import Image, ImageDraw, ImageFilter

SIZE = (1280, 720)
FPS = "30000/1001"
FRAME_RATE = 30000 / 1001
SAMPLE_RATE = 48000

# Centre points of the illustrated road on the 1672 by 941 map plate.
ROUTE = (
    (1015, 883), (1005, 832), (982, 780), (951, 724), (936, 688),
    (945, 656), (981, 625), (1049, 595), (1143, 571), (1239, 546),
    (1289, 523), (1305, 495), (1301, 460), (1323, 439), (1365, 416),
    (1392, 388), (1401, 355), (1400, 338), (1423, 320),
)


@dataclass(frozen=True)
class Film:
    map_plate: Path
    field_plate: Path
    hedge: Path
    studio: Path
    title: Path
    map_seconds: float
    field_seconds: float


def smooth(t: float, start: float, end: float) -> float:
    x = max(0.0, min(1.0, (t - start) / (end - start)))
    return x * x * (3 - 2 * x)


def picture(path: Path) -> Image.Image:
    with Image.open(path) as source:
        return source.convert("RGBA")


def camera(source: Image.Image, zoom: float, x: float, y: float) -> Image.Image:
    """Crop at floating-point positions so the slow move has no pixel steps."""
    width = min(source.width, source.height * SIZE[0] / SIZE[1]) / zoom
    height = width * SIZE[1] / SIZE[0]
    left = max(0, min(source.width - width, source.width * x - width / 2))
    top = max(0, min(source.height - height, source.height * y - height / 2))
    return source.transform(SIZE, Image.Transform.EXTENT, (left, top, left + width, top + height),
                            Image.Resampling.BICUBIC)


def plot_route(plate: Image.Image, fraction: float) -> Image.Image:
    distance = fraction * (len(ROUTE) - 1)
    end = min(len(ROUTE) - 2, int(distance))
    a, b = ROUTE[end:end + 2]
    tip = tuple(a[axis] + (b[axis] - a[axis]) * (distance - end) for axis in (0, 1))
    scale_x, scale_y = plate.width / 1672, plate.height / 941
    points = [(round(x * scale_x), round(y * scale_y)) for x, y in [*ROUTE[:end + 1], tip]]
    base = plate.copy()
    ink = Image.new("RGBA", plate.size)
    draw = ImageDraw.Draw(ink)
    draw.line(points, fill=(113, 54, 37, 214), width=max(2, round(4 * scale_x)), joint="curve")
    base.alpha_composite(ink)
    return base


def logo(path: Path, width: int) -> Image.Image:
    art = picture(path)
    art = art.crop(art.getchannel("A").getbbox())
    return art.resize((width, round(art.height * width / art.width)), Image.Resampling.LANCZOS)


def place_logo(frame: Image.Image, art: Image.Image, x: int, y: int, opacity: float) -> None:
    if opacity <= 0:
        return
    shown = art.copy()
    shown.putalpha(art.getchannel("A").point(lambda a: round(a * opacity)))
    frame.alpha_composite(shown, (x - art.width // 2, y - art.height // 2))


def soften_title_background(frame: Image.Image, mask: Image.Image, opacity: float) -> None:
    if opacity <= 0:
        return
    layer = Image.new("RGBA", SIZE, (18, 22, 15))
    layer.putalpha(mask.point(lambda a: round(a * opacity)))
    frame.alpha_composite(layer)


def frames(film: Film, map_count: int, field_count: int):
    map_plate, field_plate = picture(film.map_plate), picture(film.field_plate)
    hedge = picture(film.hedge).resize((1360, 765), Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(1.0))
    studio, title = logo(film.studio, 315), logo(film.title, 616)
    black = Image.new("RGBA", SIZE, (0, 0, 0, 255))
    title_mask = Image.new("L", SIZE)
    ImageDraw.Draw(title_mask).ellipse((15, 166, 825, 473), fill=107)
    title_mask = title_mask.filter(ImageFilter.GaussianBlur(110))

    for index in range(map_count):
        phase = index / map_count
        drift = smooth(phase, 0, 1)
        drawn = smooth(phase, 0.13, 0.72)
        traced = plot_route(map_plate, drawn) if drawn > 0 else map_plate
        frame = camera(traced, 1.017 + 0.068 * drift, 0.505 + 0.020 * drift, 0.501 + 0.022 * drift)
        opacity = smooth(phase, 0.20, 0.36) * (1 - smooth(phase, 0.82, 0.98))
        place_logo(frame, studio, 185, 337, opacity)
        yield Image.blend(black, frame, smooth(index / FRAME_RATE, 0, 0.46))

    for index in range(field_count):
        phase = index / field_count
        drift = smooth(phase, 0, 1)
        frame = camera(field_plate, 1.048 + 0.092 * drift, 0.484 + 0.075 * drift, 0.490 - 0.006 * drift)
        sway = 2.4 * math.sin(math.tau * index / FRAME_RATE * 0.43)
        frame.alpha_composite(hedge, (round(-20 - 57 * drift + sway), round(16 + 28 * drift)))
        opacity = smooth(phase, 0.22, 0.39)
        soften_title_background(frame, title_mask, opacity)
        place_logo(frame, title, 413, 303, opacity)
        fade = 1 - smooth(phase, 0.90, 0.995)
        yield Image.blend(black, frame, fade)


def write_audio(path: Path, duration: float, cut: float) -> None:
    """Mix a paper and graphite texture, outdoor air, and a restrained original chord."""
    randomizer = random.Random(1944)
    low = high = side = 0.0
    samples = array("h")
    for index in range(round(duration * SAMPLE_RATE)):
        t = index / SAMPLE_RATE
        white = randomizer.uniform(-1, 1)
        low += 0.012 * (white - low)
        high += 0.17 * (white - high)
        side += 0.056 * (randomizer.uniform(-1, 1) - side)
        outdoors = smooth(t, cut - 0.16, cut + 0.42)
        pencil = smooth(t, 0.74, 1.04) * (1 - smooth(t, cut * 0.69, cut * 0.76))
        pencil *= 0.67 + 0.23 * math.sin(math.tau * 6.1 * t) + 0.10 * math.sin(math.tau * 9.2 * t)
        scratch = 0.083 * pencil * (white - high)
        fold = math.exp(-28 * abs(t - 0.62)) + 0.76 * math.exp(-24 * abs(t - cut))
        paper = 0.12 * fold * (high - low)
        wind = 0.20 * low + 0.024 * (high - low)
        air = 0.035 * low
        phase = math.tau * t
        chord = 0.024 * math.sin(73.42 * phase) + 0.013 * math.sin(110.13 * phase)
        chord += outdoors * (0.011 * math.sin(146.83 * phase) + 0.008 * math.sin(174.81 * phase))
        chord *= smooth(t, 1.25, 3.65) * (0.91 + 0.09 * math.sin(0.43 * phase))
        match = t - cut
        knock = 0.035 * math.sin(math.tau * 62 * match) * math.exp(-11 * max(match, 0)) if match > 0 else 0
        body = chord + paper + knock + (1 - outdoors) * air + outdoors * wind
        opening = smooth(t, 0, 0.35)
        closing = 1 - smooth(t, duration - 1.1, duration - 0.04)
        gain = 32767 * opening * closing
        samples.append(round(gain * (body + 0.72 * scratch - outdoors * 0.020 * side)))
        samples.append(round(gain * (body + scratch + outdoors * 0.020 * side)))
    with wave.open(str(path), "wb") as stream:
        stream.setparams((2, 2, SAMPLE_RATE, 0, "NONE", "not compressed"))
        stream.writeframes(samples.tobytes())


def render(film: Film, target: Path, ffmpeg: Path) -> float:
    """Render a review MP4 and return the physical cut time for the game encoder."""
    map_count = round(film.map_seconds * FRAME_RATE)
    field_count = round(film.field_seconds * FRAME_RATE)
    cut = map_count / FRAME_RATE
    duration = (map_count + field_count) / FRAME_RATE
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="hedgefire-map-film-") as work:
        audio = Path(work) / "sound-bed.wav"
        write_audio(audio, duration, cut)
        command = [
            str(ffmpeg), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", "1280x720", "-r", FPS, "-i", "-", "-i", str(audio),
            "-map", "0:v", "-map", "1:a", "-af",
            f"loudnorm=I=-16:TP=-1.5:LRA=11,aresample={SAMPLE_RATE},atrim=duration={duration:.9f}",
            "-c:v", "libx264", "-crf", "13", "-preset", "fast", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "256k", "-map_metadata", "-1", "-movflags", "+faststart",
            str(target),
        ]
        with subprocess.Popen(command, stdin=subprocess.PIPE, stderr=subprocess.PIPE) as process:
            try:
                for frame in frames(film, map_count, field_count):
                    process.stdin.write(frame.convert("RGB").tobytes())
            except BrokenPipeError:
                pass
            finally:
                process.stdin.close()
            message = process.stderr.read()
            if process.wait():
                raise RuntimeError(message.decode(errors="replace").strip())
    return cut
