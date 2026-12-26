"""Stock-form RGT icon encoding shared by the icon exports (moved unchanged from
export-veterancy-icons.py; used by export-upgrade-icons.py and export-drop-icons.py too).

A texture is written in the stock form of its family: a stock texture of the same size is the
template, so the size, the DXT format and the chunk layout stay stock and only the pixels change.
DXT5 blocks are compressed with Pillow's encoder or a direct one, whichever is closer.
`fitted()` and `badge_layer()` build an icon from a Codex master and a stock badge (moved from
export-upgrade-icons.py). `stock_texture()` copies a stock texture out of WW2Art.sga into
reference/ui-originals the first time an export needs it (moved from export-weapon-icons.py).
`encode_plain()` writes an uncompressed one of any size.
"""
from __future__ import annotations

import io
from pathlib import Path
import runpy
import struct
import zlib

from PIL import Image

import relic_chunky

KIT = Path(__file__).resolve().parents[1]
GAME = KIT.parent
STOCK = KIT / 'reference/ui-originals/WW2Art/art/ui/ingame'
reader = runpy.run_path(str(KIT / 'scripts/preview-rgt.py'))
Sga = runpy.run_path(str(KIT / 'scripts/inspect-ui-assets.py'))['Sga']


def archive_file(archive: Path, wanted: str) -> bytes | None:
    """The bytes of `wanted` (a path such as art/ui/ingame/x.rgt, any case) in an SGA archive, or None."""
    sga = Sga(archive)
    wanted = wanted.lower().replace('\\', '/')
    for entry in sga.entries:
        if entry['path'].lower().replace('\\', '/') == wanted:
            with sga.path.open('rb') as stream:
                stream.seek(sga.offset + entry['offset'])
                data = stream.read(entry['compressed'])
            return zlib.decompress(data) if entry['compressed'] != entry['size'] else data
    return None


def stock_texture(icon: str) -> Path:
    """The stock RGT of `icon` (for example upgrades\\icon_package_anti_tank), copied from WW2Art.sga once."""
    relative = icon.replace('\\', '/') + '.rgt'
    path = STOCK / relative
    if path.is_file():
        return path
    data = archive_file(GAME / 'WW2/Archives/WW2Art.sga', f'art/ui/ingame/{relative}')
    if data is None:
        raise SystemExit(f'{icon}: not in WW2Art.sga')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


def from_master(master: Image.Image, native: tuple[int, int]) -> Image.Image:
    """The master's square canvas held the texture centred: area-scale it back and crop."""
    side = max(native)
    square = master.convert('RGBA').resize((side, side), Image.Resampling.BOX)
    left, top = (side - native[0]) // 2, (side - native[1]) // 2
    return square.crop((left, top, left + native[0], top + native[1]))


def badge_layer(stock_root: Path, spec: dict) -> Image.Image:
    """A transparent layer holding the pixels of `spec['boxes']` of the stock icon `spec['source']`."""
    source = reader['decode'](stock_root / f"{spec['source']}.rgt").convert('RGBA')
    layer = Image.new('RGBA', source.size, (0, 0, 0, 0))
    for box in spec['boxes']:
        layer.paste(source.crop(tuple(box)), tuple(box[:2]))
    return layer


def fitted(master: Image.Image, box: list[int], size: int = 64, scale: int = 16, alpha_floor: int = 8) -> Image.Image:
    """The master's subject (alpha above `alpha_floor`) fitted into `box` of a size x size icon,
    anchored bottom left, on a canvas `scale` times larger, then area-scaled to the icon."""
    master = master.convert('RGBA')
    subject_box = master.getchannel('A').point(lambda v: 255 if v > alpha_floor else 0).getbbox()
    if subject_box is None:
        raise ValueError('the master is empty')
    subject = master.crop(subject_box)
    left, top, right, bottom = (value * scale for value in box)
    factor = min((right - left) / subject.width, (bottom - top) / subject.height)
    resized = (max(1, round(subject.width * factor)), max(1, round(subject.height * factor)))
    canvas = Image.new('RGBA', (size * scale, size * scale), (0, 0, 0, 0))
    canvas.alpha_composite(subject.resize(resized, Image.Resampling.LANCZOS), (left, bottom - resized[1]))
    return from_master(canvas, (size, size))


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


def encode_plain(image: Image.Image, name: str) -> bytes:
    """An uncompressed RGT of `image`, any size: the chunks of a stock one (the Panzer Elite tank trap's portrait) with the image's size and
    pixels. For small pictures with fine edges, whose colours a DXT block of 4 x 4 would smear. `name`: the picture's path under art\\ui\\ingame."""
    file = relic_chunky.read(stock_texture('portraits/building_pnze_tank_trap_portrait').read_bytes())
    pixels = image.convert('RGBA').transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes('raw', 'BGRA')
    label = f'art\\ui\\ingame\\{name}'.replace('/', '\\').encode('ascii') + b'\0'
    size, done = struct.pack('<II', *image.size), 0
    for chunk, parent in relic_chunky.walk(file.chunks):
        if chunk.id == 'FBIF':  # what made the file, a number, who, when: the stock one names a person
            chunk.data = b''.join((relic_chunky.pack('generic-image to data-rgt'), struct.pack('<I', 1), relic_chunky.pack('Hedgefire'), relic_chunky.pack('')))
        elif chunk.id in ('TSET', 'TXTR'):
            chunk.name = label
        elif chunk.id == 'INFO':
            chunk.data = size + chunk.data[8:]
            done += 1
        elif chunk.id == 'ATTR':
            chunk.data = chunk.data[:4] + size
            done += 1
        elif chunk.id == 'DATA' and parent is not None and parent.id == 'IMAG':
            chunk.data = pixels
            done += 1
    if done != 3:
        raise ValueError('the stock picture has another form than the one read here')
    return relic_chunky.write(file)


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
