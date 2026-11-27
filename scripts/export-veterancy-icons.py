"""Export the five-star veterancy textures from their Codex masters (docs/veterancy.md).

Masters and their prompts are in design/hedgefire/veterancy/ (`<name>.png`, `<name>.json`). The list
of textures comes from config/veterancy.json: the rank 4 and 5 textures above the heads, on the
panel and in the rank-up message, and the level 4 and 5 buttons of the Kampfkraft purchases and the
Panzer Elite paths.

Codex drew each master by editing the family's stock rank 3 (enlarged, centred on a square canvas),
with ranks 1 and 2 as references. Each texture is written in the stock form of its family: the
family's rank 3 (level 3) texture is the template, so the size, the DXT5 format and the chunk layout
stay stock and only the pixels change. How a master becomes a texture depends on the family:

- compose (the panel marks, the Panzer Elite diamonds, the rank-up diamonds): the stock ranks 2 and
  3 are copies of the rank-1 mark on a fixed lattice (the infantry marks exactly; the diamonds up
  to compression noise). The export reads the arrangement Codex drew (where its marks are), snaps it
  to that lattice, and draws the stock rank-1 mark there, so the new ranks are pixel for pixel of
  the family. Rows of marks are centred, as rank 3's row is. The Panzer Elite dots above the heads
  have no master: their dots stand where the same rank's Panzer Elite diamonds do.
- stack (the officers' panel chevrons): Codex's masters show the stack growing by one chevron below
  per rank, but its pixels left the stack's ends open and lost the dark lines between chevrons (in
  rank 5 it drew finer than the texture grid). The stock stack grows that way too: the export
  extends the stock rank 3, repeating the band above row 51 three rows lower per rank (the rule that
  comes closest to turning the stock rank 2 into rank 3), so every pixel is of the family.
- fit (the US rank-up badge): each rank is its own drawing, so the master is used as drawn: Codex
  draws clean pixel art whose blocks are close to, but not exactly, 1/64 of the canvas. The export
  fits the block size and phase that put grid lines on the drawing's colour edges, samples the
  centre of every block and maps each colour to the nearest colour of the stock ranks 1 to 3.
- Rank-up messages also get the family's frame and glow: the image tool returns only opaque or
  transparent pixels, so Codex draws the marks alone. The US badge's black frame is 3 pixels where
  Codex draws 1, so 2 are added; the glow is a blur of the badge's silhouette whose radius and
  strength are fitted to the stock rank 3's glow at export time.
- kampfkraft (the Kampfkraft buttons): Codex's designs set the layout (five diamonds, three over
  two, level 4 with the last one empty); the pixels are the stock diamond's. The export reads the
  stock diamond, filled and empty, from the vehicle buttons (whose picture stays clear of the
  diamonds), lifts the three stock diamonds off the group's level-3 button, and draws the five on the
  stock diamonds' own lattice, shrunk to two thirds so they stay left of the upgrade badge. All four
  groups get the same marks. (Sampling Codex's own pixels, the first build's way, gave each group
  differently jagged diamonds, which the user saw in game on 2026-11-27.)
- numeral (the Panzer Elite path buttons): IV and V in the stock numeral's own pixels: the I is the
  stock I, and the V is two stock I tops whose stems step inward and meet in a point on the I's
  baseline, with the I's bottom edge and shadow under it. The stock III is lifted off the level-3
  button with the level-1 button, which shows the same picture without it.
Buttons keep every DXT block outside the box of their marks byte for byte.
Every texture is then placed on its family's stock anchor (rank 3's top line, left edge or centre),
and compressed block by block with Pillow's DXT5 encoder or a direct one, whichever is closer.

  tools\\art-venv\\Scripts\\python.exe scripts\\export-veterancy-icons.py            export and verify
  tools\\art-venv\\Scripts\\python.exe scripts\\export-veterancy-icons.py --check    verify only
  ... --sheet DIR    also write review sheets (stock ranks beside the new ones) into DIR
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import runpy
import struct
import sys
import zlib

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageStat

KIT = Path(__file__).resolve().parents[1]
STOCK = KIT / 'reference/ui-originals/WW2Art/art/ui/ingame'
TARGET = KIT / 'workspace/Hedgefire/Data/art/ui/ingame'
MASTERS = KIT / 'design/hedgefire/veterancy'
REPORT = KIT / 'reports/veterancy-icons.json'
reader = runpy.run_path(str(KIT / 'scripts/preview-rgt.py'))

# Lattices (pitch, half step, row step) in texture pixels, measured on the stock ranks: the marks
# of the infantry and vehicle rows are 12 and 22 pixels apart; the Panzer Elite diamonds of rank 3
# sit at (23, 43), (33, 43) and (28, 48); the rank-up diamonds of rank 3 at (21, 20), (33, 20) and
# (27, 27).
FAMILIES = [
    {'pattern': r'odds/veterancy_generic_lv([45])', 'template': 'odds/veterancy_generic_lv3', 'way': 'compose',
     'lattice': (12, 0, 1), 'anchor': 'top-centre', 'floor': 128},
    {'pattern': r'odds/veterancy_gnrc_vehicle_lv([45])', 'template': 'odds/veterancy_gnrc_vehicle_lv3', 'way': 'compose',
     'lattice': (22, 0, 1), 'anchor': 'top-centre', 'floor': 128},
    {'pattern': r'odds/veterancy_axis_taskbar_0([45])', 'template': 'odds/veterancy_axis_taskbar_03', 'way': 'compose',
     'lattice': (10, 5, 5), 'anchor': 'top-centre', 'floor': 1},
    # The Panzer Elite dots above the heads (hidden in game, as the stock ranks' are): no master of
    # their own; the dots stand as the diamonds of the same rank do (a square, a die). Stock rank 3's
    # dots sit at (3.5, 2), (11.5, 2) and (7.5, 6).
    {'pattern': r'odds/veterancy_axis_([45])', 'template': 'odds/veterancy_axis_3', 'way': 'compose',
     'master': 'odds/veterancy_axis_taskbar_0{rank}', 'lattice': (8, 4, 4), 'anchor': 'top-centre', 'floor': 1},
    {'pattern': r'odds/veterancy_kicker_axis_([45])', 'template': 'odds/veterancy_kicker_axis_3', 'way': 'compose',
     'lattice': (12, 6, 7), 'anchor': 'centre', 'floor': 250, 'glow': True},
    {'pattern': r'odds/veterancy_allies_taskbar_0([45])', 'template': 'odds/veterancy_allies_taskbar_03', 'way': 'stack',
     'cut': 51, 'step': 3},
    # The US badge: Codex's badge with its 1-pixel outline is about 23 pixels wide (the stock
    # badge, 27, less two 3-pixel frames plus two 1-pixel outlines); 2 pixels of frame are added.
    {'pattern': r'odds/veterancy_kicker_allies_([45])', 'template': 'odds/veterancy_kicker_allies_3', 'way': 'fit',
     'width': 23, 'frame': 2, 'anchor': 'centre', 'glow': True},
    # Buttons: `box` holds every pixel the new marks change (the DXT blocks outside it stay stock):
    # the Kampfkraft diamonds above the unit, with the faint halo of the stock lower diamond and the
    # tail of the new upper-right diamond's shadow on the upgrade badge's edge (column 41, inside
    # the same DXT block column as 40); the path numeral, whose IV reaches two columns left of III.
    {'pattern': r'research/icon_research_axis_(?:inf|support|vehicle|tank)_vet_([45])', 'way': 'kampfkraft', 'box': (0, 0, 44, 40)},
    {'pattern': r'upgrades/icon_upgrade_pnze_(?:offense|defense)_0([45])', 'way': 'numeral', 'box': (36, 0, 64, 20)},
]

# The stock Kampfkraft diamonds: centres (pixel-corner coordinates) of the two upper diamonds and
# the lower one, 18 apart and 9 across and down (measured by alignment on the vehicle buttons). A
# diamond with its dark halo reaches 10.5 (diamond metric) and trails a drop shadow 3 down-right.
DIAMONDS = {'upper-left': (14.0, 14.0), 'upper-right': (32.0, 14.0), 'lower': (23.0, 23.0)}
DIAMOND_HALF = 11
DIAMOND_REACH = 10.5
DIAMOND_SHADOW = 3
# On the vehicle buttons the picture starts at row 30 and the upgrade badge at column 41.
DIAMOND_CLEAN = (41, 30)
# Levels 4 and 5: five diamonds on the stock lattice, three over two (Codex's layout), shrunk to two
# thirds so the row of three ends where the stock upper-right diamond does; the first centre keeps
# the stock upper row's top line. Level 4 leaves the last one (lower right) empty.
FIVE = [(0, 0), (18, 0), (36, 0), (9, 9), (27, 9)]
FIVE_SCALE = 2 / 3
FIVE_FIRST_CENTRE = (10.0, 11.5)
# The stock marks are lifted off where they cover them; the picture's own pixels stay. Their halo's
# outer ring (alpha 32 at most, up to 4 past the reach; the sprite cannot hold it, as no placement
# shows it clear of the others) is cleared too, left of the badge, except within LIFT_KEEP pixels of
# the picture's opaque body, where faint pixels are the picture's own soft shadow.
LIFT_WIDEN = 4
LIFT_FAINT = 32
LIFT_KEEP = 2

# Path buttons: the stock numeral I stands in columns 52-59, rows 4-18 of the level-1 button,
# right-aligned on column 59, as II and III are.
NUMERAL_I = (52, 4, 60, 19)
NUMERAL_CLEAR = (36, 0, 64, 19)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def texture_names() -> list[str]:
    config = json.loads((KIT / 'config/veterancy.json').read_text(encoding='utf-8'))
    names = [name for pair in config['textures'].values() for name in pair]
    names += [f"{group['icon']}_{level}".replace('\\', '/') for group in config['purchases']['groups'].values() for level in (4, 5)]
    names += [f"{icon}_0{level}".replace('\\', '/') for icon in config['paths']['icons'].values() for level in (4, 5)]
    return names


def family_of(name: str) -> dict:
    for family in FAMILIES:
        match = re.fullmatch(family['pattern'], name)
        if match:
            # A button's template is the same button at level 3.
            template = family.get('template') or re.sub(r'_(0?)[45]$', lambda m: f'_{m.group(1)}3', name)
            found = {**family, 'template': template, 'rank': int(match.group(1))}
            if 'master' in family:
                found['master'] = family['master'].format(rank=found['rank'])
            return found
    raise ValueError(f'No family for {name}')


def stock(name: str) -> Image.Image:
    return reader['decode'](STOCK / (name + '.rgt')).convert('RGBA')


def ranks_1_to_3(template: str) -> list[Image.Image]:
    return [stock(re.sub(r'3$', str(level), template)) for level in (1, 2, 3)]


def solid_box(image: Image.Image, floor: int = 128):
    return image.getchannel('A').point(lambda a: 255 if a >= floor else 0).getbbox()


def only_opaque(image: Image.Image, floor: int) -> Image.Image:
    clear = Image.new('RGBA', image.size, (0, 0, 0, 0))
    return Image.composite(image, clear, image.getchannel('A').point(lambda a: 255 if a >= floor else 0))


def component_boxes(image: Image.Image, minimum: int) -> list[tuple[int, int, int, int]]:
    """Bounding boxes of the 4-connected opaque regions of at least `minimum` pixels."""
    width, height = image.size
    alpha = list(image.getchannel('A').get_flattened_data())
    seen = bytearray(width * height)
    boxes = []
    for start in range(width * height):
        if alpha[start] < 128 or seen[start]:
            continue
        seen[start] = 1
        stack, area = [start], 0
        left, top, right, bottom = width, height, 0, 0
        while stack:
            index = stack.pop()
            area += 1
            x, y = index % width, index // width
            left, top, right, bottom = min(left, x), min(top, y), max(right, x), max(bottom, y)
            for neighbour, ok in ((index + 1, x + 1 < width), (index - 1, x > 0), (index + width, y + 1 < height), (index - width, y > 0)):
                if ok and not seen[neighbour] and alpha[neighbour] >= 128:
                    seen[neighbour] = 1
                    stack.append(neighbour)
        if area >= minimum:
            boxes.append((left, top, right + 1, bottom + 1))
    return boxes


def palette_of(images: list[Image.Image], floor: int) -> list[tuple[int, int, int]]:
    return sorted({p[:3] for image in images for p in image.get_flattened_data() if p[3] >= floor})


def snap(image: Image.Image, palette) -> Image.Image:
    """Hard alpha and the nearest family colour for every opaque pixel."""
    pixels = []
    for r, g, b, a in image.get_flattened_data():
        if a < 128:
            pixels.append((0, 0, 0, 0))
            continue
        pixels.append(min(palette, key=lambda c: (c[0] - r) ** 2 + (c[1] - g) ** 2 + (c[2] - b) ** 2) + (255,))
    result = Image.new('RGBA', image.size)
    result.putdata(pixels)
    return result


def place(drawing: Image.Image, anchor: str, reference: Image.Image) -> tuple[Image.Image, list[int]]:
    """`drawing` on a canvas of the reference's size, on the reference's anchor."""
    old = solid_box(reference)
    x = old[0] if anchor == 'top-left' else round((old[0] + old[2]) / 2 - drawing.width / 2)
    y = round((old[1] + old[3]) / 2 - drawing.height / 2) if anchor == 'centre' else old[1]
    assert 0 <= x and 0 <= y and x + drawing.width <= reference.width and y + drawing.height <= reference.height, \
        f'The drawing ({drawing.width} x {drawing.height}) does not fit at {x}, {y}'
    canvas = Image.new('RGBA', reference.size, (0, 0, 0, 0))
    canvas.alpha_composite(drawing, (x, y))
    return canvas, [x, y]


def compose(master: Image.Image, family: dict, ranks: list[Image.Image]) -> tuple[Image.Image, dict]:
    """The stock rank-1 mark drawn on the family lattice where Codex placed its marks. A family
    with a `master` of another family's texture (the Panzer Elite dots) takes its marks' lattice
    points from that master, read on that family's lattice."""
    source = family_of(family['master']) if 'master' in family else family
    cells = lattice_cells(master, source, max(stock(source['template']).size))
    pitch, half, row = family['lattice']
    element = only_opaque(ranks[0], family['floor']).crop(solid_box(ranks[0], family['floor']))
    if not half:
        return row_of_marks(len(cells), element, pitch, ranks, cells)
    positions = [(i * pitch + j * half, j * row) for i, j in sorted(cells, key=lambda c: (c[1], c[0]))]
    left, top = min(p[0] for p in positions), min(p[1] for p in positions)
    width = max(p[0] for p in positions) - left + element.width
    height = max(p[1] for p in positions) - top + element.height
    group = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    for x, y in positions:
        group.alpha_composite(element, (x - left, y - top))
    canvas, at = place(group, family['anchor'], ranks[2])
    return canvas, {'lattice_points': sorted(cells), 'at': at}


