"""Export the icon of Blitzkrieg's vehicle submenu toggle (docs/blitzkrieg-vehicles.md, "As built").

The toggle that opens a production building's submenu shows Hedgefire's toggle icons
(docs/blitzkrieg-architecture.md, "Rules for future features", from the owner's request of 2026-12-02):
while on, the stock back button (config/blitzkrieg-vehicles.json `submenu_icons.on`), shown as it is; while
off, the same stock plaque mirrored into a right arrow (`submenu_icons.off`), exported here on the stock
icon's own RGT template. Stock textures come from the game's WW2Art.sga.

    tools\\art-venv\\Scripts\\python.exe scripts\\export-vehicle-icons.py            export and verify
    tools\\art-venv\\Scripts\\python.exe scripts\\export-vehicle-icons.py --check    verify only
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

from PIL import Image

from rgt_icons import encode, reader, stock_texture

KIT = Path(__file__).resolve().parents[1]
CONFIG = KIT / 'config/blitzkrieg-vehicles.json'
TARGET = KIT / 'workspace/Hedgefire/Data/art/ui/ingame'
REPORT = KIT / 'reports/blitzkrieg-vehicle-icons.json'


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build(config: dict) -> list[dict]:
    """The "off" icon and its hover state, each the stock "on" icon's own (shown as it is; both must
    exist) mirrored: a command button shows <icon>_hover under the mouse, and without one the game logged
    "Unable to load texture '...hedgefire_vehicle_submenu_hover'" (run 20261210T000717Z)."""
    icons = config['submenu_icons']
    built = []
    for name, suffix in (('submenu off', ''), ('submenu off, hover', '_hover')):
        source = icons['on'] + suffix
        template = stock_texture(source)
        mirrored = reader['decode'](template).convert('RGBA').transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        encoded, expected = encode(mirrored, template)
        built.append({'name': name, 'source': source, 'target': TARGET / f"{(icons['off'] + suffix).replace(chr(92), '/')}.rgt",
                      'encoded': encoded, 'expected': expected})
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
    report = {'ok': not failures, 'design': 'docs/blitzkrieg-vehicles.md', 'settings': 'config/blitzkrieg-vehicles.json (submenu_icons)',
              'icons': [{'name': item['name'], 'source': item['source'], 'texture': item['target'].relative_to(KIT).as_posix(),
                         'texture_sha256': sha(item['encoded'])} for item in built],
              'failures': failures}
    if not args.check:
        REPORT.write_text(json.dumps(report, indent=1) + '\n', encoding='utf-8')
    print(json.dumps({'ok': report['ok'], 'icons': len(built), 'failures': failures}, indent=1))
    return 0 if not failures else 1


if __name__ == '__main__':
    sys.exit(main())
