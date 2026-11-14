"""Export the custom build icon and its required native portrait/symbol family."""
from pathlib import Path
import hashlib
import io
import json
import runpy
import struct
import zlib
from PIL import Image

KIT = Path(__file__).resolve().parents[1]
DESIGN = KIT / 'design/elite-mortar-icon-v3'
TEMPLATE = KIT / 'reference/ui-originals/WW2Art/art/ui/ingame/units/unit_allied_mortar.rgt'
TARGET = KIT / 'workspace/Hedgefire/Data/art/ui/ingame/units/unit_hedgefire_elite_mortar.rgt'
reader = runpy.run_path(str(KIT / 'scripts/preview-rgt.py'))
original = TEMPLATE.read_bytes()
entries = list(reader['chunks'](original))
formats = [payload for tag, _, payload in entries if tag == 'DATATFMT']
assert len(formats) == 1
width, height, _, _, code = struct.unpack_from('<IIIII', formats[0])
assert (width, height) == (64, 64)
pixel_format = {14: 'DXT3', 15: 'DXT5'}[code]
with Image.open(DESIGN / 'icon-master.png') as master:
    image = master.convert('RGBA').resize((width, height), Image.Resampling.LANCZOS)
assert image.getextrema()[3] == (0, 255), 'Generated transparency must be retained'
# Discard invisible RGB before block compression, preventing alpha-edge bleed.
image.putdata([(r, g, b, a) if a > 8 else (0, 0, 0, a) for r, g, b, a in image.get_flattened_data()])
image.save(DESIGN / 'icon-64.png')
dds = io.BytesIO()
# The master is upright; CoH DXTC storage uses bottom-up rows.
image.transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(dds, format='DDS', pixel_format=pixel_format)
dds_bytes = dds.getvalue()
assert dds_bytes[84:88] == pixel_format.encode('ascii')
pixels = dds_bytes[128:]
assert len(pixels) == width * height
raw = struct.pack('<IIII', 0, width, height, len(pixels)) + pixels
packed = zlib.compress(raw)
manifest = struct.pack('<III', 1, len(raw), len(packed))
replaced = {'DATATDAT': 0, 'DATATMAN': 0}


def rebuild(start, end):
    chunks = []
    while start < end:
        tag = original[start:start + 8].decode('ascii')
        _, size, name_length = struct.unpack_from('<III', original, start + 8)
        body = start + 28 + name_length
        stop = body + size
        assert stop <= end
        header = bytearray(original[start:body])
        if tag.startswith('FOLD'):
            payload = rebuild(body, stop)
        elif tag == 'DATATDAT':
            payload = packed
            replaced[tag] += 1
        elif tag == 'DATATMAN':
            payload = manifest
            replaced[tag] += 1
        else:
            payload = original[body:stop]
        struct.pack_into('<I', header, 12, len(payload))
        chunks.append(bytes(header) + payload)
        start = stop
    assert start == end
    return b''.join(chunks)


encoded = original[:36] + rebuild(36, len(original))
assert replaced == {'DATATDAT': 1, 'DATATMAN': 1}
TARGET.parent.mkdir(parents=True, exist_ok=True)
TARGET.write_bytes(encoded)
decoded = reader['decode'](TARGET)
with Image.open(io.BytesIO(dds_bytes)) as expected:
    assert decoded.tobytes() == expected.convert('RGBA').transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes(), 'DXT/RGT decoded pixels differ'
assert decoded.size == (64, 64)
assert decoded.getextrema()[3] == (0, 255)

# Independent regression fixture: the stock mortar-shell glyph must be in the
# upper-left corner, as shown in the actual game UI, not the lower-left corner.
native = reader['decode'](TEMPLATE)
def white_count(box):
    return sum(1 for r, g, b, a in native.crop(box).get_flattened_data() if min(r, g, b) > 200 and a > 200)
top_white = white_count((0, 0, 16, 22))
bottom_white = white_count((0, 42, 16, 64))
assert top_white > bottom_white + 20, 'Native mortar glyph orientation is incorrect'
decoded.save(DESIGN / 'icon-export-preview.png')
decoded.resize((256, 256), Image.Resampling.NEAREST).save(DESIGN / 'icon-256-preview.png')
sha = lambda data: hashlib.sha256(data).hexdigest()
family = {
    'production': {
        'target': str(TARGET.relative_to(KIT)).replace('\\', '/'),
        'dimensions': [width, height],
        'sha256': sha(encoded),
        'source': str((DESIGN / 'icon-master.png').relative_to(KIT)).replace('\\', '/'),
        'role': 'Custom native-style Weapons Support Center button',
    }
}
# CoH derives these filenames from the unit icon basename. Supplying only the
# 64px build icon leaves the selection portrait and squad badge magenta/blank.
for role, folder, suffix, dimensions in [
    ('portrait', 'portraits', '_portrait', (104, 72)),
    ('symbol', 'symbols', '_symbol', (36, 36)),
]:
    template = KIT / 'reference/ui-originals/WW2Art/art/ui/ingame' / folder / ('unit_allied_mortar' + suffix + '.rgt')
    target = KIT / 'workspace/Hedgefire/Data/art/ui/ingame' / folder / ('unit_hedgefire_elite_mortar' + suffix + '.rgt')
    native_bytes = template.read_bytes()
    native_image = reader['decode'](template)
    assert native_image.size == dimensions
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(native_bytes)
    assert reader['decode'](target).tobytes() == native_image.tobytes()
    native_image.save(DESIGN / (role + '-preview.png'))
    family[role] = {
        'target': str(target.relative_to(KIT)).replace('\\', '/'),
        'dimensions': list(dimensions),
        'sha256': sha(native_bytes),
        'source': str(template.relative_to(KIT)).replace('\\', '/'),
        'native_bytes_preserved': True,
        'role': 'Native mortar selection portrait' if role == 'portrait' else 'Native mortar world/tracker symbol',
    }
report = {
    'ok': True,
    'icon_revision': 3,
    'template': str(TEMPLATE.relative_to(KIT)).replace('\\', '/'),
    'master': str((DESIGN / 'icon-master.png').relative_to(KIT)).replace('\\', '/'),
    'target': str(TARGET.relative_to(KIT)).replace('\\', '/'),
    'master_sha256': sha((DESIGN / 'icon-master.png').read_bytes()),
    'texture_sha256': sha(encoded),
    'dimensions': [width, height],
    'pixel_format': pixel_format,
    'alpha_extrema': list(decoded.getextrema()[3]),
    'dds_rgt_decoded_pixels_identical': True,
    'storage_vertical_flip_applied': True,
    'native_orientation_verified': True,
    'native_top_left_white_pixels': top_white,
    'native_bottom_left_white_pixels': bottom_white,
    'ui_resource_revision': 4,
    'ui_family_complete': True,
    'ui_family': family,
    'game_started': False,
    'runtime_validation': 'Pending production button, selection portrait, world badge and squad tracker checks',
}
(KIT / 'reports/elite-mortar-icon-verification.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'ok': True, 'ui_family_members': list(family), 'pixel_format': pixel_format, 'transparency': True, 'game_started': False}, indent=2))
