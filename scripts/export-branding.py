"""Export the approved Hedgefire artwork into lossless CoH texture variants and title logos.

Run with the art environment: tools\\art-venv\\Scripts\\python.exe scripts\\export-branding.py
Masters live in design/hedgefire/ (see its README); outputs go to workspace/Hedgefire/.
"""
import hashlib
import json
from pathlib import Path
import runpy
import struct
from PIL import Image, ImageFilter, ImageOps

from branding import TITLE_LOGOS

KIT = Path(__file__).resolve().parents[1]
ROOT = KIT / 'workspace' / 'Hedgefire'
DESIGN = KIT / 'design' / 'hedgefire'
TITLE_DIR = DESIGN / 'wordmark'
STUDIO_MARK = DESIGN / 'alyngame' / 'alyngame-mark.png'
TEMPLATES = KIT / 'reference' / 'ui-originals' / 'Engine' / 'art' / 'ui' / 'textures' / 'textures_fe'
LAYOUT_REVISION = 6
# Centre the two marks below the faces. Tuples are (top, max width, max height) fractions.
LOADING_TITLE = (0.423, 0.57, 0.214)
LOADING_STUDIO = (0.663, 0.149, 0.047)
LOADING_UI_TOP = 0.73
# Darken the map under the engine's progress bar and legal copy while keeping its texture visible.
SCRIM_START, SCRIM_FULL, SCRIM_ALPHA, SCRIM_COLOUR = 0.64, 0.76, 0.34, (16, 13, 10)
reader = runpy.run_path(str(KIT / 'scripts' / 'preview-rgt.py'))


def render(image, size):
    return ImageOps.fit(image.convert('RGBA'), size, method=Image.Resampling.LANCZOS)


def trimmed(image):
    image = image.convert('RGBA')
    return image.crop(image.getchannel('A').getbbox())


def with_halo(mark, radius, opacity):
    """The mark on a transparent margin with a soft black halo behind it, like the stock logos have."""
    pad = max(1, round(radius * 3))
    layer = Image.new('RGBA', (mark.width + 2 * pad, mark.height + 2 * pad), (0, 0, 0, 0))
    layer.alpha_composite(mark, (pad, pad))
    shadow = Image.new('RGBA', layer.size, (0, 0, 0, 0))
    blurred = layer.getchannel('A').filter(ImageFilter.GaussianBlur(radius)).point(lambda a: round(a * opacity))
    shadow.putalpha(blurred)
    return Image.alpha_composite(shadow, layer), pad


def fit(mark, width, height):
    scale = min(width / mark.width, height / mark.height)
    return mark.resize((max(1, round(mark.width * scale)), max(1, round(mark.height * scale))), Image.Resampling.LANCZOS)


