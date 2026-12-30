"""Export the pictures of the Stonewall headquarters and of the units' levels from their Codex masters (docs/stonewall.md).

Settings: config/stonewall-icons.json; the menus, the pages and the steps of the upgrades: config/stonewall.json. The masters stand in
design/hedgefire/stonewall/ (512 x 512, their prompts in masters.json). Written to mod/Hedgefire/Data/art/ui/ingame/stonewall/, in
the stock form of a 64 x 64 icon (scripts/rgt_icons.py):

- menu_<side>_<menu>        the plate that opens a menu of units, as drawn;
- page_<side>_<number>      the blank plate with the page's number pressed into it and a row of dots, the page's own lit;
- up_<side>_<line>_<step>   the object of an upgrade, the stock upgrade badge over its empty corner, the step's number below it;
- role_<side>_<role>        the round badge of a role;
- unit_<squad>              a unit's normal picture with a mark, where another unit of its page has the same; its sign on the map and in the
                            selection and the crew portrait are looked up by the new name and reuse the original squad's art;
- rank_<path>_<rank>        the four paths a unit's points are spent on (config/stonewall-levels.json), with the number of the rank;
- level_<level>             the sign of a unit's level, 01 to 99 (scripts/level_signs.py), uncompressed: its number and stars are a few pixels
                            wide in a match, and the stock form's blocks smeared them;
- ../mini_icons/<name>      the small pictures over a unit that is mended or helped, files of the game's Operations archive as they are.

    local\\tools\\art-venv\\Scripts\\python.exe scripts\\export-stonewall-icons.py            export and verify
    local\\tools\\art-venv\\Scripts\\python.exe scripts\\export-stonewall-icons.py --check    verify only
"""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from level_signs import sign
from rgt_icons import STOCK, archive_file, badge_layer, encode, encode_plain, fitted, from_master, reader, stock_texture
from places import GAME, KIT, SOURCE

CONFIG = json.loads((KIT / 'config/stonewall-icons.json').read_text(encoding='utf-8'))
MODE = json.loads((KIT / 'config/stonewall.json').read_text(encoding='utf-8'))
LEVELS = json.loads((KIT / 'config/stonewall-levels.json').read_text(encoding='utf-8'))
TARGET = SOURCE / 'Hedgefire/Data/art/ui/ingame' / CONFIG['folder']
SIZE, SCALE = 64, 16


def master(name: str) -> Image.Image:
    """The master with the faint haze taken away that the image model leaves on a transparent ground."""
    image = Image.open(KIT / CONFIG['masters'] / f'{name}.png').convert('RGBA')
    image.putalpha(image.getchannel('A').point(lambda v: 0 if v < 64 else min(255, round((v - 64) * 255 / 160))))
    return image


def blank() -> Image.Image:
    return Image.new('RGBA', (SIZE * SCALE, SIZE * SCALE), (0, 0, 0, 0))


def lettering(text: str, height: int) -> tuple[ImageFont.FreeTypeFont, tuple[int, int, int, int]]:
    """The font at which `text` stands `height` pixels high in the icon, and the text's box."""
    font = ImageFont.truetype(str(KIT / CONFIG['font']), height * SCALE * 10 / 7)  # its capitals are seven tenths of its size
    return font, ImageDraw.Draw(blank()).textbbox((0, 0), text, font=font)


def mark(text: str, height: int, corner: str, colour: tuple[int, int, int]) -> Image.Image:
    """A short text in a corner, light with a dark edge, as the game counts a squad's men."""
    font, box = lettering(text, height)
    x = 2 * SCALE - box[0] if 'left' in corner else (SIZE - 2) * SCALE - box[2]
    y = 2 * SCALE - box[1] if 'top' in corner else (SIZE - 2) * SCALE - box[3]
    layer = blank()
    ImageDraw.Draw(layer).text((x, y), text, font=font, fill=(0, 0, 0, 255), stroke_width=round(2.2 * SCALE), stroke_fill=(0, 0, 0, 255))
    layer = layer.filter(ImageFilter.GaussianBlur(SCALE * 0.4))
    ImageDraw.Draw(layer).text((x, y), text, font=font, fill=(*colour, 255))
    return from_master(layer, (SIZE, SIZE))


