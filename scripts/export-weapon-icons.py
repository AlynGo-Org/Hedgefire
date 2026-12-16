"""Export weapon production's icons (docs/weapon-production.md, "Buttons and strings").

- The closed pages' buttons ("go into this menu"): each side's stock page icon (config `page_icons`)
  with the stock back plaque, mirrored into a right arrow, laid over its upgrade badge with a soft
  shadow (`icons.enter_badge`); the stock icon is its own RGT template. The open page's button is the
  stock back icon itself (`icons.back_icon`), so nothing is exported for it.
- The weapon icons that are not already of the shop's one family (config `icons.shop_note`): the
  weapon's master (config `master`) fitted into `icons.subject_box`, with the stock icons' shadow
  (`icons.shop_shadow`; not for a master cut from an icon that has its own, `master_shadowed`) under it
  and the stock upgrade badge over it, on the stock drop icon's template.
- A check that the weapon buttons are one family: each has the badge at its stock place, and no two
  weapons one army can buy look alike.
- Textures a sold item names that only a DLC archive holds (config `dlc_textures`), copied into the
  mod as they are: the Hedgefire module does not mount the DLC archives in skirmish.
- The squad-panel icons of the M1919 and the .50 cal heavy machine guns, drawn from the side of their
  team-weapon models' gun meshes in the stock silhouette style (config/held-weapon-models.json,
  heavy_machine_guns icon_render and icon_style).
- A check that every sold item's squad-panel icon (listed by build-weapon-production.js in its report)
  exists in what skirmish mounts (config `mounted_archives`) or in the mod; a missing one shows as
  the engine's BAD UI texture.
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

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageStat

import relic_chunky
from rgt_icons import STOCK, archive_file, badge_layer, encode, fitted, reader, stock_texture

KIT = Path(__file__).resolve().parents[1]
GAME = KIT.parent
CONFIG = KIT / 'config/weapon-production.json'
TARGET = KIT / 'workspace/Hedgefire/Data/art/ui/ingame'
REPORT = KIT / 'reports/weapon-production-icons.json'


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


Sga = runpy.run_path(str(KIT / 'scripts/inspect-ui-assets.py'))['Sga']
ITEM_REPORT = KIT / 'reports/weapon-production-verification.json'
MOD_DATA = KIT / 'workspace/Hedgefire/Data'
HELD = KIT / 'config/held-weapon-models.json'
BADGE = KIT / 'config/base-reinforcement.json'
# Where the badge's disc lies in a 64 x 64 icon, and the mean difference (of 255) under which two icons look alike.
BADGE_DISC = (42, 2, 62, 22)
ALIKE = 6


def mounted_ui(config: dict) -> set[str]:
    """Every art/ui path (lower case) that the game can show in skirmish: the mounted archives and the mod."""
    paths = set()
    for archive in config['mounted_archives']:
        for entry in Sga(GAME / archive).entries:
            path = entry['path'].lower().replace('\\', '/')
            if path.startswith('art/ui/'):
                paths.add(path)
    for file in (MOD_DATA / 'art/ui').rglob('*'):
        if file.is_file():
            paths.add(file.relative_to(MOD_DATA).as_posix().lower())
    return paths


def unshown_item_icons(config: dict) -> list[str]:
    """Sold items whose squad-panel icon the game cannot find in skirmish (it shows BAD UI instead)."""
    if not ITEM_REPORT.is_file() or 'item_icons' not in json.loads(ITEM_REPORT.read_text(encoding='utf-8')):
        return [f'{ITEM_REPORT.relative_to(KIT)} lists no item icons; run build-weapon-production.js --write first']
    shown = mounted_ui(config)
    failures = []
    for entry in json.loads(ITEM_REPORT.read_text(encoding='utf-8'))['item_icons']:
        base = 'art/ui/ingame/' + (entry['icon'] or '').replace('\\', '/').lower()
        if not entry['icon'] or not any(base + ext in shown for ext in ('.rgt', '.tga', '.dds')):
            failures.append(f"{entry['item']}: its squad-panel icon {entry['icon']!r} is not in what skirmish mounts; add it to dlc_textures")
    return failures


def silhouette(spec: dict, style: dict, supersample: int = 8) -> Image.Image:
    """A squad-panel weapon icon drawn from a model (config/held-weapon-models.json icon_render): the
    side of the named meshes (z to the right, y up) fitted into the stock silhouette's band
    (icon_style box, aligned to its bottom and centred), in the stock fill with a soft dark edge."""
    data = archive_file(GAME / spec['archive'], spec['model'])
    if data is None:
        raise SystemExit(f"{spec['model']}: not in {spec['archive']}")
    triangles = relic_chunky.mesh_triangles(relic_chunky.read(data), {m.lower() for m in spec['meshes']})
    zs = [p[2] for t in triangles for p in t]
    ys = [p[1] for t in triangles for p in t]
    left, top, right, bottom = style['box']
    scale = min((right - left) / (max(zs) - min(zs)), (bottom - top) / (max(ys) - min(ys))) * supersample
    width = (max(zs) - min(zs)) * scale
    x0 = (left + right) / 2 * supersample - width / 2
    size = 60 * supersample
    mask = Image.new('L', (size, size), 0)
    draw = ImageDraw.Draw(mask)
    for t in triangles:
        draw.polygon([(x0 + (p[2] - min(zs)) * scale, bottom * supersample - (p[1] - min(ys)) * scale) for p in t], fill=255)
    edge = mask.filter(ImageFilter.MaxFilter(2 * style['edge'] * supersample + 1)).filter(ImageFilter.GaussianBlur(supersample / 2))
    shrink = lambda image: image.resize((60, 60), Image.Resampling.BOX)
    icon = Image.new('RGBA', (60, 60), (0, 0, 0, 0))
    dark = Image.new('RGBA', (60, 60), (0, 0, 0, 0))
    dark.putalpha(shrink(edge))
    icon.alpha_composite(dark)
    fill = Image.new('RGBA', (60, 60), tuple(style['fill']) + (0,))
    fill.putalpha(shrink(mask))
    icon.alpha_composite(fill)
    return icon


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


def upgrade_badge() -> Image.Image:
    """The stock upgrade badge on a transparent 64 x 64 layer (config/base-reinforcement.json icons.badge)."""
    spec = json.loads(BADGE.read_text(encoding='utf-8'))['icons']['badge']
    stock_texture(spec['source'])
    return badge_layer(STOCK, spec)


def shop_icon(weapon: dict, icons: dict) -> Image.Image:
    """A weapon button of the family: the master's weapon over its soft shadow, under the stock badge."""
    subject = fitted(Image.open(KIT / weapon['master']), icons['subject_box'])
    icon = Image.new('RGBA', subject.size, (0, 0, 0, 0))
    if not weapon.get('master_shadowed'):
        shadow = icons['shop_shadow']
        mask = Image.new('L', subject.size, 0)
        mask.paste(subject.getchannel('A').point(lambda value: value * shadow['alpha'] // 255), tuple(shadow['offset']))
        dark = Image.new('RGBA', subject.size, (0, 0, 0, 0))
        dark.putalpha(mask.filter(ImageFilter.GaussianBlur(shadow['blur'])))
        icon.alpha_composite(dark)
    icon.alpha_composite(subject)
    icon.alpha_composite(upgrade_badge())
    return icon


def difference(one: Image.Image, other: Image.Image) -> float:
    """The mean difference of two icons (0 to 255) as the panel shows them, on its plate."""
    plates = []
    for icon in (one, other):
        plate = Image.new('RGBA', icon.size, (150, 145, 115, 255))
        plate.alpha_composite(icon)
        plates.append(plate.convert('RGB'))
    return sum(ImageStat.Stat(ImageChops.difference(*plates)).mean) / 3


def family_failures(config: dict) -> list[str]:
    """Weapon buttons without the badge at its stock place, and pairs one army can buy that look alike."""
    if not ITEM_REPORT.is_file():
        return []
    shown = {entry['id']: entry['icon'] for entry in json.loads(ITEM_REPORT.read_text(encoding='utf-8'))['weapons']}
    disc, icons, failures = upgrade_badge().crop(BADGE_DISC), {}, []
    for weapon in config['weapons']:
        name = weapon.get('icon') or shown[weapon['id']]
        own = TARGET / f"{name.replace(chr(92), '/')}.rgt"
        icons[weapon['id']] = reader['decode'](own if own.is_file() else stock_texture(name)).convert('RGBA')
        if difference(icons[weapon['id']].crop(BADGE_DISC), disc) > config['icons']['badge_tolerance']:
            failures.append(f"{weapon['id']}: {name} does not carry the stock upgrade badge at its place")
    for i, one in enumerate(config['weapons']):
        for other in config['weapons'][i + 1:]:
            apart = 'armies' in one and 'armies' in other and not set(one['armies']) & set(other['armies'])
            if one['list'] == other['list'] and not apart and difference(icons[one['id']], icons[other['id']]) < ALIKE:
                failures.append(f"{one['id']} and {other['id']} show the same or nearly the same button")
    return failures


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
        encoded, expected = encode(shop_icon(weapon, icons), template)
        built.append({'name': f"weapon {weapon['id']}", 'source': master, 'target': TARGET / f"{weapon['icon'].replace(chr(92), '/')}.rgt",
                      'encoded': encoded, 'expected': expected})
    # Squad-panel icons drawn from the held heavy machine guns' models (config/held-weapon-models.json).
    # Where the model's archive (Blitzkrieg's) is not installed, the icon drawn before is kept if it
    # still matches the hash recorded then: the mod never needs Blitzkrieg to run.
    held = json.loads(HELD.read_text(encoding='utf-8'))['heavy_machine_guns']
    template = stock_texture(held['icon_style']['template'])
    recorded = {i['name']: i['texture_sha256'] for i in json.loads(REPORT.read_text(encoding='utf-8')).get('icons', [])} if REPORT.is_file() else {}
    for gun in [g for g in held['guns'] if g.get('icon_render')]:
        name, target = f"held {gun['id']}", TARGET / f"{gun['icon'].replace(chr(92), '/')}.rgt"
        if (GAME / gun['icon_render']['archive']).is_file():
            encoded, expected = encode(silhouette(gun['icon_render'], held['icon_style']), template)
        elif target.is_file() and sha(target.read_bytes()) == recorded.get(name):
            encoded, expected = target.read_bytes(), None
        else:
            raise SystemExit(f"{name}: {gun['icon_render']['archive']} is not installed and no recorded icon matches")
        built.append({'name': name, 'source': GAME / gun['icon_render']['archive'], 'target': target, 'encoded': encoded, 'expected': expected})
    # Textures a sold item names that only a DLC archive holds, copied as they are (config dlc_textures).
    for texture in config.get('dlc_textures', []):
        data = archive_file(GAME / texture['archive'], f"art/ui/ingame/{texture['icon']}.rgt")
        if data is None:
            raise SystemExit(f"{texture['icon']}: not in {texture['archive']}")
        built.append({'name': f"dlc {texture['icon']}", 'source': GAME / texture['archive'], 'target': TARGET / f"{texture['icon'].replace(chr(92), '/')}.rgt",
                      'encoded': data, 'expected': None})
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
        if item['expected'] is not None and reader['decode'](target).convert('RGBA').tobytes() != item['expected'].tobytes():
            failures.append(f"{target.relative_to(KIT)} does not decode to the exported pixels")
    failures += unshown_item_icons(config) + family_failures(config)
    # Page textures of this export's own prefix that it no longer builds (the lit "_on" ones before 2026-12-02).
    targets = {item['target'] for item in built}
    for stray in sorted((TARGET / 'abilities').glob('hedgefire_weapons_page_*.rgt')):
        if stray in targets:
            continue
        if args.check:
            failures.append(f"{stray.relative_to(KIT)} is no longer exported; run the export to remove it")
        else:
            stray.unlink()
    def source(item):
        if item['source'].suffix == '.sga':  # a DLC texture or a drawn icon: the archive is large, so the output's hash is the record
            return {'source': item['source'].relative_to(GAME).as_posix(), 'source_sha256': sha(item['encoded'])}
        return {'source': item['source'].relative_to(KIT).as_posix(), 'source_sha256': sha(item['source'].read_bytes())}
    report = {'ok': not failures, 'design': 'docs/weapon-production.md',
              'settings': 'config/weapon-production.json (page_icons, icons, weapons[].master, dlc_textures, mounted_archives)',
              'icons': [{'name': item['name'], **source(item),
                         'texture': item['target'].relative_to(KIT).as_posix(), 'texture_sha256': sha(item['encoded'])} for item in built],
              'failures': failures}
    if not args.check:
        REPORT.write_text(json.dumps(report, indent=1) + '\n', encoding='utf-8')
    print(json.dumps({'ok': report['ok'], 'icons': len(built), 'failures': failures}, indent=1))
    return 0 if not failures else 1


if __name__ == '__main__':
    sys.exit(main())
