"""The signs of the levels of Stonewall's units (docs/stonewall.md, "The sign of a level"), drawn from config/stonewall-levels.json, `sign`.

A sign is a shield on a transparent ground of 64 x 64: a rim of metal, a ground, the number, and over it an arc of stars, one for each
level of `ranks` the unit has reached. Which metal and which ground a level has stands in `looks`. Used by scripts/export-stonewall-icons.py,
which writes the 99 pictures; nothing here was made by an image model.
"""
from __future__ import annotations

from functools import lru_cache
import math

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

SIZE, SCALE = 64, 8  # the picture, and how many times larger it is drawn
SIDE = SIZE * SCALE
BOX = (12, 14, 52, 61.5)  # the shield, in pixels of the picture; below it there is room for its shadow
RIM, LINE = (1.3, 5.0), 6.0  # where the metal begins and ends inside the shield, and the ground after a dark line
NUMBER = {'middle': (32, 37.3), 'height': 39, 'room': 25.5}  # the height of the letters, less where the number would be wider than its room
STAR, NOTCH, EDGE = 5.6, 0.48, 1.7  # a star's radius, how far its notches reach in, its dark edge
ARC = (32, 37, 26.5, 27.9)  # the middle and the two radii of the stars' arc
ANGLES = {1: (0,), 2: (-16, 16), 3: (-31, 0, 31), 4: (-46, -16, 16, 46), 5: (-62, -31, 0, 31, 62)}
Colour = tuple[int, int, int]


def blank() -> Image.Image:
    return Image.new('RGBA', (SIDE, SIDE), (0, 0, 0, 0))


def mixed(one: Colour, other: Colour, part: float) -> Colour:
    return tuple(round(a + (b - a) * part) for a, b in zip(one, other))


@lru_cache(maxsize=None)
def shaded(top: Colour, bottom: Colour) -> Image.Image:
    line = Image.new('RGB', (1, SIDE))
    for y in range(SIDE):
        line.putpixel((0, y), mixed(top, bottom, y / SIDE))
    return line.resize((SIDE, SIDE))


@lru_cache(maxsize=None)
def metal(light: Colour, middle: Colour, dark: Colour) -> Image.Image:
    """Light and dark sectors round the middle, as on a turned rim, a little brighter above."""
    image = Image.new('RGB', (SIDE, SIDE), middle)
    draw = ImageDraw.Draw(image)
    for angle in range(360):
        shine = (math.cos(math.radians(2 * (angle - 52))) + 1) / 2 * 0.75 + (1 - math.sin(math.radians(angle))) / 2 * 0.25
        colour = mixed(dark, middle, shine * 2) if shine < 0.5 else mixed(middle, light, shine * 2 - 1)
        draw.pieslice((-SIDE, -SIDE, 2 * SIDE, 2 * SIDE), angle - 0.6, angle + 1.2, fill=colour)
    return image.filter(ImageFilter.GaussianBlur(SCALE * 0.6))


@lru_cache(maxsize=None)
def shield(inset: float) -> Image.Image:
    """The mask of the shield, `inset` pixels smaller all round: a light point above, a round foot."""
    left, top, right, bottom = (value * SCALE for value in BOX)
    edge = inset * SCALE
    left, right, top, bottom = left + edge, right - edge, top + edge, bottom - edge * 1.3
    middle, side, quarter = (left + right) / 2, top + (bottom - top) * 0.42, math.pi / 2
    points = [(left + (right - left) * step / 24, top + 2.2 * SCALE * abs(math.cos(math.pi * step / 24)) ** 1.5) for step in range(25)]
    curve = [(1 - math.cos(quarter * step / 30), math.sin(quarter * step / 30)) for step in range(31)]
    points += [(right - (right - middle) * across, side + (bottom - side) * down) for across, down in curve]
    points += [(left + (middle - left) * across, side + (bottom - side) * down) for across, down in reversed(curve)]
    mask = Image.new('L', (SIDE, SIDE), 0)
    ImageDraw.Draw(mask).polygon(points, fill=255)
    return mask.filter(ImageFilter.GaussianBlur(SCALE * 0.2))


def lay(base: Image.Image, colour: Colour | Image.Image, mask: Image.Image) -> None:
    layer = (colour.copy() if isinstance(colour, Image.Image) else Image.new('RGB', (SIDE, SIDE), colour)).convert('RGBA')
    layer.putalpha(mask)
    base.alpha_composite(layer)


