"""Bring an image made on the house image server into the project without its machine metadata.

The server writes the calling machine's name into a PNG text chunk and into the JSON sidecar next
to the image. This copies the PNG with every text chunk removed (pixels untouched, nothing is
re-encoded) and writes a sidecar that keeps only what reproduces the image: prompt, model, seed,
size and options.

    python scripts/import-art.py SOURCE.png DESTINATION.png
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import struct
import sys

SIGNATURE = b'\x89PNG\r\n\x1a\n'
# Ancillary chunks that carry free text or machine data.
DROPPED = {b'tEXt', b'zTXt', b'iTXt', b'tIME', b'eXIf'}
KEPT_KEYS = ('negative_prompt', 'model', 'seed', 'aspect_ratio', 'quality', 'width', 'height', 'transparent')


def strip_png_text(data: bytes) -> bytes:
    if not data.startswith(SIGNATURE):
        raise ValueError('Not a PNG file.')
    output, position = [SIGNATURE], len(SIGNATURE)
    while position < len(data):
        (length,) = struct.unpack('>I', data[position:position + 4])
        kind = data[position + 4:position + 8]
        end = position + 12 + length
        if end > len(data):
            raise ValueError('Truncated PNG chunk.')
        if kind not in DROPPED:
            output.append(data[position:end])
        position = end
        if kind == b'IEND':
            break
    return b''.join(output)


def sanitize_sidecar(record: dict) -> dict:
    clean = {'prompt': record.get('native_prompt') or record.get('request', '')}
    clean.update({key: record[key] for key in KEPT_KEYS if key in record})
    clean.setdefault('negative_prompt', '')
    if record.get('created'):
        clean['created'] = str(record['created'])[:10]
    return clean


def import_image(source: Path, destination: Path) -> dict:
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(strip_png_text(source.read_bytes()))
    sidecar = source.with_suffix('.json')
    if not sidecar.is_file():
        return {}
    record = sanitize_sidecar(json.loads(sidecar.read_text(encoding='utf-8')))
    destination.with_suffix('.json').write_text(json.dumps(record, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    return record


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args(argv)
    record = import_image(args.source, args.destination)
    print(json.dumps({'imported': args.destination.name, 'sidecar': bool(record)}))
    return 0


if __name__ == '__main__':
    sys.exit(main())
