"""Hedgefire's engine module: the stock WW2Mod.dll 2.602 whose reinforcement code lets a held squad
reinforce wherever it could outside, while its hold has room for one soldier more, and seats the
new soldier inside (docs/base-reinforcement.md; scripts/templates/seat-held-squad.asm), whose
retreating squads take a new retreat order (docs/smart-retreat.md;
scripts/templates/retreat-command.asm), whose lobby options include Hedgefire's
(docs/game-options.md; scripts/templates/game-options.asm, config/game-options.json), and whose
retreats go to the nearest reinforcement point that the smart retreat publishes
(docs/smart-retreat.md, "Revision 2"; scripts/templates/retreat-target.asm), and whose scripts can
press one of the local player's ability buttons (docs/menu-reset.md;
scripts/templates/press-ability.asm); whose crews' picked-up weapons go to their free men
(docs/squad-weapons.md; scripts/templates/crew-weapons.asm); and whose map shows the experience a kill
earns also once the commander tree is complete (docs/company-commanders.md); and whose units speak with the voice of their
own army, whoever's they are (docs/unit-voices.md; scripts/templates/unit-voices.asm); and whose units' levels have a picture each in Stonewall
(docs/stonewall.md; scripts/templates/level-sign.asm); whose conflicts with WASD are moved to Alt during key binding
(docs/camera-zoom.md; scripts/templates/camera-orders.asm); and whose fingerprint, by which a host knows a guest's release, holds the scripts and the
module's own build (docs/release.md; scripts/templates/own-release.asm). Sites and templates: config/engine-patch.json.

The templates' routines are assembled into a new code section (.hfcave), each at its own offset;
each code site branches to its routine, and each pointer site (a vtable slot) points at its
routine. The option table, its value lists and the new options' values are written into a new data
section (.hfdata); each table reference in the stock code (a displacement site) is pointed at it,
and each loop bound or count (an immediate site) follows the larger table. A byte site replaces an
instruction in place, with as many bytes. The module has a
dynamic base, so no patched code byte may carry a relocation, a pointer or displacement site must
carry one (the loader rebases the new address), the data section's own pointers get relocations of
their own (the relocation table is rewritten into a third new section, .hfreloc), and the routines
reach import slots and data relative to their own address.

    local\\tools\\engine-venv\\Scripts\\python scripts\\build-engine-dll.py --write   build, write the patch, the module (not tracked) and the report
    local\\tools\\engine-venv\\Scripts\\python scripts\\build-engine-dll.py --check   rebuild and compare with the mod source

What leaves this PC is the patch alone, mod/patches/HedgefireMod.json (scripts/game_patch.py).
"""
import json
import struct
import sys
from pathlib import Path

import pefile

import game_patch
from pe_patch import NOP, Image, align, assemble, branch, relocation_table, routines, sha256
from places import GAME, KIT, SOURCE

CONFIG = KIT / 'config/engine-patch.json'
REPORT = KIT / 'reports/engine-dll.json'


# Stands in the code for the stamp of the build until the file is whole.
STAMP = struct.pack('<I', 0xC0DEC0DE)


def fourcc(text: str) -> int:
    """An option id as the engine module keeps it: the four letters read as a big-endian number."""
    if len(text) != 4 or not text.isascii():
        raise ValueError(f'option id {text!r} is not four letters')
    return int.from_bytes(text.encode('ascii'), 'big')