def write(base: Image.Image, text: str, font_file: str) -> None:
    """The number, light with a dark edge, as large as its room allows."""
    height, draw = NUMBER['height'], ImageDraw.Draw(base)
    font = ImageFont.truetype(font_file, round(height * SCALE))
    width = draw.textbbox((0, 0), text, font=font)
    if (width[2] - width[0]) / SCALE > NUMBER['room']:
        font = ImageFont.truetype(font_file, round(height * SCALE * NUMBER['room'] * SCALE / (width[2] - width[0])))
    box = draw.textbbox((0, 0), text, font=font)
    x, y = NUMBER['middle'][0] * SCALE - (box[0] + box[2]) / 2, NUMBER['middle'][1] * SCALE - (box[1] + box[3]) / 2
    shade = blank()
    ImageDraw.Draw(shade).text((x, y + SCALE), text, font=font, fill=(0, 0, 0, 240), stroke_width=round(1.5 * SCALE), stroke_fill=(0, 0, 0, 240))
    base.alpha_composite(shade.filter(ImageFilter.GaussianBlur(SCALE * 0.6)))
    mask = Image.new('L', (SIDE, SIDE), 0)
    ImageDraw.Draw(mask).text((x, y), text, font=font, fill=255, stroke_width=round(0.4 * SCALE), stroke_fill=255)
    lay(base, shaded((255, 255, 252), (240, 224, 186)), mask)


def star(base: Image.Image, x: float, y: float, turn: float) -> None:
    """A golden star with a dark edge all round, without which it is lost on snow."""
    def mask(point: float, notch: float) -> Image.Image:
        image = Image.new('L', (SIDE, SIDE), 0)
        corners = [(math.pi * i / 5 + turn, point if i % 2 == 0 else notch) for i in range(10)]
        ImageDraw.Draw(image).polygon([((x + math.sin(a) * r) * SCALE, (y - math.cos(a) * r) * SCALE) for a, r in corners], fill=255)
        return image

    lay(base, (22, 15, 5), mask(STAR + EDGE * 1.7, STAR * NOTCH + EDGE).filter(ImageFilter.GaussianBlur(SCALE * 0.25)))
    lay(base, shaded((255, 246, 190), (246, 186, 48)), mask(STAR, STAR * NOTCH))


@lru_cache(maxsize=None)
def ground(rim: tuple[Colour, Colour, Colour], colours: tuple[Colour, Colour]) -> Image.Image:
    """The shield without number and stars."""
    image = blank()
    shadow, below = shield(-0.6).filter(ImageFilter.GaussianBlur(SCALE * 1.2)).point(lambda value: value * 165 // 255), Image.new('L', (SIDE, SIDE), 0)
    below.paste(shadow, (0, SCALE))
    lay(image, (0, 0, 0), below)
    lay(image, (15, 13, 11), shield(0))
    lay(image, metal(*rim), shield(RIM[0]))
    lay(image, (12, 11, 10), shield(RIM[1]))
    lay(image, shaded(*colours), shield(LINE))
    gloss = Image.new('L', (SIDE, SIDE), 0)
    ImageDraw.Draw(gloss).ellipse((SIDE * 0.14, -SIDE * 0.1, SIDE * 0.86, SIDE * 0.5), fill=50)
    lay(image, (255, 255, 255), ImageChops.multiply(shield(LINE + 1), gloss.filter(ImageFilter.GaussianBlur(SCALE))))
    return image


def sign(level: int, spec: dict, ranks: list[int], font_file: str) -> Image.Image:
    """The sign of `level`, 64 x 64."""
    look = [entry for entry in spec['looks'] if entry['from'] <= level][-1]
    colours = lambda values: tuple(tuple(value) for value in values)
    image = ground(colours(spec['metals'][look['metal']]), colours(look['ground'])).copy()
    write(image, str(level), font_file)
    x, y, across, up = ARC
    for angle in ANGLES.get(sum(level >= rank for rank in ranks), ()):
        turn = math.radians(angle)
        star(image, x + across * math.sin(turn), y - up * math.cos(turn), turn * 0.6)
    return image.resize((SIZE, SIZE), Image.Resampling.BOX)
