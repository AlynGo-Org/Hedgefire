"""Hedgefire's engine module: the stock WW2Mod.dll 2.602 whose reinforcement code lets a held squad
reinforce wherever it could outside, while its hold has room for one soldier more, and seats the
new soldier inside (docs/base-reinforcement.md; scripts/templates/seat-held-squad.asm), whose
retreating squads take a new retreat order (docs/smart-retreat.md;
scripts/templates/retreat-command.asm), and whose lobby options include Hedgefire's
(docs/game-options.md; scripts/templates/game-options.asm, config/game-options.json). Sites and
templates: config/engine-patch.json.

The templates' routines are assembled into a new code section (.hfcave), each at its own offset;
each code site branches to its routine, and each pointer site (a vtable slot) points at its
routine. The option table, its value lists and the new options' values are written into a new data
section (.hfdata); each table reference in the stock code (a displacement site) is pointed at it,
and each loop bound or count (an immediate site) follows the larger table. The module has a
dynamic base, so no patched code byte may carry a relocation, a pointer or displacement site must
carry one (the loader rebases the new address), the data section's own pointers get relocations of
their own (the relocation table is rewritten into a third new section, .hfreloc), and the routines
reach import slots and data relative to their own address.

    tools\\engine-venv\\Scripts\\python scripts\\build-engine-dll.py --write   build, write the module and its report
    tools\\engine-venv\\Scripts\\python scripts\\build-engine-dll.py --check   rebuild and compare with the mod source
"""
import hashlib
import json
import re
import struct
import sys
from pathlib import Path

import keystone
import pefile

KIT = Path(__file__).resolve().parents[1]
GAME = KIT.parent
CONFIG = KIT / 'config/engine-patch.json'
SOURCE = KIT / 'workspace'
REPORT = KIT / 'reports/engine-dll.json'
ROUTINE = re.compile(r'^;@routine\s+(\w+)\s+(0x[0-9A-Fa-f]+)(?:\s+anchor=(\d+)(?::(\w+))?)?\s*$')
REGISTERS = {'eax': 0, 'ecx': 1, 'edx': 2, 'ebx': 3, 'ebp': 5, 'esi': 6, 'edi': 7}
INT3 = b'\xCC'
NOP = b'\x90'
HIGHLOW = 3


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def align(value: int, to: int) -> int:
    return (value + to - 1) // to * to


def routines(template: str) -> list[dict]:
    """The template's routines in order: name, offset in the section, anchor (where its own
    address points, from its start, for routines that reach import slots or data) with the register
    popped there ('stack' when the address stays on the stack), and source lines."""
    found = []
    for line in template.splitlines():
        match = ROUTINE.match(line.strip())
        if match:
            register = match[4] or ('ebp' if match[3] else None)
            if register is not None and register != 'stack' and register not in REGISTERS:
                raise ValueError(f'routine {match[1]}: unknown anchor register {register}')
            found.append({'name': match[1], 'offset': int(match[2], 16),
                          'anchor': int(match[3]) if match[3] else None, 'register': register, 'lines': []})
        elif found:
            found[-1]['lines'].append(line)
    return found


def routine_source(text: str, **values: str) -> str:
    """The source without its comments, with its placeholders filled. Keystone reads ';' as a
    statement separator, so the comments are removed rather than passed to it."""
    lines = (line.split(';', 1)[0].strip() for line in text.splitlines())
    return '\n'.join(line for line in lines if line).format(**values) + '\n'


def relative(target: int, anchor: int, register: str) -> str:
    """`register + delta` (or `- delta`): the target measured from the anchor held in register."""
    delta = target - anchor
    return f'{register} + {delta:#x}' if delta >= 0 else f'{register} - {-delta:#x}'


def offset_text(target: int, anchor: int) -> str:
    """`+ delta` or `- delta` from the anchor to target, to follow a register in an operand."""
    delta = target - anchor
    return f'+ {delta:#x}' if delta >= 0 else f'- {-delta:#x}'


