"""Read and write Relic Chunky files (Company of Heroes .rgm meshes and .rgo objects), and the parts of an
.rgo that held weapon models change (docs/held-weapon-models.md).

The format, as measured on the stock files (2026-12-02; every stock weapon model reads and writes back
byte for byte, scripts/test-relic-chunky.py):

- A file header: "Relic Chunky\\r\\n\\x1a\\0", then version 3, platform 1, the header's own size (36),
  the size of a chunk header (28) and the value 1; kept as it is.
- Chunks: b'DATA' or b'FOLD', a 4-character id, version, body size, name length, two 32-bit values of
  unknown meaning (kept), the name (its length includes a trailing NUL), then the body. A FOLD's body is
  its child chunks; a DATA's body is data.
- .rgo DATADTBP (the object's variables): a count and that many event names, then a count and that
  many variables: name, a count and that many values, the default value. Strings are a 32-bit length
  and the bytes, no NUL.
- .rgo DATAMSD version 2 (a mesh selector): its name, a count and that many mesh names (the .rgm's
  meshes, matched without regard to case). The DATACNBP after it holds the selector's conditions.
- .rgo DATACNBP (a condition list, of a mesh selector, a behaviour or a motion tree node): a count, then
  per condition its kind (32-bit), a negation byte and a variable name, followed by a value string (kind
  2: the variable has that value; negated: it has not), nothing (kind 1: an event), or 8 bytes (kind 3:
  a number; kind 4: a range, two floats); then one 32-bit flag per condition. Flag 0: the condition must
  hold. Flag 1: it is one of the list's any-of conditions, of which at least one must hold. Every one of
  the 157,000 condition lists of the 4,241 stock .rgo files has exactly one flag, 0 or 1, per condition
  (2026-12-02). The meaning is the stock data's: the .30 cal team weapon shows its gun while it is not
  invisible and visible (flags 0) and its mesh flag is on or it is abandoned (flags 1, not adjacent);
  the gunners' motion tree takes its carrying branch while the state is not invisible (0) and any of
  the three heavy machine guns is visible (1 1 1).
"""
from __future__ import annotations

from dataclasses import dataclass, field
import struct

SIGNATURE = b'Relic Chunky\r\n\x1a\x00'


@dataclass
class Chunk:
    kind: bytes  # b'DATA' or b'FOLD'
    cid: bytes  # 4 bytes, for example b'MSD '
    version: int
    extra: bytes  # the two 32-bit values after the name length
    name: bytes  # as stored, NUL included
    data: bytes = b''  # a DATA chunk's body
    children: list['Chunk'] = field(default_factory=list)  # a FOLD chunk's children

    @property
    def id(self) -> str:
        return self.cid.decode('latin-1')

    @property
    def label(self) -> str:
        return self.name.rstrip(b'\x00').decode('latin-1')


@dataclass
class Chunky:
    header: bytes
    chunks: list[Chunk]


def _parse(data: bytes, start: int, end: int) -> list[Chunk]:
    out, pos = [], start
    while pos < end:
        kind, cid = data[pos:pos + 4], data[pos + 4:pos + 8]
        if kind not in (b'DATA', b'FOLD'):
            raise ValueError(f'no chunk at {pos:#x}: {kind!r}')
        version, size, name_len = struct.unpack_from('<III', data, pos + 8)
        extra = data[pos + 20:pos + 28]
        name = data[pos + 28:pos + 28 + name_len]
        body = pos + 28 + name_len
        if body + size > end:
            raise ValueError(f'chunk {kind!r}{cid!r} at {pos:#x} runs past its parent')
        chunk = Chunk(kind, cid, version, extra, name)
        if kind == b'FOLD':
            chunk.children = _parse(data, body, body + size)
        else:
            chunk.data = data[body:body + size]
        out.append(chunk)
        pos = body + size
    return out


