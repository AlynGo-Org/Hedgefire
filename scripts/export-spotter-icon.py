"""Export the sniper's Spotter upgrade icon from its Codex master (docs/sniper-spotter.md, Revision 2; the
first build's Spotter button had the same picture).

Settings: config/sniper-spotter.json (`upgrade.icon`, `spot.icon`, `icons`).

1. Codex drew the spotter alone on a transparent square, the top right corner left empty
   (design/hedgefire/sniper-spotter, the prompt and review in the `.json` beside the master). The
   subject is fitted into `icons.subject_box`, anchored bottom left (scripts/rgt_icons.py `fitted`).
2. The stock white plus of the US reinforcement abilities (`icons.badge`) is laid over the top right
   corner, pixel for pixel.
3. The image is written in the stock form of its family: the stock reinforcements icon is the
   template, so the size, DXT5 format and chunk layout stay stock.
4. Spot shows a stock texture as it is (`spot.icon`); it is only checked to exist in WW2Art.sga.

    tools\\art-venv\\Scripts\\python.exe scripts\\export-spotter-icon.py            export and verify
    tools\\art-venv\\Scripts\\python.exe scripts\\export-spotter-icon.py --check    verify only
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

from PIL import Image

from rgt_icons import STOCK, badge_layer, encode, fitted, reader, stock_texture

KIT = Path(__file__).resolve().parents[1]
CONFIG = KIT / 'config/sniper-spotter.json'
TARGET = KIT / 'workspace/Hedgefire/Data/art/ui/ingame'
REPORT = KIT / 'reports/spotter-icon.json'


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build(config: dict) -> dict:
    icons = config['icons']
    template = stock_texture(icons['template'])
    stock_texture(icons['badge']['source'])
    master = KIT / icons['master']
    image = fitted(Image.open(master), icons['subject_box'])
    image.alpha_composite(badge_layer(STOCK, icons['badge']))
    encoded, expected = encode(image, template)
    name = config['upgrade']['icon'].replace('\\', '/')
    return {'name': name, 'master': master, 'template': template, 'target': TARGET / f'{name}.rgt',
            'encoded': encoded, 'expected': expected, 'spot': stock_texture(config['spot']['icon'])}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--check', action='store_true', help='verify only')
    args = parser.parse_args(argv)
    item = build(json.loads(CONFIG.read_text(encoding='utf-8')))
    target, failures = item['target'], []
    if not args.check:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(item['encoded'])
    if not target.is_file() or target.read_bytes() != item['encoded']:
        failures.append(f"{target.relative_to(KIT)} differs from the export")
    elif reader['decode'](target).convert('RGBA').tobytes() != item['expected'].tobytes():
        failures.append(f"{target.relative_to(KIT)} does not decode to the exported pixels")
    report = {
        'ok': not failures, 'design': 'docs/sniper-spotter.md', 'settings': 'config/sniper-spotter.json (icons)',
        'icon': item['name'], 'master': item['master'].relative_to(KIT).as_posix(),
        'master_sha256': sha(item['master'].read_bytes()),
        'template': item['template'].relative_to(KIT).as_posix(),
        'texture': target.relative_to(KIT).as_posix(), 'texture_sha256': sha(item['encoded']),
        'spot_icon': {'stock': item['spot'].relative_to(KIT).as_posix(), 'sha256': sha(item['spot'].read_bytes())},
        'failures': failures,
    }
    if not args.check:
        REPORT.write_text(json.dumps(report, indent=1) + '\n', encoding='utf-8')
    print(json.dumps({'ok': report['ok'], 'icon': item['name'], 'failures': failures}, indent=1))
    return 0 if not failures else 1


if __name__ == '__main__':
    sys.exit(main())
