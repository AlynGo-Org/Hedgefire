"""Render the masters of weapon icons from the mod's own weapon models, as the stock icons were made
(docs/weapon-production.md, "Buttons and strings").

Settings: config/weapon-production.json `icon_renders`: per master the model (under the mod's
Data/art/models), the mesh parts it draws, the view (degrees: `yaw` about the vertical axis, `pitch`
towards the viewer, `roll` in the picture) and the light's strength. The model's diffuse textures come
from the mod, else from the archives skirmish mounts (`mounted_archives`). Each triangle is drawn with its texture, lit from the upper
left, with a thin dark edge around the weapon. The icon exports (export-weapon-icons.py,
export-drop-icons.py) fit the master into the icon and lay the badge over it.

Mesh formats read: FOLDTRIM version 5 (relic_chunky.mesh_triangles) and FOLDMRGM version 7, the stock
game's merged meshes. A texture coordinate is four bytes b: u = b2/256 + b0/65536 and, from the bottom,
v = b1/256 + b3/65536.

    tools\\art-venv\\Scripts\\python.exe scripts\\render-weapon-master.py [ID ...]
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import struct
import tempfile

from PIL import Image, ImageFilter

import relic_chunky
from rgt_icons import GAME, archive_file, reader

KIT = Path(__file__).resolve().parents[1]
CONFIG = KIT / 'config/weapon-production.json'
MOD_DATA = KIT / 'workspace/Hedgefire/Data'
SIZE = 1024
MARGIN = 24
LIGHT = (-0.45, 0.75, 0.5)
AMBIENT = 0.55
EDGE = 7
EDGE_COLOUR = (14, 13, 11)
VERTEX_BYTES = {2: 4, 4: 12}


def rotation(yaw: float, pitch: float, roll: float):
    """Model space (x right, y up, z along the barrel) to the picture (x right, y up, z to the viewer)."""
    (cy, sy), (cp, sp), (cr, sr) = ((math.cos(math.radians(a)), math.sin(math.radians(a))) for a in (yaw, pitch, roll))

    def turn(point):
        x, y, z = point
        x, z = x * cy + z * sy, -x * sy + z * cy
        y, z = y * cp - z * sp, y * sp + z * cp
        return x * cr - y * sr, x * sr + y * cr, z
    return turn


def mesh_parts(model: bytes):
    """(part, material, vertices, indices) of every mesh; a vertex is (position, (u, v) from the top)."""
    for chunk, _ in relic_chunky.walk(relic_chunky.read(model).chunks):
        if chunk.cid not in (b'TRIM', b'MRGM'):
            continue
        data = next(c for c in chunk.children if c.kind == b'DATA' and c.cid == b'DATA').data
        pos, parts = 0, []
        if chunk.cid == b'MRGM':
            (count,), pos = struct.unpack_from('<I', data, 1), 5
            for _ in range(count):
                (indices,) = struct.unpack_from('<I', data, pos)
                index = struct.unpack_from(f'<{indices}H', data, pos + 4)
                name, pos = relic_chunky._string(data, pos + 4 + 2 * indices + 13)  # a centre and a flag, then the name
                parts.append((name, index))
        (count,) = struct.unpack_from('<I', data, pos)
        attributes = [struct.unpack_from('<3I', data, pos + 4 + 12 * i) for i in range(count)]
        pos += 4 + 12 * count
        vertices, stride = struct.unpack_from('<2I', data, pos)
        pos += 8
        sizes = [VERTEX_BYTES[kind] for _, _, kind in attributes]
        if attributes[0][0] != 0 or sum(sizes) != stride:
            raise ValueError(f'{chunk.label}: unknown vertex layout {attributes}, {stride} bytes')
        at = sum(sizes[:[usage for usage, _, _ in attributes].index(8)])
        points = []
        for i in range(vertices):
            start = pos + i * stride
            b = data[start + at:start + at + 4]
            points.append((struct.unpack_from('<3f', data, start), (b[2] / 256 + b[0] / 65536, 1 - b[1] / 256 - b[3] / 65536)))
        if chunk.cid == b'TRIM':
            end = pos + vertices * stride
            (indices,) = struct.unpack_from('<I', data, end + 4)
            parts = [(chunk.label, struct.unpack_from(f'<{indices}H', data, end + 16))]
        for name, index in parts:
            yield name, points, index


def texture(path: str, archives: list[str]) -> Image.Image:
    """A texture of the mod, else of the first mounted archive that holds it."""
    relative = path.replace('\\', '/') + '.rgt'
    file = MOD_DATA / relative
    if file.is_file():
        return reader['decode'](file).convert('RGB')
    for archive in archives:
        data = archive_file(GAME / archive, relative)
        if data is not None:
            with tempfile.TemporaryDirectory(prefix='weapon-master-') as folder:
                copy = Path(folder) / 'texture.rgt'
                copy.write_bytes(data)
                return reader['decode'](copy).convert('RGB')
    raise SystemExit(f'{path}: in neither the mod nor the mounted archives')


def render(spec: dict, archives: list[str]) -> Image.Image:
    view = spec['view']
    turn = rotation(view['yaw'], view['pitch'], view['roll'])
    textures = {name: texture(path, archives) for name, path in spec['textures'].items()}
    wanted, faces = {name.lower(): key for name, key in spec['parts'].items()}, []
    missing = set(wanted)
    for name, points, index in mesh_parts((MOD_DATA / 'art/models' / spec['model']).read_bytes()):
        if name.lower() not in wanted:
            continue
        missing.discard(name.lower())
        moved = [(turn(position), uv) for position, uv in points]
        faces += [(wanted[name.lower()], [moved[i] for i in index[k:k + 3]]) for k in range(0, len(index), 3)]
    if missing:
        raise SystemExit(f"{spec['model']}: no part {sorted(missing)}")
    xs = [p[0] for _, face in faces for p, _ in face]
    ys = [p[1] for _, face in faces for p, _ in face]
    scale = (SIZE - 2 * MARGIN) / max(max(xs) - min(xs), max(ys) - min(ys))
    left, bottom = min(xs), min(ys)
    length = math.sqrt(sum(c * c for c in LIGHT))
    light = tuple(c / length for c in LIGHT)
    depth, pixels = [-1e9] * (SIZE * SIZE), bytearray(SIZE * SIZE * 4)
    for key, face in faces:
        image = textures[key]
        source, (width, height) = image.load(), image.size
        (a, uva), (b, uvb), (c, uvc) = face
        e1, e2 = tuple(b[i] - a[i] for i in range(3)), tuple(c[i] - a[i] for i in range(3))
        normal = (e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0])
        size = math.sqrt(sum(n * n for n in normal))
        if size == 0:
            continue
        if normal[2] < 0:
            size = -size
        lit = max(0.0, sum(n / size * l for n, l in zip(normal, light)))
        strength = spec['light'] * (AMBIENT + (1 - AMBIENT) * lit * 1.6)
        corners = [((p[0] - left) * scale + MARGIN, SIZE - MARGIN - (p[1] - bottom) * scale, p[2]) for p in (a, b, c)]
        (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = corners
        area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(area) < 1e-9:
            continue
        for y in range(max(0, math.floor(min(y0, y1, y2))), min(SIZE, math.ceil(max(y0, y1, y2)) + 1)):
            for x in range(max(0, math.floor(min(x0, x1, x2))), min(SIZE, math.ceil(max(x0, x1, x2)) + 1)):
                w1 = ((x - x0) * (y2 - y0) - (x2 - x0) * (y - y0)) / area
                w2 = ((x1 - x0) * (y - y0) - (x - x0) * (y1 - y0)) / area
                w0 = 1 - w1 - w2
                if w0 < -0.002 or w1 < -0.002 or w2 < -0.002:
                    continue
                z = w0 * z0 + w1 * z1 + w2 * z2
                at = y * SIZE + x
                if z <= depth[at]:
                    continue
                depth[at] = z
                u = (w0 * uva[0] + w1 * uvb[0] + w2 * uvc[0]) % 1
                v = (w0 * uva[1] + w1 * uvb[1] + w2 * uvc[1]) % 1
                colour = source[min(width - 1, int(u * width)), min(height - 1, int(v * height))]
                pixels[4 * at:4 * at + 4] = bytes([min(255, int(c * strength)) for c in colour] + [255])
    weapon = Image.frombytes('RGBA', (SIZE, SIZE), bytes(pixels))
    result = Image.new('RGBA', (SIZE, SIZE), EDGE_COLOUR + (0,))
    result.putalpha(weapon.getchannel('A').filter(ImageFilter.MaxFilter(2 * EDGE + 1)).filter(ImageFilter.GaussianBlur(1.5)))
    result.alpha_composite(weapon)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('id', nargs='*', help='masters to render (default: all of config icon_renders)')
    parser.add_argument('--out', type=Path, help='write here instead of over the masters, to try a view')
    args = parser.parse_args(argv)
    config = json.loads(CONFIG.read_text(encoding='utf-8'))
    for spec in config['icon_renders']['masters']:
        if args.id and spec['id'] not in args.id:
            continue
        target = args.out / f"{spec['id']}.png" if args.out else KIT / spec['master']
        target.parent.mkdir(parents=True, exist_ok=True)
        render(spec, config['mounted_archives']).save(target, optimize=True)
        print(target)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
