"""Export the Drop icons from their Codex masters (docs/squad-weapons.md, "Icons and strings").

One master per drop type in design/hedgefire/squad-weapons/ (`hedgefire_drop_<id>.png`, its prompt and
review in the `.json` beside it). Settings: config/squad-weapons.json (`types`, `icons`). For each type
the master's subject is fitted into `icons.subject_box` (scripts/rgt_icons.py `fitted`), the stock drop
badge (`icons.badge`, the tan badge on its dark plate of the stock drop icon) is laid over it pixel for
pixel, and the stock drop icon is the RGT template, so size, DXT form and chunks stay stock.

    local\\tools\\art-venv\\Scripts\\python.exe scripts\\export-drop-icons.py            export and verify
    local\\tools\\art-venv\\Scripts\\python.exe scripts\\export-drop-icons.py --check    verify only
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

from PIL import Image

from rgt_icons import badge_layer, encode, fitted, reader
from places import KIT, REFERENCE, SOURCE

CONFIG = KIT / 'config/squad-weapons.json'
STOCK = REFERENCE / 'ui-originals/WW2Art/art/ui/ingame'
TARGET = SOURCE / 'Hedgefire/Data/art/ui/ingame/abilities'
REPORT = KIT / 'reports/drop-icons.json'


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build(config: dict) -> list[dict]:
    icons = config['icons']
    badge = badge_layer(STOCK, icons['badge'])
    template = STOCK / f"{icons['template']}.rgt"
    built = []
    for kind in config['types']:
        name = f"hedgefire_drop_{kind['id']}"
        master = KIT / icons['masters'] / f'{name}.png'
        image = fitted(Image.open(master), icons['subject_box'])
        image.alpha_composite(badge)
        encoded, expected = encode(image, template)
        built.append({'type': kind['id'], 'master': master, 'template': template,
                      'target': TARGET / f'{name}.rgt', 'encoded': encoded, 'expected': expected})
    return built


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--check', action='store_true', help='verify only')
    args = parser.parse_args(argv)
    built = build(json.loads(CONFIG.read_text(encoding='utf-8')))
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
        'ok': not failures, 'design': 'docs/squad-weapons.md', 'settings': 'config/squad-weapons.json (icons)',
        'icons': [{'type': item['type'], 'master': item['master'].relative_to(KIT).as_posix(),
                   'master_sha256': sha(item['master'].read_bytes()),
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