def assemble(parts: list[dict], cave: int, size: int, symbols: dict) -> tuple[bytes, list[dict]]:
    """Every routine at cave + its offset, int3 between them. In a routine with an anchor, {name}
    is `register + delta` for each symbol (an import slot or a data address, by its virtual
    address), and {name_d} is `+ delta` or `- delta` for each symbol and routine."""
    names = [part['name'] for part in parts]
    if len(set(names)) != len(names) or [p['offset'] for p in parts] != sorted(p['offset'] for p in parts):
        raise ValueError('routine names must be unique and offsets increasing')
    if set(names) & set(symbols):
        raise ValueError(f'names used both by a routine and a symbol: {sorted(set(names) & set(symbols))}')
    addresses = {part['name']: cave + part['offset'] for part in parts}
    engine = keystone.Ks(keystone.KS_ARCH_X86, keystone.KS_MODE_32)
    code = bytearray()
    placed = []
    for index, part in enumerate(parts):
        start = addresses[part['name']]
        values = {name: f'{address:#x}' for name, address in addresses.items()}
        if part['anchor'] is not None:
            anchor = start + part['anchor']
            if part['register'] != 'stack':
                values.update({name: relative(va, anchor, part['register']) for name, va in symbols.items()})
            values.update({f'{name}_d': offset_text(va, anchor) for name, va in {**symbols, **addresses}.items()})
        assembled = bytes(engine.asm(routine_source('\n'.join(part['lines']), **values), start)[0])
        limit = parts[index + 1]['offset'] if index + 1 < len(parts) else size
        if part['offset'] + len(assembled) > limit:
            raise ValueError(f"routine {part['name']} ({len(assembled)} bytes) overruns offset {limit:#x}")
        if part['anchor'] is not None:
            anchor = part['anchor']
            if assembled[anchor - 5:anchor] != b'\xE8\x00\x00\x00\x00':
                raise ValueError(f"routine {part['name']}: anchor {anchor} does not follow a call to the next instruction")
            register = part['register']
            if register != 'stack' and assembled[anchor:anchor + 1] != bytes([0x58 + REGISTERS[register]]):
                raise ValueError(f"routine {part['name']}: anchor {anchor} is not followed by pop {register}")
        code += INT3 * (part['offset'] - len(code)) + assembled
        placed.append({'name': part['name'], 'va': f'0x{start:08X}', 'bytes': len(assembled),
                       'anchor': part['anchor'], 'register': part['register']})
    return bytes(code), placed


def fourcc(text: str) -> int:
    """An option id as the engine module keeps it: the four letters read as a big-endian number."""
    if len(text) != 4 or not text.isascii():
        raise ValueError(f'option id {text!r} is not four letters')
    return int.from_bytes(text.encode('ascii'), 'big')


