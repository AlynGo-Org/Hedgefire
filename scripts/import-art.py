"""Bring an image or a video made on the house servers into the project without machine metadata.

The image server writes the calling machine's name into a PNG text chunk and into the JSON sidecar
next to the image; the video server writes it into its sidecar. An image is copied with every text
chunk removed (pixels untouched, nothing re-encoded); a video is remuxed without metadata (streams
copied, nothing re-encoded; needs tools/ffmpeg). Either way the new sidecar keeps only what
reproduces the file: prompt(s), model, seed, size and options.

    python scripts/import-art.py SOURCE.png DESTINATION.png
    python scripts/import-art.py SOURCE.mp4 DESTINATION.mp4
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import struct
import subprocess
import sys

KIT = Path(__file__).resolve().parents[1]
FFMPEG = KIT / 'tools' / 'ffmpeg' / 'ffmpeg.exe'
SIGNATURE = b'\x89PNG\r\n\x1a\n'
# Ancillary chunks that carry free text or machine data.
DROPPED = {b'tEXt', b'zTXt', b'iTXt', b'tIME', b'eXIf'}
KEPT_KEYS = ('negative_prompt', 'model', 'seed', 'aspect_ratio', 'quality', 'width', 'height', 'transparent')
VIDEO_KEYS = ('model', 'mode', 'seed', 'quality', 'aspect_ratio', 'fps', 'segments', 'segment_frames', 'prompt_mode',
              'negative_prompt', 'audio_requested', 'audio_gain_db', 'width', 'height', 'frames', 'duration_s')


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


def sanitize_video_sidecar(record: dict) -> dict:
    clean = {'prompts': record.get('native_prompts') or record.get('shots') or [record.get('request', '')]}
    clean.update({key: record[key] for key in VIDEO_KEYS if key in record})
    if record.get('created'):
        clean['created'] = str(record['created'])[:10]
    return clean


def import_video(source: Path, destination: Path) -> dict:
    destination.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([str(FFMPEG), '-v', 'error', '-y', '-i', str(source), '-map', '0', '-c', 'copy',
                    '-map_metadata', '-1', '-fflags', '+bitexact', str(destination)], check=True)
    sidecar = source.with_suffix('.json')
    if not sidecar.is_file():
        return {}
    record = sanitize_video_sidecar(json.loads(sidecar.read_text(encoding='utf-8')))
    destination.with_suffix('.json').write_text(json.dumps(record, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    return record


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
    is_video = args.source.suffix.lower() == '.mp4'
    record = (import_video if is_video else import_image)(args.source, args.destination)
    print(json.dumps({'imported': args.destination.name, 'sidecar': bool(record)}))
    return 0


if __name__ == '__main__':
    sys.exit(main())
