"""Hedgefire's engine module: the stock WW2Mod.dll 2.602 whose reinforcement code lets a held squad
reinforce wherever it could outside, while its hold has room for one soldier more, and seats the
new soldier inside (docs/base-reinforcement.md; scripts/templates/seat-held-squad.asm), and whose
retreating squads take a new retreat order (docs/smart-retreat.md;
scripts/templates/retreat-command.asm). Sites and templates: config/engine-patch.json.

The templates' routines are assembled into a new code section (.hfcave), each at its own offset;
each code site branches to its routine, and each pointer site (a vtable slot) points at its
routine. The module has a dynamic base, so no patched code byte may carry a relocation, a pointer
site must carry one (the loader rebases the new pointer), and the routines read import slots
relative to their own address.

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
ROUTINE = re.compile(r'^;@routine\s+(\w+)\s+(0x[0-9A-Fa-f]+)(?:\s+anchor=(\d+))?\s*$')
INT3 = b'\xCC'
NOP = b'\x90'


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def routines(template: str) -> list[dict]:
    """The template's routines in order: name, offset in the section, anchor (where its own
    address points, from its start, for routines that read import slots) and source lines."""
    found = []
    for line in template.splitlines():
        match = ROUTINE.match(line.strip())
        if match:
            found.append({'name': match[1], 'offset': int(match[2], 16),
                          'anchor': int(match[3]) if match[3] else None, 'lines': []})
        elif found:
            found[-1]['lines'].append(line)
    return found


def routine_source(text: str, **values: str) -> str:
    """The source without its comments, with its placeholders filled. Keystone reads ';' as a
    statement separator, so the comments are removed rather than passed to it."""
    lines = (line.split(';', 1)[0].strip() for line in text.splitlines())
    return '\n'.join(line for line in lines if line).format(**values) + '\n'


def relative(slot: str, anchor: int) -> str:
    delta = int(slot, 16) - anchor
    return f'ebp + {delta:#x}' if delta >= 0 else f'ebp - {-delta:#x}'


def assemble(parts: list[dict], cave: int, size: int, imports: dict) -> tuple[bytes, list[dict]]:
    """Every routine at cave + its offset, int3 between them."""
    names = [part['name'] for part in parts]
    if len(set(names)) != len(names) or [p['offset'] for p in parts] != sorted(p['offset'] for p in parts):
        raise ValueError('routine names must be unique and offsets increasing')
    addresses = {part['name']: cave + part['offset'] for part in parts}
    engine = keystone.Ks(keystone.KS_ARCH_X86, keystone.KS_MODE_32)
    code = bytearray()
    placed = []
    for index, part in enumerate(parts):
        start = addresses[part['name']]
        values = {name: f'{address:#x}' for name, address in addresses.items()}
        if part['anchor'] is not None:
            values.update({name: relative(slot, start + part['anchor']) for name, slot in imports.items()})
        assembled = bytes(engine.asm(routine_source('\n'.join(part['lines']), **values), start)[0])
        limit = parts[index + 1]['offset'] if index + 1 < len(parts) else size
        if part['offset'] + len(assembled) > limit:
            raise ValueError(f"routine {part['name']} ({len(assembled)} bytes) overruns offset {limit:#x}")
        if part['anchor'] is not None:
            anchor = part['anchor']
            if assembled[anchor - 5:anchor] != b'\xE8\x00\x00\x00\x00' or assembled[anchor:anchor + 1] != b'\x5D':
                raise ValueError(f"routine {part['name']}: anchor {anchor} is not a call to the next instruction followed by pop ebp")
        code += INT3 * (part['offset'] - len(code)) + assembled
        placed.append({'name': part['name'], 'va': f'0x{start:08X}', 'bytes': len(assembled), 'anchor': part['anchor']})
    return bytes(code), placed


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

    # The certificate table sits at the end of the file and is invalid after any change.
    security = pe.OPTIONAL_HEADER.DATA_DIRECTORY[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_SECURITY']]
    raw_end = max(s.PointerToRawData + s.SizeOfRawData for s in pe.sections)
    if security.VirtualAddress:
        if (security.VirtualAddress, security.VirtualAddress + security.Size) != (raw_end, len(data)):
            raise ValueError('unexpected certificate table layout')
        struct.pack_into('<II', data, security.get_file_offset(), 0, 0)
        del data[raw_end:]

    # The routines, assembled where the new section starts.
    section = config['section']
    virtual_size = int(section['virtual_size'], 16)
    cave_rva = pe.OPTIONAL_HEADER.SizeOfImage
    cave = base + cave_rva
    template = '\n'.join((KIT / path).read_text(encoding='ascii') for path in config['templates'])
    code, placed = assemble(routines(template), cave, virtual_size, config['imports'])
    addresses = {routine['name']: int(routine['va'], 16) for routine in placed}
    file_align = pe.OPTIONAL_HEADER.FileAlignment
    raw_size = (len(code) + file_align - 1) // file_align * file_align
    table = pe.DOS_HEADER.e_lfanew + 4 + pe.FILE_HEADER.sizeof() + pe.FILE_HEADER.SizeOfOptionalHeader
    header = table + 40 * pe.FILE_HEADER.NumberOfSections
    if header + 40 > pe.OPTIONAL_HEADER.SizeOfHeaders or any(data[header:header + 40]):
        raise ValueError('no room for another section header')
    struct.pack_into('<8sIIIIIIHHI', data, header, section['name'].encode('ascii'), virtual_size,
                     cave_rva, raw_size, len(data), 0, 0, 0, 0, int(section['characteristics'], 16))
    struct.pack_into('<H', data, pe.FILE_HEADER.get_file_offset() + 2, pe.FILE_HEADER.NumberOfSections + 1)
    optional = pe.OPTIONAL_HEADER.get_file_offset()
    struct.pack_into('<I', data, optional + 56, cave_rva + virtual_size)  # SizeOfImage
    data += code + bytes(raw_size - len(code))

    # Each site branches to its routine; the rest of the replaced bytes become nops.
    for site in config['sites']:
        va, old, target = int(site['va'], 16), bytes.fromhex(site['stock']), addresses[site['to']]
        if site['branch'] == 'jne':
            branch = b'\x0F\x85' + struct.pack('<i', target - (va + 6))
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
        va, old, target = int(site['va'], 16), int(site['stock'], 16), addresses[site['to']]
        at = pe.get_offset_from_rva(va - base)
        if struct.unpack_from('<I', data, at)[0] != old:
            raise ValueError(f"0x{va:08X}: found {struct.unpack_from('<I', data, at)[0]:#010x}, expected {old:#010x}")
        if va not in relocated:
            raise ValueError(f'0x{va:08X}: the pointer carries no relocation')
        struct.pack_into('<I', data, at, target)

    struct.pack_into('<I', data, optional + 64, pefile.PE(data=bytes(data), fast_load=True).generate_checksum())
    output = bytes(data)
    report = {
        'stock_sha256': config['stock']['sha256'], 'output': config['output'], 'output_sha256': sha256(output),
        'output_bytes': len(output), 'section_va': f'0x{cave:08X}', 'routines': placed,
        'sites': [{'va': s['va'], 'branch': s['branch'], 'to': s['to'], 'purpose': s['purpose']} for s in config['sites']],
        'pointer_sites': [{'va': s['va'], 'to': s['to'], 'purpose': s['purpose']} for s in config.get('pointer_sites', [])],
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