def compose_title():
    """Set the original title lettering above the Hedgefire edition lettering."""
    with Image.open(TITLE_DIR / 'company-of-heroes.png') as source:
        game = trimmed(source)
    with Image.open(TITLE_DIR / 'wordmark.png') as source:
        edition = fit(trimmed(source), game.width * 0.66, game.height * 0.78)
    edition_top = game.height + round(game.height * 0.18)
    title = Image.new('RGBA', (game.width, edition_top + edition.height))
    title.alpha_composite(game)
    title.alpha_composite(edition, ((title.width - edition.width) // 2, edition_top))
    title.save(TITLE_DIR / 'title-lockup.png', optimize=True)
    return title


def scrim(size):
    width, height = size
    ramp = [0 if y < SCRIM_START * height else round(255 * SCRIM_ALPHA * min(1.0, (y - SCRIM_START * height) / ((SCRIM_FULL - SCRIM_START) * height)))
            for y in range(height)]
    alpha = Image.new('L', (1, height))
    alpha.putdata(ramp)
    layer = Image.new('RGBA', size, SCRIM_COLOUR + (0,))
    layer.putalpha(alpha.resize(size))
    return layer


def loading_composition(scene, wordmark, studio):
    canvas = scene.convert('RGBA')
    canvas.alpha_composite(scrim(canvas.size))
    for artwork, (top, width, height) in [(wordmark, LOADING_TITLE), (studio, LOADING_STUDIO)]:
        mark = fit(artwork, canvas.width * width, canvas.height * height)
        layer, pad = with_halo(mark, radius=mark.height * 0.065, opacity=0.72)
        y = round(canvas.height * top) - pad
        if layer.width > min(canvas.width, canvas.height * 4 / 3) or y + layer.height > canvas.height * LOADING_UI_TOP:
            raise ValueError('Loading marks must fit the 4:3 crop and stay above the engine loading text')
        canvas.alpha_composite(layer, ((canvas.width - layer.width) // 2, y))
    return canvas


def title_logo(wordmark, size):
    width, height = size
    small = height < 64
    mark = fit(wordmark, width * (0.96 if small else 0.86), height * (0.86 if small else 0.62))
    layer, pad = with_halo(mark, radius=max(1.0, mark.height * 0.06), opacity=0.8)
    canvas = Image.new('RGBA', size, (0, 0, 0, 0))
    canvas.alpha_composite(layer, ((width - mark.width) // 2 - pad, (height - mark.height) // 2 - pad))
    return canvas


def encode_rgt(image, template):
    """Keep the original single-image Chunky structure; replace only raw pixels."""
    data = bytearray(template.read_bytes())
    attrs = [struct.unpack_from('<III', payload) for tag, _, payload in reader['chunks'](data) if tag == 'DATAATTR']
    if len(attrs) != 1:
        raise ValueError(f'Expected a single raw image: {template}')
    _, width, height = attrs[0]
    pixels = render(image, (width, height)).transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes('raw', 'BGRA')
    found = []

    def visit(start, end):
        while start < end:
            tag = bytes(data[start:start + 8])
            version, size, name_length = struct.unpack_from('<III', data, start + 8)
            body = start + 28 + name_length
            stop = body + size
            if stop > end:
                raise ValueError('Invalid Chunky bounds')
            if tag.startswith(b'FOLD'):
                visit(body, stop)
            elif tag == b'DATADATA' and version == 1 and size == len(pixels):
                found.append((body, stop))
            start = stop

    visit(36, len(data))
    if len(found) != 1:
        raise ValueError(f'Expected exactly one pixel payload: {template}')
    start, stop = found[0]
    data[start:stop] = pixels
    return bytes(data), (width, height)


def write_rgt(image, template, relative):
    data, size = encode_rgt(image, template)
    target = ROOT / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    if reader['decode'](target).tobytes() != render(image, size).tobytes():
        raise ValueError(f'Pixel roundtrip failed: {relative}')
    return data, size


def build():
    (ROOT / 'Branding').mkdir(parents=True, exist_ok=True)
    wordmark = compose_title()
    with Image.open(STUDIO_MARK) as source:
        studio = trimmed(source)
    catalog = {'version': 1, 'layout_revision': LAYOUT_REVISION, 'brand': 'Hedgefire',
               'selection': 'independent per launch, no immediate repeat', 'surfaces': {}}
    loading_aliases = sorted(p.name for p in TEMPLATES.glob('bkg_app*.rgt'))
    menu_aliases = sorted(p.name for p in TEMPLATES.glob('bkg_mainmenu*.rgt') if '_color_' not in p.name)
    menu_aliases.append('fe_mainmenu_splash.rgt')
    # FEMovie owns the live product background in this installed frontend.
    menu_aliases.extend(['bkg_coh.rgt', 'bkg_cxp1.rgt', 'bkg_cxp2.rgt'])
    for surface, aliases in [('loading', loading_aliases), ('menu', menu_aliases)]:
        targets = [{'path': 'Data/art/ui/textures/textures_fe/' + name,
                    'asset': 'standard' if name in ('bkg_mainmenu.rgt', 'bkg_application_loading_screen.rgt') else 'wide'} for name in aliases]
        if surface == 'loading':
            targets.append({'path': 'Data/scenarios/default_loadscreen.tga', 'asset': 'scenario'})
        else:
            targets.append({'path': 'Data/art/ui/textures/hedgefire/menu.rgt', 'asset': 'wide'})
        variants = {}
        for variant in 'abc':
            assets = {}
            with Image.open(DESIGN / surface / f'{surface}-{variant}.png') as master:
                image = loading_composition(master, wordmark, studio) if surface == 'loading' else master.convert('RGBA')
            for aspect, template in [('wide', 'bkg_app_loading_wide_2134x1200_tov.rgt' if surface == 'loading' else 'bkg_mainmenu_wide_2134x1200.rgt'),
                                     ('standard', 'bkg_application_loading_screen.rgt' if surface == 'loading' else 'bkg_mainmenu.rgt')]:
                relative = f'Branding/{surface}-{variant}-{aspect}.rgt'
                data, size = write_rgt(image, TEMPLATES / template, relative)
                assets[aspect] = {'path': relative, 'sha256': hashlib.sha256(data).hexdigest(), 'width': size[0], 'height': size[1]}
            if surface == 'loading':
                relative = f'Branding/loading-{variant}-scenario.tga'
                render(image, (2134, 1200)).convert('RGB').save(ROOT / relative, format='TGA')
                with Image.open(ROOT / relative) as decoded:
                    if decoded.tobytes() != render(image, (2134, 1200)).convert('RGB').tobytes():
                        raise ValueError(f'TGA pixel roundtrip failed: {relative}')
                assets['scenario'] = {'path': relative, 'sha256': hashlib.sha256((ROOT / relative).read_bytes()).hexdigest(), 'width': 2134, 'height': 1200}
            variants[variant] = assets
        catalog['surfaces'][surface] = {'variants': variants, 'targets': targets}
    (ROOT / 'Branding' / 'catalog.json').write_text(json.dumps(catalog, indent=2) + '\n', encoding='utf-8')
    for name in TITLE_LOGOS:
        template = TEMPLATES / f'{name}.rgt'
        _, attr_width, attr_height = [struct.unpack_from('<III', p) for t, _, p in reader['chunks'](template.read_bytes()) if t == 'DATAATTR'][0]
        write_rgt(title_logo(wordmark, (attr_width, attr_height)), template, f'Data/art/ui/textures/textures_fe/{name}.rgt')
    empty_path = ROOT / 'Data/art/ui/textures/hedgefire/empty.rgt'
    empty_path.parent.mkdir(parents=True, exist_ok=True)
    empty, _ = encode_rgt(Image.new('RGBA', (4, 4), (0, 0, 0, 0)), TEMPLATES / 'bkg_mainmenu_wide_2134x1200.rgt')
    empty_path.write_bytes(empty)
    if reader['decode'](empty_path).getextrema()[3] != (0, 0):
        raise ValueError('The old portrait suppression texture must be fully transparent')
    for name in ['fe_brits', 'fe_usa', 'fe_german', 'fe_dlc2_usa', 'fe_dlc3_german', 'fe_character_tov']:
        alias = ROOT / 'Data/art/ui/textures/textures_fe' / (name + '.rgt')
        alias.parent.mkdir(parents=True, exist_ok=True)
        alias.write_bytes(empty)
    (KIT / 'reports' / 'branding-update-pending.json').write_text(json.dumps({
        'layout_revision': LAYOUT_REVISION, 'reason': 'Company of Heroes title with the Hedgefire edition beneath it',
        'source_catalog_sha256': hashlib.sha256((ROOT / 'Branding/catalog.json').read_bytes()).hexdigest(),
        'apply_when': 'Next launcher run, after all Company of Heroes instances close'
    }, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'variants': 6, 'exported_assets': 15, 'title_logos': len(TITLE_LOGOS),
                      'active_target_paths': sum(len(x['targets']) for x in catalog['surfaces'].values()), 'pixel_roundtrips': 'passed'}, indent=2))


if __name__ == '__main__':
    build()
