"""Export the launcher window's art from the Hedgefire masters.

- background: design/hedgefire/launcher/background.png, cover-cropped around its centre to the
  window's 1100x620 aspect at twice that size (sharp on 200 % displays), JPEG without metadata.
- wordmark: design/hedgefire/wordmark/title-lockup.png trimmed to its letters and scaled to twice the
  440 px it is shown at, PNG without text chunks.

Needs Pillow, so run it with the art environment:

    tools\\art-venv\\Scripts\\python.exe scripts\\export-launcher-assets.py
"""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image

KIT = Path(__file__).resolve().parents[1]
DESIGN = KIT / 'design' / 'hedgefire'
ASSETS = KIT / 'launcher' / 'src' / 'Hedgefire.Launcher' / 'Assets'
WINDOW = (1100, 620)
SCALE = 2
WORDMARK_WIDTH = 440
JPEG_QUALITY = 88


def export_background(source: Path, target: Path) -> tuple[int, int]:
    """Scale the master to cover the window at SCALE, crop the centre, save as plain JPEG."""
    width, height = WINDOW[0] * SCALE, WINDOW[1] * SCALE
    with Image.open(source) as image:
        image = image.convert('RGB')
    factor = max(width / image.width, height / image.height)
    scaled = image.resize((round(image.width * factor), round(image.height * factor)), Image.Resampling.LANCZOS)
    left, top = (scaled.width - width) // 2, (scaled.height - height) // 2
    cropped = scaled.crop((left, top, left + width, top + height))
    target.parent.mkdir(parents=True, exist_ok=True)
    cropped.save(target, format='JPEG', quality=JPEG_QUALITY, optimize=True, progressive=True)
    return cropped.size


def export_wordmark(source: Path, target: Path) -> tuple[int, int]:
    """Trim the transparent margins, scale to SCALE x WORDMARK_WIDTH, save as PNG without text."""
    with Image.open(source) as image:
        if 'A' not in image.getbands():
            raise ValueError(f'The wordmark master must be transparent: {source.name} has no alpha channel.')
        image = image.convert('RGBA')
    box = image.getchannel('A').getbbox()
    if box is None:
        raise ValueError(f'The wordmark master {source.name} is fully transparent.')
    letters = image.crop(box)
    width = WORDMARK_WIDTH * SCALE
    scaled = letters.resize((width, round(letters.height * width / letters.width)), Image.Resampling.LANCZOS)
    target.parent.mkdir(parents=True, exist_ok=True)
    scaled.save(target, format='PNG', optimize=True)
    return scaled.size


def main() -> int:
    outputs = {
        'background.jpg': export_background(DESIGN / 'launcher' / 'background.png', ASSETS / 'background.jpg'),
        'wordmark.png': export_wordmark(DESIGN / 'wordmark' / 'title-lockup.png', ASSETS / 'wordmark.png'),
    }
    print(json.dumps({name: f'{size[0]}x{size[1]}' for name, size in outputs.items()}))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