def step_number(step: int) -> Image.Image:
    return mark(str(step), CONFIG['step']['height'], 'bottom right', tuple(CONFIG['step']['colour']))


def picture_of(squad: str) -> str:
    """The picture a unit has in a normal match, from its own file."""
    script = ("const lib = require('./scripts/lib/rgd-edit'), fs = require('fs'), path = require('path'); const f = 'sbps/races/' + process.argv[1] + '.rgd'; const own = path.join(lib.source, f);"
              " const get = (t, n) => t.entries.find(e => e.name === n).value;"
              " console.log(get(get(lib.parse(fs.readFileSync(fs.existsSync(own) ? own : path.join(lib.vanilla, f))).gameData, 'squad_ui_ext'), 'icon_name'));")
    return subprocess.run(['node', '-e', script, squad], cwd=KIT, capture_output=True, text=True, check=True, stdin=subprocess.DEVNULL).stdout.strip().replace('\\', '/').lower()


def pressed(layer: Image.Image, shape: Image.Image) -> None:
    """`shape` (a mask) pressed into the plate below: dark, with a light lower edge."""
    edge = Image.new('RGBA', layer.size, (214, 208, 182, 0))
    edge.putalpha(shape.transform(shape.size, Image.Transform.AFFINE, (1, 0, 0, 0, 1, -1.2 * SCALE)).point(lambda v: v * 3 // 5))
    layer.alpha_composite(edge)
    dark = Image.new('RGBA', layer.size, (43, 42, 36, 0))
    dark.putalpha(shape)
    layer.alpha_composite(dark)


def page_number(page: int, pages: int) -> Image.Image:
    """The number of a page pressed into the plate, and a dot for each page below it, its own light."""
    layer, middle = blank(), SIZE * SCALE // 2
    font, box = lettering(str(page), CONFIG['page']['height'])
    shape = Image.new('L', layer.size, 0)
    ImageDraw.Draw(shape).text((middle - (box[0] + box[2]) // 2, 11 * SCALE - box[1]), str(page), font=font, fill=255)
    pressed(layer, shape)
    for number in range(1, pages + 1):
        x, y, radius = middle + round((number - (pages + 1) / 2) * 7.5 * SCALE), 49 * SCALE, round(2.3 * SCALE)
        dot = Image.new('L', layer.size, 0)
        ImageDraw.Draw(dot).ellipse((x - radius, y - radius, x + radius, y + radius), fill=255)
        pressed(layer, dot)
        if number == page:
            ImageDraw.Draw(layer).ellipse((x - radius + 4, y - radius + 4, x + radius - 4, y + radius - 4), fill=(244, 232, 190, 255))
    return from_master(layer, (SIZE, SIZE))


def plate(name: str) -> Image.Image:
    return from_master(Image.open(KIT / CONFIG['masters'] / f'{name}.png').convert('RGBA').resize((SIZE * 8, SIZE * 8), Image.Resampling.LANCZOS), (SIZE, SIZE))


def unit_art() -> dict[Path, bytes]:
    out = {}
    for squad in CONFIG['marks']['units']:
        original = picture_of(squad).split('/')[-1]
        marked = 'unit_' + squad.split('/')[-1]
        # Only soldiers use a separate portrait texture. Vehicles show their model.
        for kind in (('symbol', 'portrait') if '/soldiers/' in squad else ('symbol',)):
            name = f'{kind}s/{original}_{kind}'
            own = TARGET.parent / f'{name}.rgt'
            target = TARGET.parent / f'{kind}s/{marked}_{kind}.rgt'
            out[target] = (own if own.is_file() else stock_texture(name)).read_bytes()
    return out


def small_pictures() -> dict[Path, bytes]:
    spec, out = CONFIG['small'], {}
    for name in spec['names']:
        data = archive_file(GAME / spec['archive'], f'art/ui/ingame/{name}.rgt')
        if data is None:
            raise SystemExit(f"{name}: not in {spec['archive']}")
        out[TARGET.parent / f'{name}.rgt'] = data
    return out


def pictures() -> dict[str, Image.Image]:
    """Every icon by its name."""
    stock_texture(CONFIG['badge']['source'])
    badge, boxes, out = badge_layer(STOCK, CONFIG['badge']), CONFIG['boxes'], {}
    for side, spec in MODE['sides'].items():
        for menu in MODE['menus']:
            out[f'menu_{side}_{menu["id"]}'] = plate(f'menu_{side}_{menu["id"]}')
        pages = max(len(menu['pages']) for menu in MODE['menus'])
        for page in range(1, pages + 1):
            out[f'page_{side}_{page}'] = plate(f'menu_{side}_blank')
            out[f'page_{side}_{page}'].alpha_composite(page_number(page, pages))
        steps = {'capacity': len(MODE['capacity']['prices']), 'arsenal': len(spec['arsenal'])}
        steps.update({line: len(settings['prices']) for table in (MODE['lines'], MODE['ladders']) for line, settings in table.items() if line != 'note'})
        for line, count in steps.items():
            subject = fitted(master(f'up_{side}_{line}'), boxes['up'])
            subject.alpha_composite(badge)
            for step in range(1, count + 1):
                out[f'up_{side}_{line}_{step}'] = subject.copy()
                out[f'up_{side}_{line}_{step}'].alpha_composite(step_number(step))
        for role in MODE['roles']['list']:
            out[f'role_{side}_{role["id"]}'] = fitted(master(f'role_{side}_{role["id"]}'), boxes['role'])
    for squad, (text, corner) in CONFIG['marks']['units'].items():
        icon = picture_of(squad)
        own = TARGET.parent / f'{icon}.rgt'
        image = reader['decode'](own if own.is_file() else stock_texture(icon)).convert('RGBA')
        image.alpha_composite(mark(text, CONFIG['marks']['height'], corner, (255, 255, 255)))
        out[f'unit_{squad.split("/")[-1]}'] = image
    for path in LEVELS['paths']:
        subject = fitted(master(f'rank_{path["id"]}'), boxes['rank'])
        for rank in range(1, LEVELS['path_ranks'] + 1):
            out[f'rank_{path["id"]}_{rank}'] = subject.copy()
            out[f'rank_{path["id"]}_{rank}'].alpha_composite(step_number(rank))
    return out


def level_signs() -> dict[str, Image.Image]:
    return {f'level_{level:02d}': sign(level, LEVELS['sign'], LEVELS['ranks'], str(KIT / CONFIG['font'])) for level in range(1, LEVELS['last'] + 1)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--check', action='store_true', help='verify only')
    args = parser.parse_args(argv)
    template, failures, wanted, signs = stock_texture(CONFIG['template']), [], pictures(), level_signs()
    TARGET.mkdir(parents=True, exist_ok=True)
    wanted |= signs
    for name, image in wanted.items():
        target = TARGET / f'{name}.rgt'
        encoded, expected = (encode_plain(image, f'{CONFIG["folder"]}/{name}'), image) if name in signs else encode(image, template)
        if not args.check:
            target.write_bytes(encoded)
        if not target.is_file() or target.read_bytes() != encoded:
            failures.append(f'{name} differs from the export')
        elif reader['decode'](target).convert('RGBA').tobytes() != expected.tobytes():
            failures.append(f'{name} does not decode to the exported pixels')
    for target, wanted_bytes in (unit_art() | small_pictures()).items():
        if not args.check:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(wanted_bytes)
        if not target.is_file() or target.read_bytes() != wanted_bytes:
            failures.append(f'{target.stem} differs from the file it copies')
    for file in sorted(TARGET.glob('*.rgt')):
        if file.stem not in wanted:
            if args.check:
                failures.append(f'{file.stem} is asked for by nothing')
            else:
                file.unlink()
    if failures:
        print('\n'.join(f'FAIL {failure}' for failure in failures[:30]))
        return 1
    print(json.dumps({'ok': True, 'icons': len(wanted), 'folder': TARGET.relative_to(KIT).as_posix()}))
    return 0


if __name__ == '__main__':
    sys.exit(main())