def option_data(image: bytes, base: int, data_va: int, spec: dict, options: dict) -> tuple[bytes, dict, list[int], dict]:
    """The data section: the option table (the stock options with the ticker's points extended, then
    Hedgefire's and the Stonewall lobby's, config/game-options.json), every value list, the new options' values, the ticker's
    points and the getters' names. Returns its bytes, its symbols (name: virtual address), the
    offsets of the pointers the loader must rebase, and a summary for the report."""
    table_va, size, count = int(spec['stock_table'], 16), spec['entry_size'], spec['stock_count']
    first = options['first_string_id']
    entries = []
    for index in range(count):
        option_id, label, help_text, default, value_count, numeric, values_va = struct.unpack_from(
            '<7I', image, table_va - base + index * size)
        entries.append({'id': option_id, 'label': label, 'help': help_text, 'default': default, 'numeric': numeric,
                        'values': list(struct.unpack_from(f'<{value_count}I', image, values_va - base))})
    ticker = next((e for e in entries if e['id'] == fourcc(spec['ticker'])), None)
    stock_labels = [label['stock'] for label in options['ticker']['labels'] if 'stock' in label]
    if ticker is None or ticker['values'] != stock_labels or ticker['default'] != options['ticker']['default']:
        raise ValueError(f"the stock {spec['ticker']} option is not the three-value ticker the settings extend")
    ticker['values'] = [label['stock'] if 'stock' in label else first + label['string'] for label in options['ticker']['labels']]
    if len(ticker['values']) != len(options['ticker']['points']):
        raise ValueError('the ticker needs one label per point value')
    added = options['options'] + options['stonewall']
    for option in added:
        if not 0 <= option['default'] < len(option['values']):
            raise ValueError(f"{option['id']}: its default is not one of its values")
        entries.append({'id': fourcc(option['id']), 'label': first + option['label'], 'help': first + option['help'],
                        'default': option['default'], 'numeric': 0, 'values': [first + v for v in option['values']]})
    if len({e['id'] for e in entries}) != len(entries):
        raise ValueError('option ids must be unique')
    data = bytearray(size * len(entries))
    pointers = []
    for index, entry in enumerate(entries):
        values_at = len(data)
        data += struct.pack(f"<{len(entry['values'])}I", *entry['values'])
        struct.pack_into('<7I', data, index * size, entry['id'], entry['label'], entry['help'], entry['default'],
                         len(entry['values']), entry['numeric'], data_va + values_at)
        pointers.append(index * size + 24)
    symbols = {'options': data_va}
    symbols['values'] = data_va + len(data)
    symbols['values_by_index'] = symbols['values'] - 4 * count
    for option in added:
        symbols[f"value_{option['id'].lower()}"] = data_va + len(data)
        data += bytes(4)
    symbols['tickers'] = data_va + len(data)
    data += struct.pack(f"<{len(options['ticker']['points'])}f", *options['ticker']['points'])
    for option in added:
        symbols[f"name_{option['id'].lower()}"] = data_va + len(data)
        data += option['getter'].encode('ascii') + b'\0'
        data += bytes(align(len(data), 4) - len(data))
    numbers = {'option_count': len(entries), 'table_bytes': size * len(entries)}
    summary = {'options': [{'id': e['id'].to_bytes(4, 'big').decode('ascii'), 'values': len(e['values']), 'default': e['default']}
                           for e in entries], 'numbers': numbers}
    return bytes(data), symbols, pointers, summary


def retreat_data(at: int, spec: dict) -> tuple[bytes, dict]:
    """The smart retreat's table (config retreat), from virtual address `at`: the two SCAR names, then
    the count, the owner of the next additions, `capacity` entries {Player *owner, entity id} and whether
    the last choice took one of them, all zero at the start. Returns its bytes and its symbols (name:
    virtual address)."""
    data = bytearray(align(at, 4) - at)
    symbols = {}
    for symbol, name in (('name_clear_retreat_points', spec['clear']), ('name_add_retreat_point', spec['add'])):
        symbols[symbol] = at + len(data)
        data += name.encode('ascii') + b'\0'
        data += bytes(align(at + len(data), 4) - (at + len(data)))
    for symbol, size in (('retreat_count', 4), ('retreat_owner', 4), ('retreat_points', 8 * spec['capacity']), ('retreat_chosen', 4)):
        symbols[symbol] = at + len(data)
        data += bytes(size)
    return bytes(data), symbols


def press_data(at: int, spec: dict) -> tuple[bytes, dict]:
    """The ability press (config press), from virtual address `at`: its SCAR name, then the interface's
    command sender, zero until a game's interface is made. Returns its bytes and its symbols."""
    data = bytearray(align(at, 4) - at)
    name = at + len(data)
    data += spec['name'].encode('ascii') + b'\0'
    data += bytes(align(at + len(data), 4) - (at + len(data)))
    return bytes(data + bytes(4)), {'name_press_ability': name, 'sender': at + len(data)}


def voice_data(at: int) -> tuple[bytes, dict]:
    """The two voice codes ({letters, their address, the next code}) that the units' voices make for a lookup
    (docs/unit-voices.md), from virtual address `at`. Returns their bytes and their symbols."""
    data = bytearray(align(at, 4) - at)
    symbols = {}
    for symbol in ('voice_key', 'soldier_key'):
        symbols[symbol] = at + len(data)
        data += bytes(12)
    return bytes(data), symbols


