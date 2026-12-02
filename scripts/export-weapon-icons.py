"""Export weapon production's icons (docs/weapon-production.md, "Buttons and strings").

- The closed pages' buttons ("go into this menu"): each side's stock page icon (config `page_icons`)
  with the stock back plaque, mirrored into a right arrow, laid over its upgrade badge with a soft
  shadow (`icons.enter_badge`); the stock icon is its own RGT template. The open page's button is the
  stock back icon itself (`icons.back_icon`), so nothing is exported for it.
- The four weapon icons the stock game lacks: the squad weapons Drop masters (config `master`) fitted
  into `icons.subject_box` without the badge, on the stock drop icon's template (as
  scripts/export-drop-icons.py, without its badge).
Stock textures come from the game's WW2Art.sga; copies land in reference/ui-originals as the other
exports keep them.

    tools\\art-venv\\Scripts\\python.exe scripts\\export-weapon-icons.py            export and verify
    tools\\art-venv\\Scripts\\python.exe scripts\\export-weapon-icons.py --check    verify only
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import runpy
import sys
import zlib

from PIL import Image, ImageFilter

from rgt_icons import encode, fitted, reader

KIT = Path(__file__).resolve().parents[1]
GAME = KIT.parent
CONFIG = KIT / 'config/weapon-production.json'
STOCK = KIT / 'reference/ui-originals/WW2Art/art/ui/ingame'
TARGET = KIT / 'workspace/Hedgefire/Data/art/ui/ingame'
REPORT = KIT / 'reports/weapon-production-icons.json'


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def stock_texture(icon: str) -> Path:
    """The stock RGT of `icon` (for example upgrades\\icon_package_anti_tank), copied from WW2Art.sga once."""
    relative = icon.replace('\\', '/') + '.rgt'
    path = STOCK / relative
    if path.is_file():
        return path
    sga = runpy.run_path(str(KIT / 'scripts/inspect-ui-assets.py'))['Sga'](GAME / 'WW2/Archives/WW2Art.sga')
    wanted = f'art/ui/ingame/{relative}'.lower()
    for entry in sga.entries:
        if entry['path'].lower().replace('\\', '/') == wanted:
            with sga.path.open('rb') as stream:
                stream.seek(sga.offset + entry['offset'])
                data = stream.read(entry['compressed'])
            if entry['compressed'] != entry['size']:
                data = zlib.decompress(data)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            return path
    raise SystemExit(f'{icon}: not in WW2Art.sga')


def entered(image: Image.Image, badge: dict) -> Image.Image:
    """`image` with the badge source (mirrored if asked) scaled to `size` at `at`, over a blurred shadow."""
    plaque = reader['decode'](stock_texture(badge['source'])).convert('RGBA')
    if badge['mirror']:
        plaque = plaque.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    plaque = plaque.resize((badge['size'], badge['size']), Image.Resampling.LANCZOS)
    result = image.convert('RGBA')
    left, top = badge['at']
    shadow = badge['shadow']
    mask = Image.new('L', result.size, 0)
    mask.paste(plaque.getchannel('A').point(lambda value: min(value, shadow['alpha'])), (left + shadow['offset'][0], top + shadow['offset'][1]))
    dark = Image.new('RGBA', result.size, (0, 0, 0, 0))
    dark.putalpha(mask.filter(ImageFilter.GaussianBlur(shadow['blur'])))
    result.alpha_composite(dark)
    result.alpha_composite(plaque, (left, top))
    return result


def build(config: dict) -> list[dict]:
    icons = config['icons']
    stock_texture(icons['back_icon'])  # the open page's button shows this stock texture as it is; it must exist
    built = []
    for side, pages in config['page_icons'].items():
        for page, icon in pages.items():
            template = stock_texture(icon)
            encoded, expected = encode(entered(reader['decode'](template), icons['enter_badge']), template)
            built.append({'name': f'page {side} {page}', 'source': template, 'target': TARGET / f'abilities/hedgefire_weapons_page_{side}_{page}.rgt',
                          'encoded': encoded, 'expected': expected})
    template = stock_texture(icons['weapon_template'])
    for weapon in [w for w in config['weapons'] if w.get('master')]:
        master = KIT / weapon['master']
        encoded, expected = encode(fitted(Image.open(master), icons['subject_box']), template)
        built.append({'name': f"weapon {weapon['id']}", 'source': master, 'target': TARGET / f"{weapon['icon'].replace(chr(92), '/')}.rgt",
                      'encoded': encoded, 'expected': expected})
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
    # Page textures of this export's own prefix that it no longer builds (the lit "_on" ones before 2026-12-02).
    targets = {item['target'] for item in built}
    for stray in sorted((TARGET / 'abilities').glob('hedgefire_weapons_page_*.rgt')):
        if stray in targets:
            continue
        if args.check:
            failures.append(f"{stray.relative_to(KIT)} is no longer exported; run the export to remove it")
        else:
            stray.unlink()
    report = {'ok': not failures, 'design': 'docs/weapon-production.md', 'settings': 'config/weapon-production.json (page_icons, icons, weapons[].master)',
              'icons': [{'name': item['name'], 'source': item['source'].relative_to(KIT).as_posix(), 'source_sha256': sha(item['source'].read_bytes()),
                         'texture': item['target'].relative_to(KIT).as_posix(), 'texture_sha256': sha(item['encoded'])} for item in built],
              'failures': failures}
    if not args.check:
        REPORT.write_text(json.dumps(report, indent=1) + '\n', encoding='utf-8')
    print(json.dumps({'ok': report['ok'], 'icons': len(built), 'failures': failures}, indent=1))
    return 0 if not failures else 1


if __name__ == '__main__':
    sys.exit(main())
