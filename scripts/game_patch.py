"""The game's two programs as patches: what Hedgefire changes in them, without them (docs/game-options.md, "The executable", and docs/base-reinforcement.md).

A patch says, for each place where our build differs from the game's file, what may stand there (checksums) and what comes there (our bytes), then what is appended.
manage.py deploy and the launcher (Core/Payload/GamePatch.cs) apply it to the file on the PC; whole programs are neither in Git nor in a release. Every place is
compared before anything is made of the file, so another program, or another version of the game, is refused. A file that differs from the known ones elsewhere is
taken: the game's executable is not the same bit for bit on every PC.
"""
from __future__ import annotations

import base64
import hashlib
import json
from pathlib import Path
import re
import struct
import zlib

FORMAT = 1


class PatchError(Exception):
    """The file is not one this patch is for; the message says where."""


def frame(program: bytes) -> tuple[int, list[tuple[int, int]]]:
    """Of a Windows program: where its last section ends (a signature lies behind it), and the fields of its header that say nothing about its code: the
    checksum, and the entry of the signature."""
    pe = struct.unpack_from('<I', program, 0x3C)[0]
    sections, optional_size = struct.unpack_from('<H', program, pe + 6)[0], struct.unpack_from('<H', program, pe + 20)[0]
    optional = pe + 24
    table = optional + optional_size
    end = max(sum(struct.unpack_from('<II', program, table + index * 40 + 16)) for index in range(sections))
    return end, [(optional + 64, optional + 68), (optional + 96 + 4 * 8, optional + 96 + 5 * 8)]


def differences(one: bytes, other: bytes) -> list[tuple[int, int]]:
    """Where two texts of the same length differ, as places from and to."""
    mixed = (int.from_bytes(one, 'little') ^ int.from_bytes(other, 'little')).to_bytes(len(one), 'little')
    return [found.span() for found in re.finditer(rb'[^\0]+', mixed)]


def make(target: str, base: str, stock: bytes, output: bytes, also: list[bytes]) -> dict:
    """The patch that turns `stock` into `output`. `also`: other files of the game that must give the same, such as an earlier build of ours."""
    keep, loose = frame(stock)
    if len(output) < keep:
        raise ValueError(f'{target}: the build is shorter than the sections of the game\'s file')
    places = []
    for start, end in differences(stock[:keep], output[:keep]):
        for cut in sorted({edge for field in loose for edge in field if start < edge < end} | {end}):
            free = any(low <= start and cut <= high for low, high in loose)
            accepted = [] if free else sorted({zlib.crc32(file[start:cut]) for file in (stock, *also)})
            places.append([start, base64.b64encode(output[start:cut]).decode('ascii'), accepted])
            start = cut
    covered = bytearray(keep)
    for start, new, _ in places:
        length = len(base64.b64decode(new))
        covered[start:start + length] = b'\1' * length
    for file in also:
        for start, end in differences(stock[:keep], file[:keep]):
            if not all(covered[start:end]):
                raise ValueError(f'{target}: an earlier build differs at 0x{start:X}, where ours changes nothing')
    patch = {
        'format': FORMAT, 'target': target, 'base': base, 'keep': keep, 'result_size': len(output), 'result_sha256': hashlib.sha256(output).hexdigest(),
        'known_bases': [hashlib.sha256(file).hexdigest() for file in (stock, *also)], 'places': places, 'append': base64.b64encode(zlib.compress(output[keep:], 9)).decode('ascii'),
    }
    for file in (stock, *also):
        if apply(patch, file) != output:
            raise ValueError(f'{target}: the patch does not give the build')
    return patch


def apply(patch: dict, data: bytes) -> bytes:
    """What the patch makes of the game's file. Raises PatchError, naming the place, when the file is another program or version."""
    if patch.get('format') != FORMAT:
        raise PatchError(f"{patch.get('target')}: a patch of format {patch.get('format')} is not known here")
    if hashlib.sha256(data).hexdigest() == patch['result_sha256']:
        return data
    if len(data) < patch['keep']:
        raise PatchError(f"{patch['base']} is too short to be the game's")
    made = bytearray(data[:patch['keep']])
    for start, new, accepted in patch['places']:
        ours = base64.b64decode(new)
        if accepted and zlib.crc32(data[start:start + len(ours)]) not in accepted:
            raise PatchError(f"{patch['base']} is not the game's: it differs at 0x{start:X}")
        made[start:start + len(ours)] = ours
    made += zlib.decompress(base64.b64decode(patch['append']))
    if len(made) != patch['result_size'] or (hashlib.sha256(data).hexdigest() in patch['known_bases'] and hashlib.sha256(made).hexdigest() != patch['result_sha256']):
        raise PatchError(f"{patch['target']}: the patch is damaged")
    return bytes(made)


def write(path: Path, patch: dict) -> None:
    """One line for each place, so that a change of a build reads as a change."""
    head = {key: value for key, value in patch.items() if key not in ('places', 'append')}
    text = json.dumps(head, indent=2)[:-2] + ',\n  "places": [\n' + ',\n'.join('    ' + json.dumps(place) for place in patch['places']) + '\n  ],\n  "append": ' + json.dumps(patch['append']) + '\n}\n'
    if json.loads(text) != patch:
        raise ValueError(f"{patch['target']}: the patch does not survive its file")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='ascii', newline='\n')


def read(path: Path) -> dict:
    return json.loads(path.read_text(encoding='ascii'))
