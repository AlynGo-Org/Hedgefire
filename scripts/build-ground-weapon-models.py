"""Build the models weapons lie on the ground with (docs/weapon-production.md, section 4).

A stock ground prop is a mesh alone (an .rgm and its .sua box, no .rgo). A soldier's own weapon model holds
the same kind of mesh, at his hands and shown by its .rgo's selectors, so it showed nothing on the ground.
For each weapon of config/ground-weapon-models.json this build takes that mesh, gathers the parts the weapon
does not have into a point, lays it flat (its longest side along z and its thinnest up, as the stock MP44
prop lies; one on a tripod stays upright) with its lowest vertex on the ground and its middle over the
origin, and writes art/models/gameplay/props/hedgefire_<id>.rgm and .sua.

    tools\\art-venv\\Scripts\\python.exe scripts\\build-ground-weapon-models.py --write
    tools\\art-venv\\Scripts\\python.exe scripts\\build-ground-weapon-models.py --check
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import runpy
import struct
import sys

import relic_chunky
from relic_chunky import Frame

KIT = Path(__file__).resolve().parents[1]
CONFIG = KIT / 'config/ground-weapon-models.json'
MODELS = KIT / 'workspace/Hedgefire/Data/art/models'
Archive = runpy.run_path(str(KIT / 'scripts/build-held-weapon-models.py'))['Archive']
POSITION, DIRECTIONS = 0, (3, 4, 5)  # vertex usages: position; normal, tangent, binormal (bytes z, y, x, 0)
SIZES = {2: 4, 4: 12}  # bytes of a vertex attribute by its format; every weapon model read has these two


class Part:
    """One drawn part of a mesh: its name, its vertices' indices and, in a merged mesh, where its centre is."""

    def __init__(self, name: str, indices: tuple[int, ...], centre: int | None):
        self.name, self.indices, self.centre = name, indices, centre


class Mesh:
    """The vertex data (a DATADATA, changed in place) of a FOLDMRGM or a FOLDTRIM chunk."""

    def __init__(self, chunk: relic_chunky.Chunk):
        self.chunk = next(c for c in chunk.children if c.cid == b'DATA')
        self.boxes = [c for c in chunk.children if c.cid == b'BVOL']
        self.data = bytearray(self.chunk.data)
        self.parts: list[Part] = []
        pos = self._merged_parts() if chunk.cid == b'MRGM' else 0
        (count,) = struct.unpack_from('<I', self.data, pos)
        attributes = [struct.unpack_from('<3I', self.data, pos + 4 + 12 * i) for i in range(count)]
        self.vertices, self.stride = struct.unpack_from('<2I', self.data, pos + 4 + 12 * count)
        self.start = pos + 12 + 12 * count
        # The attributes of a vertex follow one another in the table's order.
        sizes = [SIZES.get(form, 0) for _, _, form in attributes]
        if attributes[0][0] != POSITION or 0 in sizes or sum(sizes) != self.stride:
            raise ValueError(f'{chunk.label}: vertex attributes {attributes}, size {self.stride}')
        self.directions = [sum(sizes[:i]) for i, (usage, _, _) in enumerate(attributes) if usage in DIRECTIONS]
        if not self.parts:
            self.parts = [Part(chunk.label, tuple(range(self.vertices)), None)]

    def _merged_parts(self) -> int:
        (count,) = struct.unpack_from('<I', self.data, 1)
        pos = 5
        for _ in range(count):
            (size,) = struct.unpack_from('<I', self.data, pos)
            indices = struct.unpack_from(f'<{size}H', self.data, pos + 4)
            centre = pos + 4 + 2 * size
            (length,) = struct.unpack_from('<I', self.data, centre + 13)
            name = self.data[centre + 17:centre + 17 + length].decode('latin-1')
            self.parts.append(Part(name, indices, centre))
            pos = centre + 17 + length
        return pos

    def point(self, i: int) -> tuple:
        return struct.unpack_from('<3f', self.data, self.start + i * self.stride)

    def lay(self, frame: Frame, kept, gather: tuple) -> list[tuple]:
        """Every vertex of a kept part moved by `frame`, every other put at `gather`; the kept points."""
        shown = {i for part in self.parts if kept(part.name) for i in part.indices}
        points = []
        for i in range(self.vertices):
            at = self.start + i * self.stride
            point = frame.apply(self.point(i)) if i in shown else gather
            struct.pack_into('<3f', self.data, at, *point)
            if i not in shown:
                continue
            points.append(point)
            for offset in self.directions:
                z, y, x, w = self.data[at + offset:at + offset + 4]
                turned = frame.turn(tuple(b / 127.5 - 1 for b in (x, y, z)))
                x, y, z = (min(255, max(0, round((v + 1) * 127.5))) for v in turned)
                self.data[at + offset:at + offset + 4] = bytes((z, y, x, w))
        for part in self.parts:
            if part.centre is not None:
                own = [self.point(i) for i in part.indices]
                struct.pack_into('<3f', self.data, part.centre, *(sum(p[k] for p in own) / len(own) for k in range(3)))
        return points


