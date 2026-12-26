"""Helpers shared by the builds that patch a copy of a stock game binary: Hedgefire's engine module
(scripts/build-engine-dll.py) and Hedgefire's executable (scripts/build-executable.py).

Routines come from assembly templates. A line `;@routine name 0xOFFSET [anchor=N[:register|stack]]`
starts a routine at that offset of a new code section; the lines up to the next such line are its
source, with comments after ';'. Both binaries have a dynamic base, so a routine holds no absolute
address of the image: it branches by relative jumps and calls, and reaches import slots and data
relative to its own address, through an anchor (a call to the next instruction, then a pop into the
register, or the return address kept on the stack). In a routine with an anchor, {name} is
`register + delta` for each symbol (an import slot or a data address) and {name_d} is `+ delta` or
`- delta` for each symbol and routine; {name} of a routine is its address, and every routine sees the
build's constants (numbers such as an offset or a count) by name.
"""
import hashlib
import re
import struct

import keystone
import pefile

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


def assemble(parts: list[dict], cave: int, size: int, symbols: dict,
             constants: dict | None = None) -> tuple[bytes, list[dict]]:
    """Every routine at cave + its offset, int3 between them, none reaching past size. In a routine
    with an anchor, {name} is `register + delta` for each symbol (an import slot or a data address,
    by its virtual address), and {name_d} is `+ delta` or `- delta` for each symbol and routine.
    Every routine sees each constant as {name}, in hexadecimal."""
    constants = constants or {}
    names = [part['name'] for part in parts]
    if len(set(names)) != len(names) or [p['offset'] for p in parts] != sorted(p['offset'] for p in parts):
        raise ValueError('routine names must be unique and offsets increasing')
    if set(names) & set(symbols):
        raise ValueError(f'names used both by a routine and a symbol: {sorted(set(names) & set(symbols))}')
    if (set(names) | set(symbols)) & set(constants):
        raise ValueError(f'names used both by a constant and a routine or symbol: {sorted((set(names) | set(symbols)) & set(constants))}')
    addresses = {part['name']: cave + part['offset'] for part in parts}
    engine = keystone.Ks(keystone.KS_ARCH_X86, keystone.KS_MODE_32)
    code = bytearray()
    placed = []
    for index, part in enumerate(parts):
        start = addresses[part['name']]
        values = {name: f'{value:#x}' for name, value in constants.items()}
        values.update({name: f'{address:#x}' for name, address in addresses.items()})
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


def branch(kind: str, va: int, target: int) -> bytes:
    """The bytes of a relative branch at va to target: jmp, call, jne or ja."""
    if kind == 'jne':
        return b'\x0F\x85' + struct.pack('<i', target - (va + 6))
    if kind == 'ja':
        return b'\x0F\x87' + struct.pack('<i', target - (va + 6))
    if kind in ('jmp', 'call'):
        return (b'\xE9' if kind == 'jmp' else b'\xE8') + struct.pack('<i', target - (va + 5))
    raise ValueError(f'0x{va:08X}: unknown branch {kind}')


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


class Image:
    """A copy of a stock PE being patched: its parsed headers (with the base relocations), its bytes,
    and writes that check what they replace."""

    def __init__(self, stock: bytes):
        self.pe = pefile.PE(data=stock, fast_load=True)
        self.pe.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_BASERELOC']])
        self.base = self.pe.OPTIONAL_HEADER.ImageBase
        self.data = bytearray(stock)
        self.relocated = {self.base + entry.rva for block in self.pe.DIRECTORY_ENTRY_BASERELOC
                          for entry in block.entries if entry.type}

    def offset(self, va: int) -> int:
        return self.pe.get_offset_from_rva(va - self.base)

    def put(self, va: int, old: bytes, new: bytes) -> None:
        """Replace old by new at va; no relocation may touch the replaced bytes."""
        at = self.offset(va)
        if bytes(self.data[at:at + len(old)]) != old:
            raise ValueError(f'0x{va:08X}: found {bytes(self.data[at:at + len(old)]).hex()}, expected {old.hex()}')
        if any(va - 3 <= address < va + len(old) for address in self.relocated):
            raise ValueError(f'0x{va:08X}: a relocation overlaps the patched bytes')
        self.data[at:at + len(new)] = new

    def put_address(self, va: int, old: int, new: int) -> None:
        """A relocated dword (a pointer, or an instruction's address field): rebased with the image."""
        at = self.offset(va)
        if struct.unpack_from('<I', self.data, at)[0] != old:
            raise ValueError(f"0x{va:08X}: found {struct.unpack_from('<I', self.data, at)[0]:#010x}, expected {old:#010x}")
        if va not in self.relocated:
            raise ValueError(f'0x{va:08X}: the address carries no relocation')
        struct.pack_into('<I', self.data, at, new)

    def strip_certificate(self) -> None:
        """The certificate table sits at the end of the file and is invalid after any change."""
        security = self.pe.OPTIONAL_HEADER.DATA_DIRECTORY[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_SECURITY']]
        raw_end = max(s.PointerToRawData + s.SizeOfRawData for s in self.pe.sections)
        if security.VirtualAddress:
            if (security.VirtualAddress, security.VirtualAddress + security.Size) != (raw_end, len(self.data)):
                raise ValueError('unexpected certificate table layout')
            struct.pack_into('<II', self.data, security.get_file_offset(), 0, 0)
            del self.data[raw_end:]

    def add_sections(self, sections: list[tuple[dict, int, int, bytes]]) -> None:
        """Append sections after the stock ones, each (spec with name and characteristics, its RVA,
        its virtual size, its bytes), and grow the image to the end of the last."""
        pe = self.pe
        table = pe.DOS_HEADER.e_lfanew + 4 + pe.FILE_HEADER.sizeof() + pe.FILE_HEADER.SizeOfOptionalHeader
        file_align, section_align = pe.OPTIONAL_HEADER.FileAlignment, pe.OPTIONAL_HEADER.SectionAlignment
        for index, (section, rva, virtual_size, body) in enumerate(sections):
            header = table + 40 * (pe.FILE_HEADER.NumberOfSections + index)
            if header + 40 > pe.OPTIONAL_HEADER.SizeOfHeaders or any(self.data[header:header + 40]):
                raise ValueError('no room for another section header')
            raw_size = align(len(body), file_align)
            struct.pack_into('<8sIIIIIIHHI', self.data, header, section['name'].encode('ascii'), virtual_size,
                             rva, raw_size, len(self.data), 0, 0, 0, 0, int(section['characteristics'], 16))
            self.data += body + bytes(raw_size - len(body))
        struct.pack_into('<H', self.data, pe.FILE_HEADER.get_file_offset() + 2, pe.FILE_HEADER.NumberOfSections + len(sections))
        _, rva, virtual_size, _ = sections[-1]
        struct.pack_into('<I', self.data, pe.OPTIONAL_HEADER.get_file_offset() + 56, rva + align(virtual_size, section_align))

    def finish(self) -> bytes:
        """The patched file, with its header checksum written."""
        checksum = pefile.PE(data=bytes(self.data), fast_load=True).generate_checksum()
        struct.pack_into('<I', self.data, self.pe.OPTIONAL_HEADER.get_file_offset() + 64, checksum)
        return bytes(self.data)