def read(data: bytes) -> Chunky:
    if not data.startswith(SIGNATURE):
        raise ValueError('not a Relic Chunky file')
    (header_size,) = struct.unpack_from('<I', data, len(SIGNATURE) + 8)
    return Chunky(data[:header_size], _parse(data, header_size, len(data)))


def _write(chunk: Chunk) -> bytes:
    body = b''.join(_write(child) for child in chunk.children) if chunk.kind == b'FOLD' else chunk.data
    return (chunk.kind + chunk.cid + struct.pack('<III', chunk.version, len(body), len(chunk.name))
            + chunk.extra + chunk.name + body)


def write(chunky: Chunky) -> bytes:
    return chunky.header + b''.join(_write(chunk) for chunk in chunky.chunks)


def walk(chunks: list[Chunk], parent: Chunk | None = None):
    """Every chunk under `chunks`, depth first, with its parent."""
    for chunk in chunks:
        yield chunk, parent
        if chunk.kind == b'FOLD':
            yield from walk(chunk.children, chunk)


# --- Strings -------------------------------------------------------------------------------------------

def _string(data: bytes, pos: int) -> tuple[str, int]:
    (length,) = struct.unpack_from('<I', data, pos)
    return data[pos + 4:pos + 4 + length].decode('latin-1'), pos + 4 + length


def pack(text: str) -> bytes:
    """A string as the .rgo and .rgm data store it: its 32-bit length, then its bytes."""
    raw = text.encode('latin-1')
    return struct.pack('<I', len(raw)) + raw


_pack = pack


# --- .rgo variables (DATADTBP) ---------------------------------------------------------------------------

@dataclass
class Variable:
    name: str
    values: list[str]
    default: str


def read_variables(body: bytes) -> tuple[list[str], list[Variable], bytes]:
    (count,) = struct.unpack_from('<I', body, 0)
    pos, events = 4, []
    for _ in range(count):
        event, pos = _string(body, pos)
        events.append(event)
    (count,) = struct.unpack_from('<I', body, pos)
    pos += 4
    variables = []
    for _ in range(count):
        name, pos = _string(body, pos)
        (values_count,) = struct.unpack_from('<I', body, pos)
        pos += 4
        values = []
        for _ in range(values_count):
            value, pos = _string(body, pos)
            values.append(value)
        default, pos = _string(body, pos)
        variables.append(Variable(name, values, default))
    return events, variables, body[pos:]


def write_variables(events: list[str], variables: list[Variable], rest: bytes) -> bytes:
    out = struct.pack('<I', len(events)) + b''.join(_pack(event) for event in events)
    out += struct.pack('<I', len(variables))
    for variable in variables:
        out += _pack(variable.name) + struct.pack('<I', len(variable.values))
        out += b''.join(_pack(value) for value in variable.values) + _pack(variable.default)
    return out + rest


# --- .rgo mesh selectors (DATAMSD version 2) -----------------------------------------------------------

def read_selector(body: bytes) -> tuple[str, list[str], bytes]:
    name, pos = _string(body, 0)
    (count,) = struct.unpack_from('<I', body, pos)
    pos += 4
    meshes = []
    for _ in range(count):
        mesh, pos = _string(body, pos)
        meshes.append(mesh)
    return name, meshes, body[pos:]


def write_selector(name: str, meshes: list[str], rest: bytes) -> bytes:
    return _pack(name) + struct.pack('<I', len(meshes)) + b''.join(_pack(mesh) for mesh in meshes) + rest


# --- .rgo conditions (DATACNBP) ----------------------------------------------------------------------

@dataclass
class Condition:
    kind: int  # 1 an event, 2 a variable's value, 3 a number, 4 a range
    negate: bool
    variable: str
    value: str | bytes | None  # kind 2: the value; kinds 3 and 4: the 8 bytes; kind 1: None
    any_of: bool = False  # flag 1: one of the list's any-of conditions; flag 0: it must hold

    def __str__(self) -> str:
        if self.kind == 2:
            return f"{self.variable} {'!=' if self.negate else '=='} {self.value}"
        if self.kind == 1:
            return f"{'not ' if self.negate else ''}event {self.variable}"
        return f"{self.variable} {'!' if self.negate else ''}~ {self.value.hex()}"