def sign_data(at: int, spec: dict) -> tuple[bytes, dict]:
    """The names for the picture of a unit's level (config level_sign), from virtual address `at`: the picture's, whose last two
    characters the routine writes for each level, then those of its art object and of the two widgets. Returns their bytes and
    their symbols."""
    picture = spec['picture'].encode('ascii')
    if not picture.endswith(b'00'):
        raise ValueError(f"level_sign: {spec['picture']!r} does not end with the two digits of a level")
    data, tens = picture + b'\0', at + len(picture) - 2
    symbols = {'level_picture': at, 'level_tens': tens, 'level_units': tens + 1}
    for name in ('art', 'squad', 'vehicle'):
        symbols[f'level_{name}'] = at + len(data)
        data += spec[name].encode('ascii') + b'\0'
    return data, symbols


def stamp(data: bytearray) -> str:
    """Write four bytes of the file's own SHA-256 into it in place of STAMP, so that no two builds have the same; returns them in hex."""
    if data.count(STAMP) != 1:
        raise ValueError(f'the place for the stamp of the build is there {data.count(STAMP)} times')
    own = bytes.fromhex(sha256(bytes(data)))[:4]
    at = data.index(STAMP)
    data[at:at + 4] = own
    return own.hex()


def build(stock: bytes, config: dict) -> tuple[bytes, dict]:
    """The patched module and its report. Raises ValueError on any unexpected input."""
    if sha256(stock) != config['stock']['sha256']:
        raise ValueError(f"{config['stock']['file']}: SHA-256 {sha256(stock)} is not the 2.602 module")
    image = Image(stock)
    pe, base = image.pe, image.base
    image.strip_certificate()

    # Where the three new sections go: code, data, then the relocation table.
    section_align = pe.OPTIONAL_HEADER.SectionAlignment
    cave_rva = pe.OPTIONAL_HEADER.SizeOfImage
    cave_size = int(config['section']['virtual_size'], 16)
    data_rva = cave_rva + align(cave_size, section_align)
    data_size = int(config['data_section']['virtual_size'], 16)
    reloc_rva = data_rva + align(data_size, section_align)
    cave, data_va = base + cave_rva, base + data_rva

    # The data, then the routines that reach it and the import slots relative to their anchors.
    options = json.loads((KIT / config['options']['settings']).read_text(encoding='utf-8'))
    content, symbols, pointers, summary = option_data(pe.get_memory_mapped_image(), base, data_va, config['options'], options)
    retreat, retreat_symbols = retreat_data(data_va + len(content), config['retreat'])
    content += retreat
    symbols.update(retreat_symbols)
    press, press_symbols = press_data(data_va + len(content), config['press'])
    content += press
    symbols.update(press_symbols)
    voices, voice_symbols = voice_data(data_va + len(content))
    content += voices
    symbols.update(voice_symbols)
    sign, sign_symbols = sign_data(data_va + len(content), config['level_sign'])
    content += sign
    symbols.update(sign_symbols)
    content += bytes(align(len(content), 2) - len(content))
    symbols['own_scripts'] = data_va + len(content)
    content += (config['own_scripts'] + '\0').encode('utf-16-le')
    if len(content) > data_size:
        raise ValueError(f'the data ({len(content)} bytes) does not fit its section ({data_size:#x})')
    template = '\n'.join((KIT / path).read_text(encoding='ascii') for path in config['templates'])
    imports = {name: int(slot, 16) for name, slot in config['imports'].items()}
    code, placed = assemble(routines(template), cave, cave_size, {**imports, **symbols},
                            {'retreat_capacity': config['retreat']['capacity'], 'level_added': config['level_sign']['added'], 'module_stamp': int.from_bytes(STAMP, 'little'), **{f"default_{option['id'].lower()}": option['default'] for option in options['stonewall']}})
    addresses = {routine['name']: int(routine['va'], 16) for routine in placed}
    relocations, relocation_count = relocation_table(pe, [data_rva + offset for offset in pointers])

    image.add_sections([
        (config['section'], cave_rva, cave_size, code),
        (config['data_section'], data_rva, data_size, content),
        (config['reloc_section'], reloc_rva, len(relocations), relocations),
    ])
    directory = pe.OPTIONAL_HEADER.DATA_DIRECTORY[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_BASERELOC']]
    struct.pack_into('<II', image.data, directory.get_file_offset(), reloc_rva, len(relocations))

    # Each site branches to its routine; the rest of the replaced bytes become nops.
    for site in config['sites']:
        va, old = int(site['va'], 16), bytes.fromhex(site['stock'])
        jump = branch(site['branch'], va, addresses[site['to']])
        if len(jump) > len(old):
            raise ValueError(f'0x{va:08X}: the branch is longer than the replaced bytes')
        image.put(va, old, jump + NOP * (len(old) - len(jump)))

    # Each pointer site (a vtable slot, or an address in an instruction) points at its routine or data. Unlike the code
    # sites it must carry a relocation, so that the loader rebases the new pointer with the image as it did the stock one.
    for site in config.get('pointer_sites', []):
        image.put_address(int(site['va'], 16), int(site['stock'], 16), {**symbols, **addresses}[site['to']])

    # Each displacement site reads the moved option table: its relocated address field points at the
    # same field of the table in the data section.
    stock_table = int(config['options']['stock_table'], 16)
    for site in config.get('disp_sites', []):
        va, old = int(site['va'], 16), bytes.fromhex(site['stock'])
        image.put(va, old[:site['at']], old[:site['at']])  # the opcode bytes are the expected ones
        image.put_address(va + site['at'], stock_table + site['field'], symbols['options'] + site['field'])

    # Each immediate site (a loop bound, a count) takes the larger table's number.
    for site in config.get('imm_sites', []):
        va, old = int(site['va'], 16), bytes.fromhex(site['stock'])
        new = bytearray(old)
        struct.pack_into('<I', new, site['at'], summary['numbers'][site['value']])
        image.put(va, old, bytes(new))

    # Each byte site replaces its instruction in place.
    for site in config.get('byte_sites', []):
        old, new = bytes.fromhex(site['stock']), bytes.fromhex(site['bytes'])
        if len(new) != len(old):
            raise ValueError(f"{site['va']}: {len(new)} bytes in place of {len(old)}")
        image.put(int(site['va'], 16), old, new)

    own = stamp(image.data)
    output = image.finish()
    report = {
        'stock_sha256': config['stock']['sha256'], 'output': config['output'], 'output_sha256': sha256(output),
        'output_bytes': len(output), 'version': config['version'], 'stamp': own, 'section_va': f'0x{cave:08X}',
        'data_section_va': f'0x{data_va:08X}', 'relocations': relocation_count,
        'symbols': {name: f'0x{va:08X}' for name, va in sorted(symbols.items())},
        'options': summary['options'], 'routines': placed,
        'sites': [{'va': s['va'], 'branch': s['branch'], 'to': s['to'], 'purpose': s['purpose']} for s in config['sites']],
        'pointer_sites': [{'va': s['va'], 'to': s['to'], 'purpose': s['purpose']} for s in config.get('pointer_sites', [])],
        'disp_sites': [{'va': s['va'], 'field': s['field']} for s in config.get('disp_sites', [])],
        'imm_sites': [{'va': s['va'], 'value': s['value']} for s in config.get('imm_sites', [])],
        'byte_sites': [{'va': s['va'], 'bytes': s['bytes'], 'purpose': s['purpose']} for s in config.get('byte_sites', [])],
    }
    return output, report


def main(argv: list[str]) -> int:
    if argv not in (['--write'], ['--check']):
        print(__doc__)
        return 2
    config = json.loads(CONFIG.read_text(encoding='utf-8'))
    stock = (GAME / config['stock']['file']).read_bytes()
    output, report = build(stock, config)
    patch = game_patch.make(config['output'], config['stock']['file'], stock, output, [])
    target, patch_file = SOURCE / config['output'], SOURCE / config['patch']
    if argv == ['--write']:
        target.write_bytes(output)
        game_patch.write(patch_file, patch)
        REPORT.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
        sizes = ', '.join(f"{r['name']} {r['bytes']}" for r in report['routines'])
        print(f"Wrote {target.relative_to(KIT)}: {report['output_sha256']}; routines (bytes): {sizes}")
        return 0
    if not patch_file.is_file() or game_patch.read(patch_file) != patch:
        print(f'{patch_file.relative_to(KIT).as_posix()} is not the patch of this build: run --write')
        return 1
    if target.exists() and target.read_bytes() != output:
        print(f'{target.relative_to(KIT)} differs from the build: run --write')
        return 1
    print(f"{target.relative_to(KIT)} matches the build ({report['output_sha256']})")
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
