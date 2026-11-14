"""Read and patch Company of Heroes scenario files (.sgb, Relic Chunky v3).

Facts used here (docs/map-making.md):
- each placed entity is a 56-byte SCEN/GEWD/SMEG/ENTL/ENTY/DATAENTI record: id (u32),
  blueprint index into DATAEBPT (u32), 3x3 rotation (9 floats, row-major), position (3 floats);
- ownership is a per-player list of entity IDs in SMEG/PLLS/PLYR/DATAEGRP;
- TERR/DATAINFO starts with the height grid's column and row counts.
"""
from collections import namedtuple
from pathlib import Path
import struct

HEADER_SIZE = 0x24
CHUNK_HEADER = 28
WORLD = '/FOLDSCEN/FOLDGEWD/FOLDSMEG'
ENTITY_RECORD = f'{WORLD}/FOLDENTL/FOLDENTY/DATAENTI'

Scenario = namedtuple('Scenario', 'data chunks')
Entity = namedtuple('Entity', 'blueprint position rotation owner offset')


def walk(data, start, end, path, visit, max_depth=99):
    """Call visit(path, version, name, data_start, data_end) for every chunk."""
    offset = start
    while offset + CHUNK_HEADER <= end:
        kind, chunk_id = data[offset:offset + 4], data[offset + 4:offset + 8]
        version, size, name_length = struct.unpack_from('<III', data, offset + 8)
        name = data[offset + CHUNK_HEADER:offset + CHUNK_HEADER + name_length].rstrip(b'\0').decode(errors='replace')
        data_start = offset + CHUNK_HEADER + name_length
        data_end = data_start + size
        chunk_path = f"{path}/{(kind + chunk_id).decode(errors='replace')}"
        visit(chunk_path, version, name, data_start, data_end)
        if kind == b'FOLD' and chunk_path.count('/') < max_depth:
            walk(data, data_start, data_end, chunk_path, visit, max_depth)
        offset = data_end


def load(path):
    data = Path(path).read_bytes()
    if not data.startswith(b'Relic Chunky'):
        raise ValueError(f'Not a Relic Chunky file: {path}')
    chunks = {}
    walk(data, HEADER_SIZE, len(data), '', lambda p, v, n, s, e: chunks.setdefault(p, []).append((v, n, s, e)))
    return Scenario(data, chunks)


def blueprints(sc):
    _, _, start, _ = sc.chunks[f'{WORLD}/DATAEBPT'][0]
    count = struct.unpack_from('<I', sc.data, start)[0]
    offset, names = start + 4, []
    for _ in range(count):
        length = struct.unpack_from('<I', sc.data, offset)[0]
        names.append(sc.data[offset + 4:offset + 4 + length].decode('latin-1'))
        offset += 4 + length
    return names


def owners(sc):
    result = {}
    for player, (_, _, start, _) in enumerate(sc.chunks.get(f'{WORLD}/FOLDPLLS/FOLDPLYR/DATAEGRP', [])):
        owned = struct.unpack_from('<I', sc.data, start)[0]
        for entity_id in struct.unpack_from(f'<{owned}I', sc.data, start + 4):
            result[entity_id] = player
    return result


def entities(sc):
    names, owned = blueprints(sc), owners(sc)
    result = {}
    for _, _, start, _ in sc.chunks.get(ENTITY_RECORD, []):
        entity_id, blueprint = struct.unpack_from('<II', sc.data, start)
        rotation = struct.unpack_from('<9f', sc.data, start + 8)
        position = struct.unpack_from('<3f', sc.data, start + 44)
        result[entity_id] = Entity(names[blueprint], position, rotation, owned.get(entity_id), start)
    return result


def terrain_grid(sc):
    _, _, start, _ = sc.chunks['/FOLDSCEN/FOLDGEWD/FOLDTERR/DATAINFO'][0]
    return struct.unpack_from('<II', sc.data, start)


def patch_transforms(sc, updates):
    """Return a copy of the file with new (position, rotation) for the given entity IDs."""
    data = bytearray(sc.data)
    placed = entities(sc)
    for entity_id, (position, rotation) in updates.items():
        offset = placed[entity_id].offset
        struct.pack_into('<9f', data, offset + 8, *rotation)
        struct.pack_into('<3f', data, offset + 44, *position)
    return bytes(data)