def read_conditions(body: bytes) -> list[Condition]:
    (count,) = struct.unpack_from('<I', body, 0)
    pos, conditions = 4, []
    for _ in range(count):
        kind, negate = struct.unpack_from('<IB', body, pos)
        variable, pos = _string(body, pos + 5)
        if kind == 2:
            value, pos = _string(body, pos)
        elif kind == 1:
            value = None
        elif kind in (3, 4):
            value, pos = body[pos:pos + 8], pos + 8
        else:
            raise ValueError(f'unknown condition kind {kind}')
        conditions.append(Condition(kind, bool(negate), variable, value))
    if len(body) - pos != 4 * count:
        raise ValueError(f'{len(body) - pos} bytes of flags for {count} conditions')
    for condition, flag in zip(conditions, struct.unpack_from(f'<{count}I', body, pos)):
        if flag not in (0, 1):
            raise ValueError(f'unknown condition flag {flag}')
        condition.any_of = bool(flag)
    return conditions


def write_conditions(conditions: list[Condition]) -> bytes:
    out = struct.pack('<I', len(conditions))
    for condition in conditions:
        out += struct.pack('<IB', condition.kind, int(condition.negate)) + _pack(condition.variable)
        if condition.kind == 2:
            out += _pack(condition.value)
        elif condition.kind in (3, 4):
            out += condition.value
    return out + b''.join(struct.pack('<I', int(c.any_of)) for c in conditions)


def holds(conditions: list[Condition], values: dict[str, str]) -> bool:
    """Whether a condition list of variable values (kind 2) holds for `values` (variable name, lower case,
    to its value; a variable not given holds no value): every required condition holds, and one of the
    any-of conditions if there are any."""
    def one(condition: Condition) -> bool:
        if condition.kind != 2:
            raise ValueError(f'{condition}: only conditions on a value are evaluated here')
        equal = values.get(condition.variable.lower(), '').lower() == condition.value.lower()
        return equal != condition.negate
    required = [one(c) for c in conditions if not c.any_of]
    any_of = [one(c) for c in conditions if c.any_of]
    return all(required) and (not any_of or any(any_of))


@dataclass
class Transition:
    kind: int  # 5 from one node to another; 1 in the stock gunners' tree once, with the same node twice ("-|mobile")
    source: str  # node paths below the root node, "|"-separated ("weapon|heavymachinegun|weapon|invisible")
    target: str
    rest: bytes  # 13 bytes of blend settings, kept


def read_transition(body: bytes) -> Transition:
    """A motion tree's FOLDTRNS DATADATA version 4 (its DATAMOTN plays the transition's animation, its
    DATACNBP holds its conditions): the kind, the two node paths and 13 bytes."""
    (kind,) = struct.unpack_from('<I', body, 0)
    source, pos = _string(body, 4)
    target, pos = _string(body, pos)
    if len(body) - pos != 13:
        raise ValueError(f'{source} -> {target}: {len(body) - pos} bytes after the paths')
    return Transition(kind, source, target, body[pos:])


def write_transition(transition: Transition) -> bytes:
    return struct.pack('<I', transition.kind) + _pack(transition.source) + _pack(transition.target) + transition.rest


def read_xref(body: bytes) -> tuple[str, str]:
    """An .rgo DATAXREF (an animation a motion tree plays): the model whose animation file holds it, as
    the data spells it ("Art\\Models\\Races\\Common\\Weapons\\HEAVY_MACHINE_GUNS"), and its name there."""
    model, pos = _string(body, 0)
    name, pos = _string(body, pos)
    if pos != len(body):
        raise ValueError(f'an animation reference of {len(body)} bytes ends at {pos}')
    return model, name


