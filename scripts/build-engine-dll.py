"""Hedgefire's engine module: the stock WW2Mod.dll 2.602 without the three hold tests of the
reinforcement code, plus a routine that seats a held squad's new soldier inside
(docs/base-reinforcement.md; config/engine-patch.json; scripts/templates/seat-held-squad.asm).

    tools\\engine-venv\\Scripts\\python scripts\\build-engine-dll.py --write   build, write the module and its report
    tools\\engine-venv\\Scripts\\python scripts\\build-engine-dll.py --check   rebuild and compare with the mod source
"""
import hashlib
import json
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


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def routine_source(template: str, **values: str) -> str:
    """The template without its comments, with its placeholders filled. Keystone reads ';' as a
    statement separator, so the comments are removed rather than passed to it."""
    lines = (line.split(';', 1)[0].rstrip() for line in template.splitlines())
    return '\n'.join(line for line in lines if line).format(**values) + '\n'


def build(stock: bytes, config: dict) -> tuple[bytes, dict]:
    """The patched module and its report. Raises ValueError on any unexpected input."""
    if sha256(stock) != config['stock']['sha256']:
        raise ValueError(f"{config['stock']['file']}: SHA-256 {sha256(stock)} is not the 2.602 module")
    pe = pefile.PE(data=stock, fast_load=True)
    pe.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_BASERELOC']])
    base = pe.OPTIONAL_HEADER.ImageBase
    data = bytearray(stock)

    def put(va: int, old: bytes, new: bytes) -> None:
        at = pe.get_offset_from_rva(va - base)
        if bytes(data[at:at + len(old)]) != old:
            raise ValueError(f'0x{va:08X}: found {bytes(data[at:at + len(old)]).hex()}, expected {old.hex()}')
        data[at:at + len(new)] = new

    for patch in config['patches']:
        put(int(patch['va'], 16), bytes.fromhex(patch['stock']), bytes.fromhex(patch['patched']))

    # The certificate table sits at the end of the file and is invalid after any change.
    security = pe.OPTIONAL_HEADER.DATA_DIRECTORY[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_SECURITY']]
    raw_end = max(s.PointerToRawData + s.SizeOfRawData for s in pe.sections)
    if security.VirtualAddress:
        if (security.VirtualAddress, security.VirtualAddress + security.Size) != (raw_end, len(data)):
            raise ValueError('unexpected certificate table layout')
        struct.pack_into('<II', data, security.get_file_offset(), 0, 0)
        del data[raw_end:]

    # The routine, assembled where the new section starts.
    section = config['section']
    cave_rva = pe.OPTIONAL_HEADER.SizeOfImage
    cave = base + cave_rva
    get_pc = cave + 7  # pushal (1) + pushfd (1) + call (5)

    def relative(slot: str) -> str:
        delta = int(slot, 16) - get_pc
        return f'ebp + {delta:#x}' if delta >= 0 else f'ebp - {-delta:#x}'

    template = (KIT / config['template']).read_text(encoding='ascii')
    source = routine_source(template, group_begin=relative(config['imports']['group_begin']),
                            group_end=relative(config['imports']['group_end']), back=config['hook']['back'])
    code, _ = keystone.Ks(keystone.KS_ARCH_X86, keystone.KS_MODE_32).asm(source, cave)
    code = bytes(code)
    file_align = pe.OPTIONAL_HEADER.FileAlignment
    raw_size = (len(code) + file_align - 1) // file_align * file_align
    table = pe.DOS_HEADER.e_lfanew + 4 + pe.FILE_HEADER.sizeof() + pe.FILE_HEADER.SizeOfOptionalHeader
    header = table + 40 * pe.FILE_HEADER.NumberOfSections
    if header + 40 > pe.OPTIONAL_HEADER.SizeOfHeaders or any(data[header:header + 40]):
        raise ValueError('no room for another section header')
    struct.pack_into('<8sIIIIIIHHI', data, header, section['name'].encode('ascii'), int(section['virtual_size'], 16),
                     cave_rva, raw_size, len(data), 0, 0, 0, 0, int(section['characteristics'], 16))
    struct.pack_into('<H', data, pe.FILE_HEADER.get_file_offset() + 2, pe.FILE_HEADER.NumberOfSections + 1)
    optional = pe.OPTIONAL_HEADER.get_file_offset()
    struct.pack_into('<I', data, optional + 56, cave_rva + int(section['virtual_size'], 16))  # SizeOfImage
    data += code + bytes(raw_size - len(code))

    # The hook: a jump to the routine over three instructions that carry no relocation.
    hook = int(config['hook']['va'], 16)
    jump = b'\xE9' + struct.pack('<i', cave - (hook + 5)) + b'\x90' * 3
    put(hook, bytes.fromhex(config['hook']['stock']), jump)
    for block in pe.DIRECTORY_ENTRY_BASERELOC:
        for entry in block.entries:
            if entry.type and hook - 3 <= base + entry.rva < hook + len(jump):
                raise ValueError(f'a relocation at 0x{base + entry.rva:08X} overlaps the hook')

    struct.pack_into('<I', data, optional + 64, pefile.PE(data=bytes(data), fast_load=True).generate_checksum())
    output = bytes(data)
    report = {
        'stock_sha256': config['stock']['sha256'], 'output': config['output'], 'output_sha256': sha256(output),
        'output_bytes': len(output), 'section_va': f'0x{cave:08X}', 'routine_bytes': len(code),
        'patches': [{'va': p['va'], 'purpose': p['purpose']} for p in config['patches']],
        'hook': {'va': config['hook']['va'], 'purpose': config['hook']['purpose']},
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
        print(f"Wrote {target.relative_to(KIT)}: {report['output_sha256']}, routine {report['routine_bytes']} bytes")
        return 0
    if not target.exists() or target.read_bytes() != output:
        print(f'{target.relative_to(KIT)} differs from the build: run --write')
        return 1
    print(f"{target.relative_to(KIT)} matches the build ({report['output_sha256']})")
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
