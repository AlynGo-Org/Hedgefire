"""Export the Replacement Depot upgrade icons from their Codex masters (docs/base-reinforcement.md).

One master per army in design/hedgefire/base-reinforcement/, named after its icon
(`icon_upgrade_<family>_replacement_depot.png`, its prompt and review in the `.json` beside it).
Settings: config/base-reinforcement.json (`armies.<army>.icon`, `icons`). For each army:

1. Codex drew the subject alone on a transparent square, the top right corner left empty. The
   subject's box (alpha above 8) is fitted into `icons.subject_box`, anchored bottom left, on a
   canvas 16 times the icon's size, then area-scaled to 64 x 64.
2. The stock upgrade badge (the blue arrow with its reflection) is laid over the top right corner,
   lifted pixel for pixel from a stock icon where it stands clear of the picture.
3. The image is written in the stock form of its family: the army's stock upgrade icon is the
   template (scripts/rgt_icons.py), so the size, DXT5 format and chunk layout stay stock.

    tools\\art-venv\\Scripts\\python.exe scripts\\export-upgrade-icons.py            export and verify
    tools\\art-venv\\Scripts\\python.exe scripts\\export-upgrade-icons.py --check    verify only
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

from PIL import Image

from rgt_icons import encode, from_master, reader

KIT = Path(__file__).resolve().parents[1]
CONFIG = KIT / 'config/base-reinforcement.json'
STOCK = KIT / 'reference/ui-originals/WW2Art/art/ui/ingame'
TARGET = KIT / 'workspace/Hedgefire/Data/art/ui/ingame'
REPORT = KIT / 'reports/upgrade-icons.json'
SIZE = 64
SCALE = 16
ALPHA_FLOOR = 8


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def icon_path(icon_name: str) -> str:
    """`upgrades\\icon_x` -> `upgrades/icon_x` (relative to art/ui/ingame, without extension)."""
    return icon_name.replace('\\', '/')


def badge_layer(spec: dict) -> Image.Image:
    source = reader['decode'](STOCK / f"{spec['source']}.rgt").convert('RGBA')
    layer = Image.new('RGBA', source.size, (0, 0, 0, 0))
    for box in spec['boxes']:
        layer.paste(source.crop(tuple(box)), tuple(box[:2]))
    return layer


def fitted(master: Image.Image, box: list[int]) -> Image.Image:
    """The master's subject fitted into `box` of a SIZE x SIZE icon, anchored bottom left."""
    master = master.convert('RGBA')
    subject_box = master.getchannel('A').point(lambda v: 255 if v > ALPHA_FLOOR else 0).getbbox()
    if subject_box is None:
        raise ValueError('the master is empty')
    subject = master.crop(subject_box)
    left, top, right, bottom = (value * SCALE for value in box)
    factor = min((right - left) / subject.width, (bottom - top) / subject.height)
    size = (max(1, round(subject.width * factor)), max(1, round(subject.height * factor)))
    canvas = Image.new('RGBA', (SIZE * SCALE, SIZE * SCALE), (0, 0, 0, 0))
    canvas.alpha_composite(subject.resize(size, Image.Resampling.LANCZOS), (left, bottom - size[1]))
    return from_master(canvas, (SIZE, SIZE))


def build(config: dict) -> list[dict]:
    icons = config['icons']
    badge = badge_layer(icons['badge'])
    built = []
    for army, spec in config['armies'].items():
        name = icon_path(spec['icon'])
        master_path = KIT / icons['masters'] / f'{Path(name).name}.png'
        template_path = STOCK / f"{icons['templates'][army]}.rgt"
        image = fitted(Image.open(master_path), icons['subject_box'])
        image.alpha_composite(badge)
        encoded, expected = encode(image, template_path)
        built.append({'army': army, 'name': name, 'master': master_path, 'template': template_path,
                      'target': TARGET / f'{name}.rgt', 'encoded': encoded, 'expected': expected})
    return built


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--check', action='store_true', help='verify only')
    args = parser.parse_args(argv)
    config = json.loads(CONFIG.read_text(encoding='utf-8'))
    built = build(config)
    failures = []
    for item in built:
        target = item['target']
        if not args.check:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(item['encoded'])
        if not target.is_file() or target.read_bytes() != item['encoded']:
            failures.append(f"{target.relative_to(KIT)} differs from the export")
            continue
        if reader['decode'](target).convert('RGBA').tobytes() != item['expected'].tobytes():
            failures.append(f"{target.relative_to(KIT)} does not decode to the exported pixels")
    report = {
        'ok': not failures, 'design': 'docs/base-reinforcement.md', 'settings': 'config/base-reinforcement.json (icons)',
        'icons': [{'army': item['army'], 'icon': item['name'],
                   'master': item['master'].relative_to(KIT).as_posix(), 'master_sha256': sha(item['master'].read_bytes()),
                   'template': item['template'].relative_to(KIT).as_posix(),
                   'texture': item['target'].relative_to(KIT).as_posix(), 'texture_sha256': sha(item['encoded'])}
                  for item in built],
        'failures': failures,
    }
    if not args.check:
        REPORT.write_text(json.dumps(report, indent=1) + '\n', encoding='utf-8')
    print(json.dumps({'ok': report['ok'], 'icons': len(built), 'failures': failures}, indent=1))
    return 0 if not failures else 1


if __name__ == '__main__':
    sys.exit(main())