# --- Reading an .rgo ------------------------------------------------------------------------------------

@dataclass
class Selector:
    name: str
    meshes: list[str]
    conditions: list[Condition]


def selectors(chunky: Chunky) -> list[Selector]:
    """The mesh selectors of an .rgo with their conditions (the DATACNBP that follows each DATAMSD)."""
    out = []
    for chunk, _ in walk(chunky.chunks):
        if chunk.kind != b'FOLD' or chunk.cid != b'MSBP':
            continue
        children = chunk.children
        for index, child in enumerate(children):
            if child.cid != b'MSD ' or child.version != 2:
                continue
            name, meshes, _ = read_selector(child.data)
            following = children[index + 1] if index + 1 < len(children) else None
            conditions = read_conditions(following.data) if following is not None and following.cid == b'CNBP' else []
            out.append(Selector(name, meshes, conditions))
    return out


def shows(condition: Condition) -> bool:
    """A condition that holds when its variable is "on": `variable == on` or `variable != off` (the
    Boys rifle's form)."""
    return condition.kind == 2 and condition.value.lower() == ('off' if condition.negate else 'on')


def shown_by(chunky: Chunky) -> set[str]:
    """The variables (lower case) that show some of the object's meshes when they are "on"."""
    return {c.variable.lower() for s in selectors(chunky) for c in s.conditions if shows(c)}


# --- Renaming and markers (held models) -------------------------------------------------------------

def rename_strings(body: bytes, mapping: dict[str, str]) -> tuple[bytes, int]:
    """`body` with every length-prefixed string equal to a key of `mapping` (case as given) replaced by
    its value, and how many were replaced. Only whole strings with their 32-bit length are matched."""
    count = 0
    for old, new in mapping.items():
        before = _pack(old)
        found = body.count(before)
        if found:
            body = body.replace(before, _pack(new))
            count += found
    return body, count


@dataclass
class Marker:
    name: str
    parent: str  # a bone of the mesh, or '' for the model's origin
    transform: tuple  # 12 floats: a 3x3 rotation, then the position
    tail: bytes  # 4 bytes after the transform, kept


def read_markers(body: bytes) -> list[Marker]:
    """An .rgm DATAMRKS: a count, then per marker its name, its parent and 12 floats and 4 bytes."""
    (count,) = struct.unpack_from('<I', body, 0)
    pos, out = 4, []
    for _ in range(count):
        name, pos = _string(body, pos)
        parent, pos = _string(body, pos)
        transform = struct.unpack_from('<12f', body, pos)
        out.append(Marker(name, parent, transform, body[pos + 48:pos + 52]))
        pos += 52
    if pos != len(body):
        raise ValueError(f'markers end at {pos} of {len(body)} bytes')
    return out


def write_markers(markers: list[Marker]) -> bytes:
    return struct.pack('<I', len(markers)) + b''.join(
        _pack(m.name) + _pack(m.parent) + struct.pack('<12f', *m.transform) + m.tail for m in markers)


# --- Frames: bones, mesh nodes and moving a mesh (held models) ----------------------------------------
#
# Measured on Blitzkrieg's M1919A4 and M2HB models (2026-12-02, scripts/test-relic-chunky.py): a transform
# is a 3x3 rotation, stored row by row, and a position, applied to row vectors (p' = p R + t); a bone's
# world transform is its own followed by its parent's. A mesh kept as its own FOLDMESH stores its vertices
# in model space, and its DATANODE names the bone it moves with and that bone's world transform in the
# model as stored (a carried gun's node equals the world transform of carried_hmg_gun_bone).

