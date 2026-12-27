"""Build the Hedgefire app icon (Windows ICO, 16 to 256 px) from a square master PNG.

Small sizes (32 px and below) can come from a simpler master so the emblem stays readable. Needs
Pillow, so run it with the art environment:

    local\\tools\\art-venv\\Scripts\\python.exe scripts\\export-app-icon.py MASTER.png OUT.ico [--small SMALL.png]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from PIL import Image

SIZES = (16, 24, 32, 48, 64, 128, 256)
SMALL_LIMIT = 32


def load_square(path: Path, minimum: int) -> Image.Image:
    with Image.open(path) as image:
        image = image.convert('RGBA')
    if image.width != image.height:
        raise ValueError(f'The icon master must be square: {path.name} is {image.width}x{image.height}.')
    if image.width < minimum:
        raise ValueError(f'The icon master {path.name} must be at least {minimum} px.')
    return image


def make_ico(png: Path, ico: Path, small: Path | None = None, sizes: tuple[int, ...] = SIZES) -> list[int]:
    """Write the ICO and return the sizes it holds."""
    large = load_square(png, max(sizes))
    simple = load_square(small, SMALL_LIMIT) if small else large
    frames = [(simple if size <= SMALL_LIMIT else large).resize((size, size), Image.Resampling.LANCZOS) for size in sizes]
    ico.parent.mkdir(parents=True, exist_ok=True)
    biggest = frames[-1]
    biggest.save(ico, format='ICO', sizes=[(size, size) for size in sizes], append_images=frames[:-1])
    with Image.open(ico) as written:
        return sorted(size[0] for size in written.ico.sizes())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('master', type=Path)
    parser.add_argument('ico', type=Path)
    parser.add_argument('--small', type=Path, help='simpler master for 32 px and below')
    args = parser.parse_args(argv)
    print(json.dumps({'ico': args.ico.name, 'sizes': make_ico(args.master, args.ico, args.small)}))
    return 0


if __name__ == '__main__':
    sys.exit(main())