def lattice_cells(master: Image.Image, family: dict, side: int) -> set[tuple[int, int]]:
    """The lattice points (column, row) of the marks Codex drew in `master`, a drawing of one of
    `family`'s textures (`side` pixels across)."""
    scale = master.width / side
    marks = only_opaque(master, 250 if family.get('glow') else 128)
    boxes = component_boxes(marks, minimum=int((scale * 2) ** 2))
    assert len(boxes) == family['rank'], f"{len(boxes)} marks in the master, rank {family['rank']}"
    centres = [((b[0] + b[2]) / 2 / scale, (b[1] + b[3]) / 2 / scale) for b in boxes]
    pitch, half, row = family['lattice']
    # Rows of marks in Codex's drawing, top first. Each row goes on the next lattice row of its
    # kind: tucked (half a pitch across from the top row, like rank 3's lower diamond) on an odd
    # row, aligned on an even one. Codex's own row spacing is not kept.
    rows: list[list[tuple[float, float]]] = []
    for centre in sorted(centres, key=lambda c: c[1]):
        if rows and abs(centre[1] - rows[-1][0][1]) < pitch / 3:
            rows[-1].append(centre)
        else:
            rows.append([centre])
    origin = min(rows[0], key=lambda c: c[0])
    cells, j = set(), -1
    for marks_in_row in rows:
        offsets = [(cx - origin[0]) / pitch for cx, _ in marks_in_row]
        tucked = sum(abs(o - round(o)) for o in offsets) / len(offsets) > 0.25
        j += 1
        if half and j % 2 != int(tucked):
            j += 1
        for cx, _ in marks_in_row:
            cells.add((round((cx - origin[0] - j * half) / pitch), j if half else 0))
    assert len(cells) == len(centres), f'Two marks fall on one lattice point: {sorted(cells)}'
    return cells