@dataclass
class Frame:
    rotation: tuple  # 3 rows of 3
    position: tuple

    def apply(self, point) -> tuple:
        return tuple(sum(point[k] * self.rotation[k][j] for k in range(3)) + self.position[j] for j in range(3))

    def turn(self, vector) -> tuple:
        return tuple(sum(vector[k] * self.rotation[k][j] for k in range(3)) for j in range(3))

    def then(self, other: 'Frame') -> 'Frame':
        """This transform followed by `other`."""
        rotation = tuple(tuple(sum(self.rotation[i][k] * other.rotation[k][j] for k in range(3)) for j in range(3)) for i in range(3))
        return Frame(rotation, other.apply(self.position))

    def inverse(self) -> 'Frame':
        rotation = tuple(tuple(self.rotation[j][i] for j in range(3)) for i in range(3))  # orthonormal
        back = Frame(rotation, (0.0, 0.0, 0.0))
        return Frame(rotation, tuple(-x for x in back.apply(self.position)))


def _frame(values) -> Frame:
    return Frame((tuple(values[0:3]), tuple(values[3:6]), tuple(values[6:9])), tuple(values[9:12]))


def _floats(frame: Frame) -> bytes:
    return struct.pack('<12f', *(x for row in frame.rotation for x in row), *frame.position)


def bone_frames(chunky: Chunky) -> dict[str, Frame]:
    """The world transform of every bone of an .rgm (lower-case name): a DATABONE version 7 holds the
    parent's index (-1 for none), 4 bytes, the bone's own transform and 8 bytes."""
    bones = [c for c, _ in walk(chunky.chunks) if c.cid == b'BONE']
    world: list[Frame] = []
    for bone in bones:
        if bone.version != 7 or len(bone.data) != 64:
            raise ValueError(f'{bone.label}: DATABONE version {bone.version}, {len(bone.data)} bytes')
        (parent,) = struct.unpack_from('<i', bone.data, 0)
        own = _frame(struct.unpack_from('<12f', bone.data, 8))
        if parent >= len(world):
            raise ValueError(f'{bone.label}: its parent {parent} comes later')
        world.append(own if parent < 0 else own.then(world[parent]))
    return {bone.label.lower(): frame for bone, frame in zip(bones, world)}


@dataclass
class MeshNode:
    mesh: str
    bone: str  # '' when the mesh moves with the model
    frame: Frame


def read_node(body: bytes) -> MeshNode:
    """A DATANODE of a mesh group: the mesh's name twice, its bone and that bone's world transform."""
    mesh, pos = _string(body, 0)
    again, pos = _string(body, pos)
    bone, pos = _string(body, pos)
    if again != mesh or pos + 48 != len(body):
        raise ValueError(f'{mesh}: an unknown mesh node')
    return MeshNode(mesh, bone, _frame(struct.unpack_from('<12f', body, pos)))


def write_node(node: MeshNode) -> bytes:
    return _pack(node.mesh) + _pack(node.mesh) + _pack(node.bone) + _floats(node.frame)


def _vertex_layout(data: bytes) -> tuple[int, int, int, list[int]]:
    """A FOLDTRIM version 5 DATADATA's vertex block: where it starts, the vertex count and size, and the
    offsets of its packed direction vectors. Known layout only (Blitzkrieg's weapon meshes): usage 0, a
    position of three floats, first; usages 3, 4 and 5 (normal, tangent, binormal: bytes z, y, x, 0, each
    b / 127.5 - 1); usage 8, a texture coordinate, kept."""
    (count,) = struct.unpack_from('<I', data, 0)
    attributes = [struct.unpack_from('<3I', data, 4 + 12 * i) for i in range(count)]
    if [a[0] for a in attributes] != [0, 3, 4, 5, 8] or attributes[0][2] != 4 or any(a[2] != 2 for a in attributes[1:]):
        raise ValueError(f'unknown vertex layout {attributes}')
    start = 4 + 12 * count
    vertices, stride = struct.unpack_from('<2I', data, start)
    if stride != 28:
        raise ValueError(f'vertex size {stride}')
    return start + 8, vertices, stride, [12, 16, 20]


