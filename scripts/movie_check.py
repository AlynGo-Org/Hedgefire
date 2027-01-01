"""Find the current intro in captures of the game's window. No sound is decoded."""
from __future__ import annotations

import subprocess
from pathlib import Path

from places import TOOLS
from window_capture import read_png

WIDTH, HEIGHT, RATE = 24, 14, 8
PIXELS = WIDTH * HEIGHT


def sample(path: Path) -> bytes:
    """Approximate each cell's luminance from nine points, allowing for black bars."""
    w, h, rgb = read_png(path)
    width, height = min(w, h * 16 // 9), min(h, w * 9 // 16)
    xs = [(w - width) // 2 + (2 * x + 1) * width // (WIDTH * 6) for x in range(WIDTH * 3)]
    cells = [0] * PIXELS
    for y in range(HEIGHT * 3):
        row = ((h - height) // 2 + (2 * y + 1) * height // (HEIGHT * 6)) * w
        for x, column in enumerate(xs):
            i = (row + column) * 3
            cells[y // 3 * WIDTH + x // 3] += 77 * rgb[i] + 150 * rgb[i + 1] + 29 * rgb[i + 2]
    return bytes(value // (256 * 9) for value in cells)


def movie_matcher(game: Path):
    """Return a picture-to-film-time function for the project's 15-second siege intro."""
    movie = game / 'Hedgefire/Movies/alyngame_intro.avi'
    command = [str(TOOLS / 'ffmpeg/ffmpeg.exe'), '-v', 'error', '-threads', '1', '-i', str(movie), '-an',
               '-t', '16', '-vf', f'fps={RATE},scale={WIDTH}:{HEIGHT}:flags=area', '-pix_fmt', 'gray',
               '-f', 'rawvideo', '-']
    try:
        frames = subprocess.run(command, capture_output=True, timeout=60)
    except subprocess.TimeoutExpired as error:
        raise RuntimeError('Timed out reading the Hedgefire intro before game start.') from error
    if frames.returncode or len(frames.stdout) != 15 * RATE * PIXELS:
        raise RuntimeError(f'Cannot read the 15-second Hedgefire intro from {movie}')
    reference = [frames.stdout[i:i + PIXELS] for i in range(0, len(frames.stdout), PIXELS)]

    def match(path: Path) -> float | None:
        pixels = sample(path)
        if max(pixels) - min(pixels) < 30:
            return None
        errors = [sum((a - b) ** 2 for a, b in zip(pixels, frame)) for frame in reference]
        best = min(errors)
        return errors.index(best) / RATE if best < 25 ** 2 * PIXELS else None
    return match
