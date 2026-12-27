"""A copy of the game's executable for the harness's LAN match (scripts/lan_match.py): its first import is a library of the
tests, so that Windows loads that one before the game runs its first line. No byte of the code changes. More pairs of a library
and a symbol are imported after it: NVIDIA's own there makes a notebook give the copy its fast graphics card, as it does the game.

    local\\tools\\engine-venv\\Scripts\\python scripts\\lan_test_executable.py SOURCE TARGET DLL SYMBOL [DLL SYMBOL...]
"""
from __future__ import annotations

import struct
import sys
from pathlib import Path

import pefile

from pe_patch import Image, align

IMPORTS, BOUND_IMPORTS = 1, 11  # indexes of the optional header's data directories
DESCRIPTOR = 20                 # bytes of one library's entry in the import list
SECTION = {'name': '.hftest', 'characteristics': '0xC0000040'}  # data, read and written: Windows fills the addresses in


def with_first_import(source: bytes, dll: str, symbol: str) -> bytes:
    """The executable with `symbol` of `dll` as its first import: a new section holds the longer list, whose other entries
    are the stock ones and point where they did."""
    image = Image(source)
    pe, directories = image.pe, image.pe.OPTIONAL_HEADER.DATA_DIRECTORY
    old = pe.get_offset_from_rva(directories[IMPORTS].VirtualAddress)
    stock = b''
    while any(source[old + len(stock):old + len(stock) + DESCRIPTOR]):
        stock += source[old + len(stock):old + len(stock) + DESCRIPTOR]

    rva = pe.OPTIONAL_HEADER.SizeOfImage
    name_at = DESCRIPTOR + len(stock) + DESCRIPTOR           # ours, the stock ones, an empty one that ends the list
    symbol_at = align(name_at + len(dll) + 1, 4)
    asked_at = align(symbol_at + 2 + len(symbol) + 1, 4)     # two lists of one entry and a zero: asked for, and filled in
    address_at = asked_at + 8
    body = bytearray(address_at + 8)
    body[:DESCRIPTOR] = struct.pack('<5I', rva + asked_at, 0, 0, rva + name_at, rva + address_at)
    body[DESCRIPTOR:DESCRIPTOR + len(stock)] = stock
    body[name_at:name_at + len(dll)] = dll.encode('ascii')
    body[symbol_at + 2:symbol_at + 2 + len(symbol)] = symbol.encode('ascii')
    for at in (asked_at, address_at):
        struct.pack_into('<I', body, at, rva + symbol_at)

    image.add_sections([(SECTION, rva, len(body), bytes(body))])
    struct.pack_into('<II', image.data, directories[IMPORTS].get_file_offset(), rva, name_at)
    struct.pack_into('<II', image.data, directories[BOUND_IMPORTS].get_file_offset(), 0, 0)
    output = image.finish()

    names = [[entry.dll.decode() for entry in pefile.PE(data=data).DIRECTORY_ENTRY_IMPORT] for data in (source, output)]
    if names[1] != [dll, *names[0]]:
        raise ValueError(f'the new import list is wrong: {names[1][:3]}')
    return output


if __name__ == '__main__':
    source_path, target_path, *names = sys.argv[1:]
    executable = Path(source_path).read_bytes()
    for at in range(len(names) - 2, -1, -2):  # the first pair last, so that it stands first
        executable = with_first_import(executable, names[at], names[at + 1])
    Path(target_path).write_bytes(executable)