def moved_trim(data: bytes, frame: Frame) -> tuple[bytes, list[tuple]]:
    """A FOLDTRIM version 5 DATADATA with every vertex moved by `frame` (positions, and the normal,
    tangent and binormal turned), and the moved positions."""
    start, vertices, stride, vectors = _vertex_layout(data)
    out, points = bytearray(data), []
    for i in range(vertices):
        at = start + i * stride
        point = frame.apply(struct.unpack_from('<3f', data, at))
        struct.pack_into('<3f', out, at, *point)
        points.append(point)
        for offset in vectors:
            z, y, x, w = data[at + offset:at + offset + 4]
            turned = frame.turn(tuple(b / 127.5 - 1 for b in (x, y, z)))
            x, y, z = (min(255, max(0, round((v + 1) * 127.5))) for v in turned)
            out[at + offset:at + offset + 4] = bytes((z, y, x, w))
    return bytes(out), points


def trim_material(data: bytes) -> str:
    """The material a FOLDTRIM version 5 DATADATA draws with: after the vertices, 4 bytes, the index count,
    the primitive kind, the count again and the 16-bit indices, then the material's name and 12 bytes."""
    start, vertices, stride, _ = _vertex_layout(data)
    pos = start + vertices * stride
    _, indices, kind, again = struct.unpack_from('<4I', data, pos)
    if kind != 3 or indices != again:
        raise ValueError('not a triangle list')
    material, end = _string(data, pos + 16 + 2 * indices)
    if end + 12 != len(data):
        raise ValueError(f'{material}: {len(data) - end} bytes after the material')
    return material


def bounding_volume(points: list[tuple], flag: bytes = b'\x01') -> bytes:
    """A DATABVOL version 2 as the stock meshes store it: a flag byte, the centre and half sizes of the
    box around `points` in model space, and an unturned box (the identity rotation)."""
    low = [min(p[i] for p in points) for i in range(3)]
    high = [max(p[i] for p in points) for i in range(3)]
    centre = [(a + b) / 2 for a, b in zip(low, high)]
    half = [(b - a) / 2 for a, b in zip(low, high)]
    return flag + struct.pack('<15f', *centre, *half, 1, 0, 0, 0, 1, 0, 0, 0, 1)


def mesh_triangles(chunky: Chunky, names: set[str]) -> list[list[tuple]]:
    """The triangles of the named meshes (lower case) of an .rgm whose meshes are their own FOLDTRIM
    version 5 chunks (Blitzkrieg's weapon models), each three (x, y, z) points in model space. A
    FOLDTRIM's DATADATA: a count and that many vertex attributes (12 bytes each), the vertex count and
    size (the first 12 bytes of a vertex are its position), the vertices, then 4 bytes, the index
    count, the primitive kind (3, a triangle list), the index count again and the 16-bit indices."""
    triangles = []
    for chunk, _ in walk(chunky.chunks):
        if chunk.cid != b'TRIM' or chunk.label.lower() not in names:
            continue
        if chunk.version != 5:
            raise ValueError(f'{chunk.label}: FOLDTRIM version {chunk.version}')
        data = next(c for c in chunk.children if c.kind == b'DATA').data
        (count,) = struct.unpack_from('<I', data, 0)
        pos = 4 + 12 * count
        vertices, stride = struct.unpack_from('<2I', data, pos)
        pos += 8
        points = [struct.unpack_from('<3f', data, pos + i * stride) for i in range(vertices)]
        pos += vertices * stride
        _, indices, kind, again = struct.unpack_from('<4I', data, pos)
        if kind != 3 or indices != again or indices % 3:
            raise ValueError(f'{chunk.label}: not a triangle list')
        index = struct.unpack_from(f'<{indices}H', data, pos + 16)
        triangles += [[points[index[i + k]] for k in range(3)] for i in range(0, indices, 3)]
    missing = names - {c.label.lower() for c, _ in walk(chunky.chunks) if c.cid == b'TRIM'}
    if missing:
        raise ValueError(f'no mesh {sorted(missing)}')
    return triangles