def option_data(image: bytes, base: int, data_va: int, spec: dict, options: dict) -> tuple[bytes, dict, list[int], dict]:
    """The data section: the option table (the stock options with the ticker's points extended, then
    Hedgefire's, config/game-options.json), every value list, the new options' values, the ticker's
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
    for option in options['options']:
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
    for option in options['options']:
        symbols[f"value_{option['id'].lower()}"] = data_va + len(data)
        data += bytes(4)
    symbols['tickers'] = data_va + len(data)
    data += struct.pack(f"<{len(options['ticker']['points'])}f", *options['ticker']['points'])
    for option in options['options']:
        symbols[f"name_{option['id'].lower()}"] = data_va + len(data)
        data += option['getter'].encode('ascii') + b'\0'
        data += bytes(align(len(data), 4) - len(data))
    numbers = {'option_count': len(entries), 'table_bytes': size * len(entries)}
    summary = {'options': [{'id': e['id'].to_bytes(4, 'big').decode('ascii'), 'values': len(e['values']), 'default': e['default']}
                           for e in entries], 'numbers': numbers}
    return bytes(data), symbols, pointers, summary


def relocation_table(pe: pefile.PE, extra_rvas: list[int]) -> tuple[bytes, int]:
    """The stock base relocations with a HIGHLOW entry for each of extra_rvas, as blocks by page.
    Returns the table and how many entries it holds."""
    pages: dict[int, list[int]] = {}
    for block in pe.DIRECTORY_ENTRY_BASERELOC:
        for entry in block.entries:
            if entry.type:
                pages.setdefault(entry.rva & ~0xFFF, []).append((entry.type << 12) | (entry.rva & 0xFFF))
    for rva in extra_rvas:
        pages.setdefault(rva & ~0xFFF, []).append((HIGHLOW << 12) | (rva & 0xFFF))
    table = bytearray()
    entries = 0
    for page in sorted(pages):
        words = sorted(pages[page])
        entries += len(words)
        if len(words) % 2:
            words.append(0)  # an absolute entry pads the block to four bytes
        table += struct.pack('<II', page, 8 + 2 * len(words)) + struct.pack(f'<{len(words)}H', *words)
    return bytes(table), entries


def build(stock: bytes, config: dict) -> tuple[bytes, dict]:
    """The patched module and its report. Raises ValueError on any unexpected input."""
    if sha256(stock) != config['stock']['sha256']:
        raise ValueError(f"{config['stock']['file']}: SHA-256 {sha256(stock)} is not the 2.602 module")
    pe = pefile.PE(data=stock, fast_load=True)
    pe.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_BASERELOC']])
    base = pe.OPTIONAL_HEADER.ImageBase
    data = bytearray(stock)
    relocated = {base + entry.rva for block in pe.DIRECTORY_ENTRY_BASERELOC for entry in block.entries if entry.type}

    def put(va: int, old: bytes, new: bytes) -> None:
        at = pe.get_offset_from_rva(va - base)
        if bytes(data[at:at + len(old)]) != old:
            raise ValueError(f'0x{va:08X}: found {bytes(data[at:at + len(old)]).hex()}, expected {old.hex()}')
        if any(va - 3 <= address < va + len(old) for address in relocated):
            raise ValueError(f'0x{va:08X}: a relocation overlaps the patched bytes')
        data[at:at + len(new)] = new

    def put_address(va: int, old: int, new: int) -> None:
        """A relocated dword (a pointer, or an instruction's displacement): rebased with the image."""
        at = pe.get_offset_from_rva(va - base)
        if struct.unpack_from('<I', data, at)[0] != old:
            raise ValueError(f"0x{va:08X}: found {struct.unpack_from('<I', data, at)[0]:#010x}, expected {old:#010x}")
        if va not in relocated:
            raise ValueError(f'0x{va:08X}: the address carries no relocation')
        struct.pack_into('<I', data, at, new)

    # The certificate table sits at the end of the file and is invalid after any change.
    security = pe.OPTIONAL_HEADER.DATA_DIRECTORY[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_SECURITY']]
    raw_end = max(s.PointerToRawData + s.SizeOfRawData for s in pe.sections)
    if security.VirtualAddress:
        if (security.VirtualAddress, security.VirtualAddress + security.Size) != (raw_end, len(data)):
            raise ValueError('unexpected certificate table layout')
        struct.pack_into('<II', data, security.get_file_offset(), 0, 0)
        del data[raw_end:]

    # Where the three new sections go: code, data, then the relocation table.
    section_align, file_align = pe.OPTIONAL_HEADER.SectionAlignment, pe.OPTIONAL_HEADER.FileAlignment
    cave_rva = pe.OPTIONAL_HEADER.SizeOfImage
    cave_size = int(config['section']['virtual_size'], 16)
    data_rva = cave_rva + align(cave_size, section_align)
    data_size = int(config['data_section']['virtual_size'], 16)
    reloc_rva = data_rva + align(data_size, section_align)
    cave, data_va = base + cave_rva, base + data_rva

    # The data, then the routines that reach it and the import slots relative to their anchors.
    options = json.loads((KIT / config['options']['settings']).read_text(encoding='utf-8'))
    content, symbols, pointers, summary = option_data(pe.get_memory_mapped_image(), base, data_va, config['options'], options)
    if len(content) > data_size:
        raise ValueError(f'the data ({len(content)} bytes) does not fit its section ({data_size:#x})')
    template = '\n'.join((KIT / path).read_text(encoding='ascii') for path in config['templates'])
    imports = {name: int(slot, 16) for name, slot in config['imports'].items()}
    code, placed = assemble(routines(template), cave, cave_size, {**imports, **symbols})
    addresses = {routine['name']: int(routine['va'], 16) for routine in placed}
    relocations, relocation_count = relocation_table(pe, [data_rva + offset for offset in pointers])

    table = pe.DOS_HEADER.e_lfanew + 4 + pe.FILE_HEADER.sizeof() + pe.FILE_HEADER.SizeOfOptionalHeader
    new_sections = [
        (config['section'], cave_rva, cave_size, code),
        (config['data_section'], data_rva, data_size, content),
        (config['reloc_section'], reloc_rva, len(relocations), relocations),
    ]
    for index, (section, rva, virtual_size, body) in enumerate(new_sections):
        header = table + 40 * (pe.FILE_HEADER.NumberOfSections + index)
        if header + 40 > pe.OPTIONAL_HEADER.SizeOfHeaders or any(data[header:header + 40]):
            raise ValueError('no room for another section header')
        raw_size = align(len(body), file_align)
        struct.pack_into('<8sIIIIIIHHI', data, header, section['name'].encode('ascii'), virtual_size,
                         rva, raw_size, len(data), 0, 0, 0, 0, int(section['characteristics'], 16))
        data += body + bytes(raw_size - len(body))
    struct.pack_into('<H', data, pe.FILE_HEADER.get_file_offset() + 2, pe.FILE_HEADER.NumberOfSections + len(new_sections))
    optional = pe.OPTIONAL_HEADER.get_file_offset()
    struct.pack_into('<I', data, optional + 56, reloc_rva + align(len(relocations), section_align))  # SizeOfImage
    directory = pe.OPTIONAL_HEADER.DATA_DIRECTORY[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_BASERELOC']]
    struct.pack_into('<II', data, directory.get_file_offset(), reloc_rva, len(relocations))

    # Each site branches to its routine; the rest of the replaced bytes become nops.
    for site in config['sites']:
        va, old, target = int(site['va'], 16), bytes.fromhex(site['stock']), addresses[site['to']]
        if site['branch'] == 'jne':
            branch = b'\x0F\x85' + struct.pack('<i', target - (va + 6))
        elif site['branch'] == 'ja':
            branch = b'\x0F\x87' + struct.pack('<i', target - (va + 6))
        elif site['branch'] == 'jmp':
            branch = b'\xE9' + struct.pack('<i', target - (va + 5))
        else:
            raise ValueError(f"0x{va:08X}: unknown branch {site['branch']}")
        if len(branch) > len(old):
            raise ValueError(f'0x{va:08X}: the branch is longer than the replaced bytes')
        put(va, old, branch + NOP * (len(old) - len(branch)))

    # Each pointer site (a vtable slot) points at its routine. Unlike the code sites it must carry a
    # relocation, so that the loader rebases the new pointer with the image as it did the stock one.
    for site in config.get('pointer_sites', []):
        put_address(int(site['va'], 16), int(site['stock'], 16), addresses[site['to']])

    # Each displacement site reads the moved option table: its relocated address field points at the
    # same field of the table in the data section.
    stock_table = int(config['options']['stock_table'], 16)
    for site in config.get('disp_sites', []):
        va, old = int(site['va'], 16), bytes.fromhex(site['stock'])
        put(va, old[:site['at']], old[:site['at']])  # the opcode bytes are the expected ones
        put_address(va + site['at'], stock_table + site['field'], symbols['options'] + site['field'])

    # Each immediate site (a loop bound, a count) takes the larger table's number.
    for site in config.get('imm_sites', []):
        va, old = int(site['va'], 16), bytes.fromhex(site['stock'])
        new = bytearray(old)
        struct.pack_into('<I', new, site['at'], summary['numbers'][site['value']])
        put(va, old, bytes(new))

    struct.pack_into('<I', data, optional + 64, pefile.PE(data=bytes(data), fast_load=True).generate_checksum())
    output = bytes(data)
    report = {
        'stock_sha256': config['stock']['sha256'], 'output': config['output'], 'output_sha256': sha256(output),
        'output_bytes': len(output), 'version': config['version'], 'section_va': f'0x{cave:08X}',
        'data_section_va': f'0x{data_va:08X}', 'relocations': relocation_count,
        'symbols': {name: f'0x{va:08X}' for name, va in sorted(symbols.items())},
        'options': summary['options'], 'routines': placed,
        'sites': [{'va': s['va'], 'branch': s['branch'], 'to': s['to'], 'purpose': s['purpose']} for s in config['sites']],
        'pointer_sites': [{'va': s['va'], 'to': s['to'], 'purpose': s['purpose']} for s in config.get('pointer_sites', [])],
        'disp_sites': [{'va': s['va'], 'field': s['field']} for s in config.get('disp_sites', [])],
        'imm_sites': [{'va': s['va'], 'value': s['value']} for s in config.get('imm_sites', [])],
    }
    return output, report


def main(argv: list[str]) -> int:
    if argv not in (['--write'], ['--check']):
        print(__doc__)
        return 2
    config = json.loads(CONFIG.read_text(encoding='utf-8'))
    output, report = build((GAME / config['stock']['file']).read_bytes(), config)
    target = SOURCE / config['output']
    if argv == ['--write']:
        target.write_bytes(output)
        REPORT.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
        sizes = ', '.join(f"{r['name']} {r['bytes']}" for r in report['routines'])
        print(f"Wrote {target.relative_to(KIT)}: {report['output_sha256']}; routines (bytes): {sizes}")
        return 0
    if not target.exists() or target.read_bytes() != output:
        print(f'{target.relative_to(KIT)} differs from the build: run --write')
        return 1
    print(f"{target.relative_to(KIT)} matches the build ({report['output_sha256']})")
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