def resting_frame(points: list[tuple], stand: bool) -> Frame:
    low, high = ([f(p[i] for p in points) for i in range(3)] for f in (min, max))
    size = [b - a for a, b in zip(low, high)]
    axis = lambda i: tuple(float(k == i) for k in range(3))
    if stand:
        rows = (axis(0), axis(1), axis(2))
    else:
        along = max(range(3), key=lambda i: size[i])
        up = min(range(3), key=lambda i: size[i])
        y, z = axis(up), axis(along)
        x = (y[1] * z[2] - y[2] * z[1], y[2] * z[0] - y[0] * z[2], y[0] * z[1] - y[1] * z[0])
        rows = (x, y, z)
    turned = [[sum(row[k] * p[k] for k in range(3)) for row in rows] for p in points]
    low, high = ([f(p[i] for p in turned) for i in range(3)] for f in (min, max))
    offset = (-(low[0] + high[0]) / 2, -low[1], -(low[2] + high[2]) / 2)
    return rows, offset


class Rest:
    """A rigid motion given as its matrix rows and offset, with Frame's two operations."""

    def __init__(self, rows, offset):
        self.rows, self.offset = rows, offset

    def turn(self, v):
        return tuple(sum(row[k] * v[k] for k in range(3)) for row in self.rows)

    def apply(self, p):
        return tuple(a + b for a, b in zip(self.turn(p), self.offset))


def build(weapon: str, spec: dict, archives: list) -> dict[str, bytes]:
    own = MODELS / f"{spec['source']}.rgm"
    data = own.read_bytes() if own.is_file() else next(filter(None, (a.read(f"art/models/{spec['source']}.rgm") for a in archives)), None)
    if data is None:
        raise SystemExit(f"{weapon}: no model {spec['source']}")
    model = relic_chunky.read(data)
    chunks = [c for c, _ in relic_chunky.walk(model.chunks) if c.kind == b'FOLD' and c.cid in (b'MRGM', b'TRIM')]
    meshes = [Mesh(c) for c in chunks]
    names = {part.name.rstrip('\0') for mesh in meshes for part in mesh.parts}
    listed = set(spec.get('keep', spec.get('hide', [])))
    if listed - names:
        raise SystemExit(f'{weapon}: no parts {sorted(listed - names)} among {sorted(names)}')
    kept = (lambda name: name.rstrip('\0') in listed) if 'keep' in spec else (lambda name: name.rstrip('\0') not in listed)
    points = [mesh.point(i) for mesh in meshes for part in mesh.parts if kept(part.name) for i in set(part.indices)]
    rest = Rest(*resting_frame(points, spec.get('stand', False)))
    middle = (0.0, 0.01, 0.0)
    laid = []
    for mesh in meshes:
        laid += mesh.lay(rest, kept, middle)
        mesh.chunk.data = bytes(mesh.data)
    volume = relic_chunky.bounding_volume(laid)
    for chunk, _ in relic_chunky.walk(model.chunks):
        if chunk.cid == b'BVOL':
            chunk.data = chunk.data[:1] + volume[1:]
    low, high = ([f(p[i] for p in laid) for i in range(3)] for f in (min, max))
    half = [(b - a) / 2 for a, b in zip(low, high)]
    box = 'simbox =  \r\n{\r\n\toffset =  \r\n\t{\r\n%s\t},\r\n\tscale =  \r\n\t{\r\n%s\t},\r\n}\r\n\r\n' % tuple(
        ''.join(f'\t\t{k} = {v:.5f},\r\n' for k, v in zip('xyz', values)) for values in ([a + h for a, h in zip(low, half)], half))
    return {f'gameplay/props/hedgefire_{weapon}.rgm': relic_chunky.write(model), f'gameplay/props/hedgefire_{weapon}.sua': box.encode('ascii')}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--write', action='store_true')
    mode.add_argument('--check', action='store_true')
    args = parser.parse_args(argv)
    archives = [Archive('WW2/Archives/WW2ArtHigh.sga')]
    failures, count = [], 0
    config = json.loads(CONFIG.read_text(encoding='utf-8'))
    looks = {}
    for weapon, spec in config['models'].items():
        other = looks.setdefault(json.dumps(spec, sort_keys=True), weapon)
        if other != weapon and not any({weapon, other} <= set(group) for group in config['shared']):
            failures.append(f'{weapon} lies on the ground as {other} does')
    for weapon, spec in config['models'].items():
        for name, data in build(weapon, spec, archives).items():
            target = MODELS / name
            if args.write:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
            if not target.is_file() or target.read_bytes() != data:
                failures.append(f'{name} differs from the build')
            count += 1
    print(json.dumps({'ok': not failures, 'files': count, 'failures': failures}, indent=1))
    return 1 if failures else 0


if __name__ == '__main__':
    sys.exit(main())
