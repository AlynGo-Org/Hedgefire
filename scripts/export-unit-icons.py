"""Export the icons Hedgefire draws for units that shared one (docs/unit-icons.md; config/unit-icons.json).

Each drawn icon is three textures, as the game derives them from a squad's icon name: the button
(units/<icon>, 64 x 64), the panel's portrait (portraits/<icon>_portrait, 104 x 72, the man mirrored to
face right before the family's dark backdrop) and the world symbol (symbols/<icon>_symbol, 36 x 36). The man
comes from the Codex master in design/hedgefire/unit-icons; the white badge from the family's stock
symbol, with the weapon's calibre written into it. Every texture is written on its stock template, so
size, format and chunk layout stay stock (scripts/rgt_icons.py).

    tools\\art-venv\\Scripts\\python.exe scripts\\export-unit-icons.py            export and verify
    tools\\art-venv\\Scripts\\python.exe scripts\\export-unit-icons.py --check    verify only
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from PIL import Image, ImageFilter

from rgt_icons import encode, fitted, reader, stock_texture

KIT = Path(__file__).resolve().parents[1]
CONFIG = KIT / 'config/unit-icons.json'
MASTERS = KIT / 'design/hedgefire/unit-icons'
TARGET = KIT / 'workspace/Hedgefire/Data/art/ui/ingame'

# The calibre's characters, five pixels high, as Blitzkrieg's 120.
GLYPHS = {
    '0': ('###', '#.#', '#.#', '#.#', '###'), '1': ('##.', '.#.', '.#.', '.#.', '###'),
    '3': ('###', '..#', '.##', '..#', '###'),
    '5': ('###', '#..', '###', '..#', '###'), '8': ('###', '#.#', '###', '#.#', '###'),
    '.': ('.', '.', '.', '.', '#'),
    '*': ('...#...', '..###..', '#######', '.#####.', '..###..', '.##.##.', '.#...#.'),
}


def text_layer(text: str, size: tuple[int, int], centre: tuple[int, int]) -> Image.Image:
    """`text` in white with a black outline of one pixel, centred at `centre`."""
    rows = [GLYPHS[character] for character in text]
    width, height = sum(len(row[0]) for row in rows) + len(rows) - 1, max(len(row) for row in rows)
    mask = Image.new('L', size, 0)
    x, top = centre[0] - width // 2, centre[1] - height // 2
    for glyph in rows:
        for dy, line in enumerate(glyph):
            for dx, mark in enumerate(line):
                if mark == '#':
                    mask.putpixel((x + dx, top + dy), 255)
        x += len(glyph[0]) + 1
    layer = Image.new('RGBA', size, (0, 0, 0, 0))
    layer.paste((0, 0, 0, 255), mask=mask.filter(ImageFilter.MaxFilter(3)))
    layer.paste((255, 255, 255, 255), mask=mask)
    return layer


def symbol(spec: dict) -> Image.Image:
    """The family's stock world symbol with the calibre in it."""
    image = reader['decode'](stock_texture(f"symbols/{spec['family']}_symbol")).convert('RGBA')
    box = image.getchannel('A').point(lambda v: 255 if v > 200 else 0).getbbox()
    centre = ((box[0] + box[2]) // 2, (box[1] + box[3]) // 2 + 1)
    image.alpha_composite(text_layer(spec['text'], image.size, centre))
    return image


def button(master: Image.Image, badge: Image.Image) -> Image.Image:
    """The man at the lower right, the badge in the upper left corner."""
    man = fitted(master, [8, 3, 64, 64])
    subject = man.getbbox()
    image = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
    image.paste(man.crop(subject), (64 - (subject[2] - subject[0]), 64 - (subject[3] - subject[1])))
    glyph = badge.crop(badge.getbbox())
    image.alpha_composite(glyph, (max(0, 10 - glyph.width // 2), 0))
    return image


def portrait(master: Image.Image, badge: Image.Image, template: Image.Image) -> Image.Image:
    """The man mirrored on the family's backdrop (its frame kept, its rows levelled from its empty right
    edge), the badge faint at the upper right as the stock portraits have it."""
    width, height = template.size
    image = template.convert('RGBA').copy()
    for y in range(3, height - 3):
        row = [image.getpixel((x, y)) for x in range(width - 10, width - 4)]
        level = tuple(sum(pixel[i] for pixel in row) // len(row) for i in range(3)) + (255,)
        for x in range(3, width - 4):
            image.putpixel((x, y), level)
    mirrored = master.convert('RGBA').transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    man = fitted(mirrored, [0, 0, 64, 64])
    man = man.crop(man.getbbox())
    image.alpha_composite(man.crop((0, 0, min(man.width, width - 6), min(man.height, height - 6))), (3, height - 3 - man.height))
    glyph = badge.crop(badge.getbbox())
    glyph.putalpha(glyph.getchannel('A').point(lambda v: v * 30 // 100))
    image.alpha_composite(glyph, (width - 8 - glyph.width, 3))
    return image


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--check', action='store_true', help='verify only')
    args = parser.parse_args(argv)
    failures = []
    for icon, spec in json.loads(CONFIG.read_text(encoding='utf-8'))['drawn'].items():
        master = Image.open(MASTERS / f'{icon}.png').convert('RGBA')
        badge = symbol(spec)
        family = {kind: stock_texture(name) for kind, name in (('button', f"units/{spec['family']}"),
                  ('portrait', f"portraits/{spec['family']}_portrait"), ('symbol', f"symbols/{spec['family']}_symbol"))}
        images = {f'units/{icon}': (button(master, badge), family['button']),
                  f'portraits/{icon}_portrait': (portrait(master, badge, reader['decode'](family['portrait'])), family['portrait']),
                  f'symbols/{icon}_symbol': (badge, family['symbol'])}
        for name, (image, template) in images.items():
            encoded, expected = encode(image, template)
            target = TARGET / f'{name}.rgt'
            if not args.check:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(encoded)
            if not target.is_file() or target.read_bytes() != encoded:
                failures.append(f'{name} differs from the export')
            elif reader['decode'](target).convert('RGBA').tobytes() != expected.convert('RGBA').tobytes():
                failures.append(f'{name} does not decode to the exported pixels')
    print(json.dumps({'ok': not failures, 'failures': failures}, indent=1))
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())