def row_of_marks(count: int, element: Image.Image, pitch: int, ranks: list[Image.Image], cells) -> tuple[Image.Image, dict]:
    """A row of `count` marks in the span of rank 3's row. The panel draws the strip over the unit's
    badge, and rank 3's three marks already fill its width: a wider row hung past the badge in game
    (run 20261126T224741Z). So the marks narrow, keeping their frame and losing fill columns from
    the middle, with the widest marks that leave at least one pixel between them."""
    span = solid_box(ranks[2])
    room = span[2] - span[0]
    gap = pitch - element.width
    if count * element.width + (count - 1) * gap <= room:
        width = element.width
    else:
        width = max(w for w in range(3, element.width + 1) if count * w + (count - 1) <= room)
        gap = (room - count * width) // (count - 1)
    middle = element.width // 2
    cut = element.width - width
    mark = Image.new('RGBA', (width, element.height), (0, 0, 0, 0))
    mark.paste(element.crop((0, 0, middle - cut // 2 - cut % 2, element.height)), (0, 0))
    mark.paste(element.crop((middle + cut // 2, 0, element.width, element.height)), (middle - cut // 2 - cut % 2, 0))
    total = count * width + (count - 1) * gap
    left = span[0] + (room - total) // 2
    canvas = Image.new('RGBA', ranks[2].size, (0, 0, 0, 0))
    for index in range(count):
        canvas.alpha_composite(mark, (left + index * (width + gap), span[1]))
    return canvas, {'lattice_points': sorted(cells), 'mark': [width, element.height], 'gap': gap, 'at': [left, span[1]]}


def edge_strength(image: Image.Image, box, axis: int) -> list[int]:
    """For each column (axis 0) or row (axis 1) boundary, how many pixels change colour across it."""
    pixels = image.load()
    left, top, right, bottom = box
    size = image.size[axis]
    strength = [0] * (size + 1)
    outer = range(top, bottom) if axis == 0 else range(left, right)
    inner = range(left + 1, right) if axis == 0 else range(top + 1, bottom)
    for a in outer:
        for b in inner:
            p, q = (pixels[b - 1, a], pixels[b, a]) if axis == 0 else (pixels[a, b - 1], pixels[a, b])
            if sum(abs(p[c] - q[c]) for c in range(4)) > 60:
                strength[b] += 1
    return strength


def fit_grid(strength: list[int], low: int, high: int, guess: float, spread: float = 0.1) -> tuple[float, float]:
    """The block size (within `spread` of `guess`) and phase whose grid lines catch the most edge
    strength per line between `low` and `high`."""
    best = None
    step = guess * (1 - spread)
    while step <= guess * (1 + spread):
        phase = 0.0
        while phase < step:
            lines = [round(low + phase + k * step) for k in range(int((high - low) / step) + 2)]
            lines = [x for x in lines if low <= x <= high]
            score = sum(strength[x] for x in lines) / max(1, len(lines))
            if best is None or score > best[0]:
                best = (score, step, low + phase)
            phase += 0.25
        step += 0.01
    return best[1], best[2]


def fit(master: Image.Image, family: dict, ranks: list[Image.Image]) -> tuple[Image.Image, dict]:
    """Codex's drawing at texture resolution, on its own fitted grid, in the family's colours."""
    marks = only_opaque(master, 250 if family.get('glow') else 128)
    box = solid_box(marks)
    guess = (box[2] - box[0]) / family['width']
    step_x, phase_x = fit_grid(edge_strength(marks, box, 0), box[0], box[2], guess)
    # Codex's blocks are square: the rows take the columns' block size (within 1 %), only their
    # phase is fitted (a free vertical fit drifted on the stepped chevrons and mixed rows).
    step_y, phase_y = fit_grid(edge_strength(marks, box, 1), box[1], box[3], step_x, spread=0.01)
    columns = [phase_x + (k + 0.5) * step_x for k in range(-1, int((box[2] - phase_x) / step_x) + 1)]
    rows = [phase_y + (k + 0.5) * step_y for k in range(-1, int((box[3] - phase_y) / step_y) + 1)]
    columns = [x for x in columns if box[0] <= x < box[2]]
    rows = [y for y in rows if box[1] <= y < box[3]]
    drawing = Image.new('RGBA', (len(columns), len(rows)))
    for j, y in enumerate(rows):
        for i, x in enumerate(columns):
            drawing.putpixel((i, j), marks.getpixel((int(x), int(y))))
    floor = 250 if family.get('glow') else 128
    drawing = snap(drawing, palette_of(ranks, floor))
    drawing = drawing.crop(solid_box(drawing))
    if family.get('frame'):
        drawing = framed(drawing, family['frame'])
    canvas, at = place(drawing, family['anchor'], ranks[2])
    return canvas, {'block': [round(step_x, 2), round(step_y, 2)], 'drawing': list(drawing.size), 'at': at}


def diamond_metric(x: int, y: int, centre: tuple[float, float]) -> float:
    return abs(x + 0.5 - centre[0]) + abs(y + 0.5 - centre[1])


def diamond_reaches(x: int, y: int, centre: tuple[float, float], widen: float = 0.0) -> bool:
    """Whether a stock diamond at `centre`, with its halo and drop shadow, can touch pixel (x, y)."""
    shadow = (centre[0] + DIAMOND_SHADOW, centre[1] + DIAMOND_SHADOW)
    return diamond_metric(x, y, centre) <= DIAMOND_REACH + widen or diamond_metric(x, y, shadow) <= DIAMOND_REACH - 1 + widen


def diamond_layer(sprites: dict[str, Image.Image], places: dict[str, tuple[float, float]], size=(64, 64)) -> Image.Image:
    """Sprites composited at their centres, in the stock order (upper diamonds, then the lower one)."""
    layer = Image.new('RGBA', size, (0, 0, 0, 0))
    for name, sprite in sprites.items():
        cx, cy = places[name]
        piece = Image.new('RGBA', size, (0, 0, 0, 0))
        piece.paste(sprite, (int(cx - DIAMOND_HALF), int(cy - DIAMOND_HALF)))
        layer = Image.alpha_composite(layer, piece)
    return layer


_SPRITES: dict[str, Image.Image] = {}


def diamond_sprites() -> dict[str, Image.Image]:
    """The stock Kampfkraft diamond, filled and empty, from the vehicle buttons: each pixel from the
    first stock diamond that no other diamond touches there (level 1 shows the upper two empty and
    the lower one filled, level 2 the reverse, level 3 all filled). The few pixels every diamond
    hides (the shadow's tail under the upgrade badge) take their mirror image across the shadow's
    diagonal, about which the diamond and its shadow are symmetric."""
    if _SPRITES:
        return _SPRITES
    levels = {level: stock(f'research/icon_research_axis_vehicle_vet_{level}') for level in (1, 2, 3)}
    sources = {'filled': {'upper-left': levels[3], 'upper-right': levels[3], 'lower': levels[3]},
               'empty': {'upper-left': levels[1], 'upper-right': levels[1], 'lower': levels[2]}}
    side = 2 * DIAMOND_HALF
    for kind, images in sources.items():
        sprite = Image.new('RGBA', (side, side), (0, 0, 0, 0))
        hidden = []
        for j in range(side):
            for i in range(side):
                if not diamond_reaches(i, j, (DIAMOND_HALF, DIAMOND_HALF)):
                    continue
                for name, image in images.items():
                    x = int(DIAMONDS[name][0] - DIAMOND_HALF) + i
                    y = int(DIAMONDS[name][1] - DIAMOND_HALF) + j
                    if not (0 <= x < DIAMOND_CLEAN[0] and 0 <= y < DIAMOND_CLEAN[1]):
                        continue
                    if any(diamond_reaches(x, y, DIAMONDS[other]) for other in DIAMONDS if other != name):
                        continue
                    sprite.putpixel((i, j), image.getpixel((x, y)))
                    break
                else:
                    hidden.append((i, j))
        assert len(hidden) <= 10, f'{kind} diamond: {len(hidden)} pixels hidden at every placement'
        for i, j in hidden:
            sprite.putpixel((i, j), sprite.getpixel((j, i)))
        _SPRITES[kind] = sprite
    # The sprites must rebuild the stock marks of all three vehicle buttons, up to DXT noise.
    for level, kinds in ((1, ('empty', 'empty', 'filled')), (2, ('filled', 'filled', 'empty')), (3, ('filled',) * 3)):
        rebuilt = diamond_layer(dict(zip(DIAMONDS, (_SPRITES[k] for k in kinds))), DIAMONDS)
        box = (0, 0, DIAMOND_CLEAN[0], DIAMOND_CLEAN[1])
        error = ImageStat.Stat(ImageChops.difference(rebuilt.crop(box), levels[level].crop(box))).mean
        assert max(error) <= 6, f'The diamond sprites rebuild level {level} with mean error {error}'
    return _SPRITES


def lift_diamonds(level3: Image.Image) -> tuple[Image.Image, int]:
    """The level-3 button without its three diamonds. Where the diamonds' layer is partly transparent
    the picture under it is unmixed (button = diamonds over picture); what is left with less than
    45 % cover, and anything under a diamond's opaque body, was background. The halo's faintest edge
    is cleared a little past the reach. Columns from the upgrade badge on stay stock."""
    sprites = diamond_sprites()
    marks = diamond_layer({name: sprites['filled'] for name in DIAMONDS}, DIAMONDS)
    # The picture's opaque body where no stock diamond lies, widened by LIFT_KEEP.
    body = Image.new('L', level3.size, 0)
    for y in range(level3.height):
        for x in range(level3.width):
            if level3.getpixel((x, y))[3] >= 200 and marks.getpixel((x, y))[3] < 3:
                body.putpixel((x, y), 255)
    near_body = body.filter(ImageFilter.MaxFilter(2 * LIFT_KEEP + 1))
    out = level3.copy()
    hidden = 0
    for y in range(level3.height):
        for x in range(DIAMOND_CLEAN[0]):
            r, g, b, a = level3.getpixel((x, y))
            mr, mg, mb, ma = marks.getpixel((x, y))
            cover, mark = a / 255, ma / 255
            if mark < 0.01:
                if (a <= LIFT_FAINT and not near_body.getpixel((x, y))
                        and any(diamond_reaches(x, y, c, LIFT_WIDEN) for c in DIAMONDS.values())):
                    out.putpixel((x, y), (0, 0, 0, 0))
                continue
            if mark > 0.8:
                hidden += 1
                out.putpixel((x, y), (0, 0, 0, 0))
                continue
            under = (cover - mark) / (1 - mark)
            if under < 0.45:
                out.putpixel((x, y), (0, 0, 0, 0))
                continue
            colour = tuple(max(0, min(255, round((c * cover - m * mark) / (under * (1 - mark))))) for c, m in zip((r, g, b), (mr, mg, mb)))
            out.putpixel((x, y), colour + (round(min(1.0, under) * 255),))
    return out, hidden


def kampfkraft(family: dict) -> tuple[Image.Image, dict]:
    """A Kampfkraft level 4 or 5 button: the group's level-3 picture and badge with five stock
    diamonds (`rank` of them filled) in place of the three."""
    sprites = diamond_sprites()
    picture, hidden = lift_diamonds(stock(family['template']))
    width = 2 * DIAMOND_HALF + max(x for x, _ in FIVE)
    height = 2 * DIAMOND_HALF + max(y for _, y in FIVE)
    big = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    for index, (x, y) in enumerate(FIVE):
        piece = Image.new('RGBA', big.size, (0, 0, 0, 0))
        piece.paste(sprites['filled' if index < family['rank'] else 'empty'], (x, y))
        big = Image.alpha_composite(big, piece)
    size = (round(width * FIVE_SCALE), round(height * FIVE_SCALE))
    small = big.convert('RGBa').resize(size, Image.Resampling.LANCZOS).convert('RGBA')
    at = (round(FIVE_FIRST_CENTRE[0] - DIAMOND_HALF * FIVE_SCALE), round(FIVE_FIRST_CENTRE[1] - DIAMOND_HALF * FIVE_SCALE))
    layer = Image.new('RGBA', picture.size, (0, 0, 0, 0))
    layer.alpha_composite(small, at)
    image = Image.alpha_composite(picture, layer)
    return image, {'diamonds': len(FIVE), 'filled': family['rank'], 'scale': round(FIVE_SCALE, 4), 'at': list(at),
                   'lifted_opaque_pixels': hidden}


def _stronger(new: tuple[int, int, int, int], old: tuple[int, int, int, int]) -> bool:
    """Where two strokes of a numeral meet: the opaque light core over the opaque grey edge over the
    partly transparent outline, the more opaque outline first."""
    def rank(p):
        r, g, b, a = p
        return (a >= 250, r + g + b if a >= 250 else 0, a)
    return rank(new) > rank(old)


def _stamp(canvas: Image.Image, x: int, y: int, pixel: tuple[int, int, int, int]) -> None:
    if pixel[3] and _stronger(pixel, canvas.getpixel((x, y))):
        canvas.putpixel((x, y), pixel)


def numeral_glyph(text: str, level1: Image.Image) -> Image.Image:
    """IV or V in the stock numeral's pixels. The I is the stock I. The V is two stock I tops (rows 4
    to 7) eight columns apart whose stems (the I's row-8 pattern: outline, edge, two core columns,
    edge, outline) step one column inward every two rows and meet in a two-column point on the I's
    baseline; under the point stand the I's bottom edge and shadow, narrowed to the point."""
    i_glyph = level1.crop(NUMERAL_I)
    rows = [[i_glyph.getpixel((c, r)) for c in range(i_glyph.width)] for r in range(i_glyph.height)]
    stem = rows[4][1:7]
    v = Image.new('RGBA', (16, i_glyph.height), (0, 0, 0, 0))
    for offset in (0, 8):
        for r in range(4):
            for c, p in enumerate(rows[r]):
                _stamp(v, offset + c, r, p)
    for r, first in {4: 1, 5: 1, 6: 2, 7: 2, 8: 3, 9: 3, 10: 4, 11: 4, 12: 5}.items():
        for start in (first, v.width - len(stem) - first):
            for c, p in enumerate(stem):
                _stamp(v, start + c, r, p)
    for r in (13, 14):
        narrow = [rows[r][c] for c in (1, 2, 4, 5, 6, 7)]
        for c, p in enumerate(narrow):
            _stamp(v, 5 + c, r, p)
    if text == 'V':
        return v
    assert text == 'IV', text
    glyph = Image.new('RGBA', (6 + v.width, v.height), (0, 0, 0, 0))
    for source, offset in ((i_glyph, 0), (v, 6)):
        for y in range(source.height):
            for x in range(source.width):
                _stamp(glyph, offset + x, y, source.getpixel((x, y)))
    return glyph


def numeral_button(family: dict) -> tuple[Image.Image, dict]:
    """A Panzer Elite path button for level 4 or 5: the level-3 picture with IV or V in place of III,
    right-aligned where the stock numerals are."""
    level1 = stock(re.sub(r'_03$', '_01', family['template']))
    image = stock(family['template'])
    left, top, right, bottom = NUMERAL_CLEAR
    for y in range(top, bottom):
        for x in range(left, right):
            image.putpixel((x, y), level1.getpixel((x, y)) if x < NUMERAL_I[0] else (0, 0, 0, 0))
    text = {4: 'IV', 5: 'V'}[family['rank']]
    glyph = numeral_glyph(text, level1)
    at = (NUMERAL_I[2] - glyph.width, NUMERAL_I[1])
    layer = Image.new('RGBA', image.size, (0, 0, 0, 0))
    layer.alpha_composite(glyph, at)
    return Image.alpha_composite(image, layer), {'numeral': text, 'at': list(at), 'glyph': list(glyph.size)}


def stack(master: Image.Image, family: dict, ranks: list[Image.Image]) -> tuple[Image.Image, dict]:
    """The stock rank 3 with one more band per rank: rows from the cut on move `step` rows down and
    the band above the cut repeats in the gap. The master must show a taller stack than rank 3."""
    master_box, stock_box = solid_box(master), solid_box(ranks[2])
    side = max(ranks[2].size)
    assert (master_box[3] - master_box[1]) / (master.height / side) > stock_box[3] - stock_box[1], 'The master shows no taller stack'
    image = ranks[2].copy()
    cuts = []
    for extra in range(family['rank'] - 3):
        cut = family['cut'] + extra * family['step']
        pushed = image.copy()
        for y in range(cut, image.height):
            for x in range(image.width):
                pushed.putpixel((x, y), image.getpixel((x, y - family['step'])))
        image = pushed
        cuts.append(cut)
    assert solid_box(image)[3] <= image.height, 'The stack leaves the texture'
    return image, {'cuts': cuts}


def framed(drawing: Image.Image, frame: int) -> Image.Image:
    """`drawing` with `frame` pixels of black added around its silhouette, grown one pixel at a
    time towards the four neighbours so the badge keeps its notches and points."""
    result = Image.new('RGBA', (drawing.width + 2 * frame, drawing.height + 2 * frame), (0, 0, 0, 0))
    silhouette = Image.new('L', result.size, 0)
    silhouette.paste(drawing.getchannel('A').point(lambda a: 255 if a >= 128 else 0), (frame, frame))
    for _ in range(frame):
        grown = silhouette.copy()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            grown = ImageChops.lighter(grown, ImageChops.offset(silhouette, dx, dy))
        silhouette = grown
    border = Image.new('RGBA', result.size, (0, 0, 0, 255))
    border.putalpha(silhouette)
    result.alpha_composite(border)
    result.alpha_composite(drawing, (frame, frame))
    return result


def with_glow(badge: Image.Image, reference: Image.Image, colour=None) -> tuple[Image.Image, dict]:
    """The family's glow under `badge`: a Gaussian blur of the badge silhouette, with the radius and
    strength that best reproduce the stock rank 3's glow around its own silhouette (least squares),
    in the stock glow's mean colour unless `colour` is given."""
    def silhouette(image):
        return image.getchannel('A').point(lambda a: 255 if a >= 250 else 0)
    shape = silhouette(reference)
    outside = [i for i, s in enumerate(shape.get_flattened_data()) if s == 0]
    alpha = list(reference.getchannel('A').get_flattened_data())
    best = None
    for tenths in range(10, 141, 5):
        radius = tenths / 10
        blurred = list(shape.filter(ImageFilter.GaussianBlur(radius)).get_flattened_data())
        strength = sum(alpha[i] * blurred[i] for i in outside) / max(1, sum(blurred[i] * blurred[i] for i in outside))
        error = sum((alpha[i] - min(255, strength * blurred[i])) ** 2 for i in outside)
        if best is None or error < best[0]:
            best = (error, radius, strength)
    _, radius, strength = best
    if colour is None:
        glow_pixels = [p for p, s in zip(reference.get_flattened_data(), shape.get_flattened_data()) if s == 0 and p[3] > 16]
        colour = tuple(round(sum(p[c] for p in glow_pixels) / len(glow_pixels)) for c in range(3))
    # The glow never gets darker than the stock rank 3's darkest glow pixel (two pixels or more from
    # its marks, past their soft edge): between four or five marks the blurs add up and would
    # otherwise turn solid black.
    near = shape.filter(ImageFilter.MaxFilter(5))
    ceiling = max(a for a, n in zip(alpha, near.get_flattened_data()) if n == 0)
    result = Image.new('RGBA', badge.size, colour + (0,))
    result.putalpha(silhouette(badge).filter(ImageFilter.GaussianBlur(radius)).point(lambda v: min(ceiling, round(strength * v))))
    result.alpha_composite(badge)
    rms = (best[0] / max(1, len(outside))) ** 0.5
    return result, {'radius': radius, 'strength': round(strength, 3), 'ceiling': ceiling, 'colour': list(colour), 'stock_fit_rms_alpha': round(rms, 1)}


def from_master(master: Image.Image, native: tuple[int, int]) -> Image.Image:
    """The master's square canvas held the texture centred: area-scale it back and crop."""
    side = max(native)
    square = master.convert('RGBA').resize((side, side), Image.Resampling.BOX)
    left, top = (side - native[0]) // 2, (side - native[1]) // 2
    return square.crop((left, top, left + native[0], top + native[1]))


def dxt_pixels(template: bytes) -> tuple[bytes, int, int, int]:
    """The template's DXT blocks, size and format code (one mip level, as every stock family has)."""
    entries = list(reader['chunks'](template))
    fmt = [payload for tag, _, payload in entries if tag == 'DATATFMT'][0]
    width, height, _, _, code = struct.unpack_from('<IIIII', fmt)
    manifest = [payload for tag, _, payload in entries if tag == 'DATATMAN'][0]
    assert struct.unpack_from('<I', manifest)[0] == 1, 'Stock template with one mip level'
    raw_size, packed_size = struct.unpack_from('<II', manifest, 4)
    block = [payload for tag, _, payload in entries if tag == 'DATATDAT'][0][:packed_size]
    if raw_size != packed_size:
        block = zlib.decompress(block)
    return block[16:], width, height, code


def dds_image(pixels: bytes, width: int, height: int, code: int) -> Image.Image:
    fourcc = {13: b'DXT1', 14: b'DXT3', 15: b'DXT5'}[code]
    header = struct.pack('<7I', 124, 0x81007, height, width, len(pixels), 0, 1) + bytes(44)
    header += struct.pack('<II4s5I', 32, 4, fourcc, 0, 0, 0, 0, 0) + struct.pack('<5I', 0x1000, 0, 0, 0, 0)
    return Image.open(io.BytesIO(b'DDS ' + header + pixels)).convert('RGBA').transpose(Image.Transpose.FLIP_TOP_BOTTOM)


def alpha_levels(a0: int, a1: int) -> list[int]:
    """The DXT5 alpha palette of endpoints a0, a1 (integer interpolation, as decoders do)."""
    if a0 > a1:
        return [a0, a1] + [((7 - k) * a0 + k * a1) // 7 for k in range(1, 7)]
    return [a0, a1] + [((5 - k) * a0 + k * a1) // 5 for k in range(1, 5)] + [0, 255]


def colour_levels(c0: int, c1: int) -> list[tuple[int, int, int]]:
    """The DXT5 colour palette of 5:6:5 endpoints c0, c1 (always the four-colour mode)."""
    def rgb(c):
        r, g, b = (c >> 11) & 31, (c >> 5) & 63, c & 31
        return ((r << 3) | (r >> 2), (g << 2) | (g >> 4), (b << 3) | (b >> 2))
    p0, p1 = rgb(c0), rgb(c1)
    return [p0, p1, tuple((2 * p0[i] + p1[i]) // 3 for i in range(3)), tuple((p0[i] + 2 * p1[i]) // 3 for i in range(3))]


def to565(colour) -> int:
    r, g, b = colour[:3]
    return (round(r * 31 / 255) << 11) | (round(g * 63 / 255) << 5) | round(b * 31 / 255)


def block_error(block: bytes, pixels: list[tuple[int, int, int, int]]) -> tuple[int, int]:
    """Alpha and colour error of one DXT5 block against its 16 pixels (colour weighted by alpha)."""
    alphas = alpha_levels(block[0], block[1])
    bits = int.from_bytes(block[2:8], 'little')
    colours = colour_levels(int.from_bytes(block[8:10], 'little'), int.from_bytes(block[10:12], 'little'))
    indices = int.from_bytes(block[12:16], 'little')
    alpha_error = colour_error = 0
    for k, (r, g, b, a) in enumerate(pixels):
        alpha_error += (alphas[(bits >> (3 * k)) & 7] - a) ** 2
        c = colours[(indices >> (2 * k)) & 3]
        colour_error += a * ((c[0] - r) ** 2 + (c[1] - g) ** 2 + (c[2] - b) ** 2)
    return alpha_error, colour_error


def direct_block(pixels: list[tuple[int, int, int, int]]) -> bytes:
    """A DXT5 block with alpha endpoints at the block's extremes (the better of both palette modes)
    and colour endpoints at its two most distant visible colours."""
    alphas = [p[3] for p in pixels]
    best = None
    for a0, a1 in ((max(alphas), min(alphas)), (min(alphas), max(alphas))):
        levels = alpha_levels(a0, a1)
        chosen = [min(range(8), key=lambda i: abs(levels[i] - a)) for a in alphas]
        error = sum((levels[i] - a) ** 2 for i, a in zip(chosen, alphas))
        if best is None or error < best[0]:
            best = (error, a0, a1, chosen)
    _, a0, a1, chosen = best
    alpha_block = bytes([a0, a1]) + sum(i << (3 * k) for k, i in enumerate(chosen)).to_bytes(6, 'little')
    visible = [p[:3] for p in pixels if p[3] > 0] or [(0, 0, 0)]
    far = max(((x, y) for x in visible for y in visible), key=lambda pair: sum((pair[0][i] - pair[1][i]) ** 2 for i in range(3)))
    c0, c1 = to565(far[0]), to565(far[1])
    colours = colour_levels(c0, c1)
    chosen = [min(range(4), key=lambda i: sum((colours[i][j] - p[j]) ** 2 for j in range(3))) for p in pixels]
    colour_block = c0.to_bytes(2, 'little') + c1.to_bytes(2, 'little') + sum(i << (2 * k) for k, i in enumerate(chosen)).to_bytes(4, 'little')
    return alpha_block + colour_block


def refine_dxt5(encoded: bytes, image: Image.Image) -> bytes:
    """Per 4 x 4 block, Pillow's encoding or the direct one, whichever is closer to `image` (the
    stored, bottom-up image). Pillow's alpha endpoints are loose: it stored the stock marks' alpha
    205 as 164."""
    width, height = image.size
    source = list(image.get_flattened_data())
    out = bytearray(encoded)
    for by in range(height // 4):
        for bx in range(width // 4):
            pixels = [source[(by * 4 + y) * width + bx * 4 + x] for y in range(4) for x in range(4)]
            start = (by * (width // 4) + bx) * 16
            current = bytes(out[start:start + 16])
            mine = direct_block(pixels)
            old_alpha, old_colour = block_error(current, pixels)
            new_alpha, new_colour = block_error(mine, pixels)
            block = (mine[:8] if new_alpha < old_alpha else current[:8]) + (mine[8:] if new_colour < old_colour else current[8:])
            out[start:start + 16] = block
    return bytes(out)


def encode(image: Image.Image, template_path: Path, changed_box=None) -> tuple[bytes, Image.Image]:
    """The template RGT with its pixels replaced by `image` in the template's DXT format. With
    `changed_box`, every 4 x 4 block outside the box keeps the template's own bytes."""
    original = template_path.read_bytes()
    old_pixels, width, height, code = dxt_pixels(original)
    assert (width, height) == image.size
    pixel_format = {14: 'DXT3', 15: 'DXT5'}[code]
    dds = io.BytesIO()
    # CoH stores DXTC rows bottom-up (scripts/preview-rgt.py).
    stored = image.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    stored.save(dds, format='DDS', pixel_format=pixel_format)
    pixels = dds.getvalue()[128:]
    assert len(pixels) == len(old_pixels)
    if code == 15:
        pixels = refine_dxt5(pixels, stored)
    if changed_box:
        left, top, right, bottom = changed_box
        size = 16 if code != 13 else 8
        merged = bytearray(old_pixels)
        per_row = width // 4
        for block_row in range(height // 4):
            image_top, image_bottom = height - (block_row + 1) * 4, height - block_row * 4
            for block_column in range(per_row):
                if block_column * 4 < right and block_column * 4 + 4 > left and image_top < bottom and image_bottom > top:
                    start = (block_row * per_row + block_column) * size
                    merged[start:start + size] = pixels[start:start + size]
        pixels = bytes(merged)
    raw = struct.pack('<IIII', 0, width, height, len(pixels)) + pixels
    packed = zlib.compress(raw)
    replaced = {'DATATDAT': 0, 'DATATMAN': 0}

    def rebuild(start: int, end: int) -> bytes:
        parts = []
        while start < end:
            tag = original[start:start + 8].decode('ascii')
            _, size_, name_length = struct.unpack_from('<III', original, start + 8)
            body = start + 28 + name_length
            stop = body + size_
            header = bytearray(original[start:body])
            if tag.startswith('FOLD'):
                payload = rebuild(body, stop)
            elif tag == 'DATATDAT':
                payload = packed
                replaced[tag] += 1
            elif tag == 'DATATMAN':
                payload = struct.pack('<III', 1, len(raw), len(packed))
                replaced[tag] += 1
            else:
                payload = original[body:stop]
            struct.pack_into('<I', header, 12, len(payload))
            parts.append(bytes(header) + payload)
            start = stop
        assert start == end
        return b''.join(parts)

    encoded = original[:36] + rebuild(36, len(original))
    assert replaced == {'DATATDAT': 1, 'DATATMAN': 1}
    return encoded, dds_image(pixels, width, height, code)


def marks_on_row(image: Image.Image) -> list[tuple[int, int]]:
    box = solid_box(image)
    y = (box[1] + box[3]) // 2
    runs, start = [], None
    for x in range(image.width + 1):
        on = x < image.width and image.getpixel((x, y))[3] >= 128
        if on and start is None:
            start = x
        if not on and start is not None:
            runs.append((start, x - 1))
            start = None
    return runs


def build(name: str) -> dict:
    family = family_of(name)
    template_path = STOCK / (family['template'] + '.rgt')
    master_path = MASTERS / (Path(family.get('master', name)).name + '.png')
    master = Image.open(master_path).convert('RGBA')
    changed_box = None
    if family['way'] in ('kampfkraft', 'numeral'):
        reference = stock(family['template'])
        image, detail = {'kampfkraft': kampfkraft, 'numeral': numeral_button}[family['way']](family)
        changed_box = family['box']
        moved = ImageChops.difference(image, reference).getbbox()
        assert moved is None or (moved[0] >= changed_box[0] and moved[1] >= changed_box[1]
                                 and moved[2] <= changed_box[2] and moved[3] <= changed_box[3]), \
            f'{name}: the new marks change pixels {moved} outside the box {changed_box}'
        detail['box'] = list(changed_box)
    else:
        ranks = ranks_1_to_3(family['template'])
        reference = ranks[2]
        image, detail = {'compose': compose, 'fit': fit, 'stack': stack}[family['way']](master, family, ranks)
        if family.get('glow'):
            image, detail['glow'] = with_glow(image, reference)
    encoded, expected = encode(image, template_path, changed_box)
    record = {'texture': name, 'target': (TARGET / (name + '.rgt')).relative_to(KIT).as_posix(), 'template': family['template'],
              'master': master_path.relative_to(KIT).as_posix(), 'master_sha256': sha(master_path.read_bytes()), 'size': list(reference.size),
              'way': family['way'], **detail, 'solid_box': list(solid_box(expected) or []), 'stock_solid_box': list(solid_box(reference) or []),
              'sha256': sha(encoded)}
    if family['pattern'].startswith('odds/veterancy_generic') or family['pattern'].startswith('odds/veterancy_gnrc'):
        runs, stock_runs = marks_on_row(expected), marks_on_row(reference)
        record['marks'] = runs
        assert len(runs) == family['rank'], f'{name}: {len(runs)} marks'
        assert all(b - a + 1 == detail['mark'][0] for a, b in runs), f'{name}: mark widths {runs}'
        assert (runs[0][0], runs[-1][1]) == (stock_runs[0][0], stock_runs[-1][1]), f'{name}: the row leaves rank 3 span {runs}'
    return {'record': record, 'encoded': encoded, 'expected': expected}


def sheet(names: list[str], built: dict, directory: Path) -> None:
    """Stock ranks 1 to 3 beside the new 4 and 5, per family, at x8 on grey and on a dark ground."""
    directory.mkdir(parents=True, exist_ok=True)
    groups: dict[str, list[str]] = {}
    for name in names:
        groups.setdefault(family_of(name)['template'], []).append(name)
    for template, members in groups.items():
        images = [(Path(t).name, stock(t)) for t in [re.sub(r'3$', str(level), template) for level in (1, 2, 3)]]
        images += [(Path(n).name, built[n]['expected']) for n in members]
        w, h = images[0][1].size
        cell_w, cell_h = w * 8 + 20, h * 8 + 36
        canvas = Image.new('RGBA', (cell_w * len(images), cell_h * 2), (96, 96, 96, 255))
        canvas.paste((24, 24, 24, 255), (0, cell_h, canvas.width, canvas.height))
        draw = ImageDraw.Draw(canvas)
        for i, (label, image) in enumerate(images):
            for row in (0, 1):
                canvas.alpha_composite(image.resize((w * 8, h * 8), Image.Resampling.NEAREST), (i * cell_w + 10, row * cell_h + 28))
                canvas.alpha_composite(image, (i * cell_w + 10, row * cell_h + 4))
            draw.text((i * cell_w + 14 + w, 8), label, fill=(255, 255, 255, 255))
        canvas.save(directory / f'{Path(template).name}-family.png')


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--check', action='store_true', help='verify the written textures and the report only')
    parser.add_argument('--sheet', type=Path, help='write review sheets into this folder')
    args = parser.parse_args(argv)
    names = texture_names()
    built = {name: build(name) for name in names}
    failures = []
    for name, item in built.items():
        target = KIT / item['record']['target']
        if not args.check:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(item['encoded'])
        if not target.exists() or target.read_bytes() != item['encoded']:
            failures.append(f'{name}: the texture differs from its master')
            continue
        if reader['decode'](target).convert('RGBA').tobytes() != item['expected'].tobytes():
            failures.append(f'{name}: decoded pixels differ')
    report = {'feature': 'five-star veterancy textures', 'design': 'docs/veterancy.md', 'textures': [built[n]['record'] for n in names], 'game_started': False}
    if not args.check:
        REPORT.write_text(json.dumps(report, indent=1) + '\n', encoding='utf-8')
    elif not REPORT.exists() or json.loads(REPORT.read_text(encoding='utf-8')) != json.loads(json.dumps(report)):
        failures.append('reports/veterancy-icons.json differs from the masters')
    if args.sheet:
        sheet(names, built, args.sheet)
    print(json.dumps({'ok': not failures, 'textures': len(names), 'failures': failures}, indent=1))
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())
