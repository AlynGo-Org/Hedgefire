"""Describe compressed ZIP entries without extracting, changing or repacking the published package."""
from __future__ import annotations

import base64
import hashlib
import json
from pathlib import Path
import struct
import zipfile


def describe(package: Path) -> dict:
    """Keep the original headers and directory so even timestamp changes need no new file data."""
    entries = []
    digest = hashlib.sha256()
    with package.open('rb') as stream, zipfile.ZipFile(package) as archive:
        stream.seek(0)
        for item in sorted(archive.infolist(), key=lambda entry: entry.header_offset):
            if item.header_offset != stream.tell() or item.flag_bits & 9:
                raise ValueError('Expected consecutive, unencrypted entries with sizes in local headers.')
            header = stream.read(30)
            if header[:4] != b'PK\x03\x04' or struct.unpack_from('<I', header, 18)[0] != item.compress_size:
                raise ValueError('Invalid local header or unsupported ZIP64 entry.')
            header += stream.read(sum(struct.unpack_from('<HH', header, 26)))
            digest.update(header)
            compressed = hashlib.sha256()
            remaining = item.compress_size
            while remaining:
                chunk = stream.read(min(remaining, 1024 * 1024))
                if not chunk:
                    raise ValueError('Truncated package.')
                digest.update(chunk)
                compressed.update(chunk)
                remaining -= len(chunk)
            entries.append({'Header': base64.b64encode(header).decode('ascii'), 'Size': item.compress_size,
                            'Sha256': compressed.hexdigest()})
        if stream.tell() != archive.start_dir or not entries:
            raise ValueError('Unexpected package layout.')
        tail = stream.read()
        digest.update(tail)
    return {'Format': 1, 'Sha256': digest.hexdigest(), 'Entries': entries, 'Tail': base64.b64encode(tail).decode('ascii')}


def write_index(package: Path, asset: dict) -> None:
    data = describe(package)
    if data['Sha256'] != asset['SHA256'].lower() or package.stat().st_size != asset['Size']:
        raise ValueError('Package hash or size differs from the update feed.')
    content = json.dumps(data, separators=(',', ':')).encode('ascii')
    if len(content) > 2 * 1024 * 1024:
        raise ValueError('The update index exceeds the launcher limit.')
    package.with_name(package.name + '.parts.json').write_bytes(content)
