"""Decode original CoH RGT textures to review PNG files; never edits game assets.

Format reference: Corsix Rainman CRgtFile.cpp (LGPL-2.1-or-later),
https://github.com/jbelford/CorsixsModStudio/blob/master/src/rainman/formats/CRgtFile.cpp
Original UI backgrounds exercise raw BGRA/BGR; native unit icons exercise DXTC.
Both storage forms use bottom-up rows, reversed for upright review PNG files.
"""
import argparse
import io
from pathlib import Path
import struct
import zlib
from PIL import Image


def chunks(data, start=36, end=None):
    end = len(data) if end is None else end
    while start < end:
        tag = data[start:start + 8].decode('ascii')
        version, size, name_length = struct.unpack_from('<III', data, start + 8)
        body = start + 28 + name_length
        stop = body + size
        assert stop <= end, (tag, start, stop, end)
        yield tag, version, data[body:stop]
        if tag.startswith('FOLD'):
            yield from chunks(data, body, stop)
        start = stop


def decode(path):
    data = path.read_bytes()
    assert data[:16] == b'Relic Chunky\r\n\x1a\0'
    content = list(chunks(data))
    by_tag = {tag: (version, payload) for tag, version, payload in content}
    if 'DATAATTR' in by_tag and 'DATATFMT' not in by_tag:
        _, width, height = struct.unpack_from('<III', by_tag['DATAATTR'][1])
        raw = by_tag['DATADATA'][1]
        if len(raw) == width * height * 4:
            return Image.frombytes('RGBA', (width, height), raw, 'raw', 'BGRA').transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        if len(raw) == width * height * 3:
            return Image.frombytes('RGB', (width, height), raw, 'raw', 'BGR').transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    if 'DATATFMT' in by_tag:
        fmt = by_tag['DATATFMT'][1]
        width, height, _, _, code = struct.unpack_from('<IIIII', fmt)
        fourcc = {13: b'DXT1', 14: b'DXT3', 15: b'DXT5'}[code]
        manifest = by_tag['DATATMAN'][1]
        pixels = by_tag['DATATDAT'][1]
        count = struct.unpack_from('<I', manifest)[0]
        offset = 0
        mips = []
        for index in range(count):
            raw_size, packed_size = struct.unpack_from('<II', manifest, 4 + index * 8)
            block = pixels[offset:offset + packed_size]
            offset += packed_size
            if raw_size != packed_size:
                block = zlib.decompress(block)
            level, w, h, length = struct.unpack_from('<IIII', block)
            assert len(block[16:]) == length
            mips.append((w * h, w, h, block[16:]))
        _, width, height, pixels = max(mips)
        header = struct.pack('<7I', 124, 0x81007, height, width, len(pixels), 0, 1)
        header += bytes(44)
        header += struct.pack('<II4s5I', 32, 4, fourcc, 0, 0, 0, 0, 0)
        header += struct.pack('<5I', 0x1000, 0, 0, 0, 0)
        # CoH stores DXTC rows bottom-up too. Native upright UI glyphs and the
        # user's in-game screenshot calibrate this independently of our writer.
        image = Image.open(io.BytesIO(b'DDS ' + header + pixels)).convert('RGBA').transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        return image
    raise ValueError([(tag, ver, len(payload), payload[:28].hex()) for tag, ver, payload in content if tag.startswith('DATA')])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    image = decode(args.input)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    image.save(args.output)
    print(f'{args.output}: {image.size[0]}x{image.size[1]}')
