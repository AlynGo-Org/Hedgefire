"""Summarize Company of Heroes crash dumps (read-only): when, where, and which files were loading.

The game's crash reporter (BugSplat) writes a minidump to %TEMP%\\CoH*.dmp for every crash. For
each dump this prints the time, the exception, the faulting module and offset, and the data files
named on the faulting thread's stack (building panel files, attribute files, scenarios), which
usually name the file the game was loading when it crashed. See docs/runtime-testing.md (Crashes).

Needs the `minidump` package, kept out of the system Python in a git-ignored environment:

    python -m venv local\\tools\\diag-venv
    local\\tools\\diag-venv\\Scripts\\python -m pip install minidump==0.0.24
    local\\tools\\diag-venv\\Scripts\\python scripts\\read-crash-dumps.py            (all dumps, oldest first)
    local\\tools\\diag-venv\\Scripts\\python scripts\\read-crash-dumps.py --since 2026-11-09T20:00
"""
from __future__ import annotations

import argparse
import logging
import os
import re
import struct
from datetime import datetime
from pathlib import Path

from minidump.minidumpfile import MinidumpFile

STACK_BYTES = (0x4000, 0x2000, 0x1000)
ESP_OFFSET = 196  # in the x86 CONTEXT record
FILES = re.compile(rb'(?i:data|attrib):[\x20-\x7e]{4,200}?\.(?:puax|rgd|sgb|scar|lua)|Panel\d{3}')


def summary(path: Path) -> dict:
    dump = MinidumpFile.parse(str(path))
    record = dump.exception.exception_records[0]
    address = record.ExceptionRecord.ExceptionAddress
    module = next((m for m in dump.modules.modules if m.baseaddress <= address < m.baseaddress + m.size), None)
    where = f'{Path(module.name).name}+0x{address - module.baseaddress:x}' if module else f'0x{address:08x}'
    code = getattr(record.ExceptionRecord.ExceptionCode, 'value', record.ExceptionRecord.ExceptionCode)
    with path.open('rb') as handle:
        handle.seek(record.ThreadContext.Rva)
        context = handle.read(record.ThreadContext.DataSize)
    esp = struct.unpack_from('<I', context, ESP_OFFSET)[0]
    reader = dump.get_reader()
    stack = b''
    for size in STACK_BYTES:  # the stack may end before the largest window
        try:
            stack = reader.read(esp, size)
            break
        except Exception:  # noqa: BLE001 - the minidump library raises plain Exception for unmapped reads
            continue
    named = []
    for match in FILES.finditer(stack):
        text = match.group().decode('ascii')
        if text.lower() not in (seen.lower() for seen in named):
            named.append(text)
    return {'dump': path.name, 'time': datetime.fromtimestamp(path.stat().st_mtime).isoformat(timespec='seconds'),
            'exception': f'0x{int(code):08X}', 'where': where, 'files_on_stack': named[:8]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--folder', type=Path, default=Path(os.environ.get('TEMP', '.')), help='where the dumps are (default: %%TEMP%%)')
    parser.add_argument('--since', type=datetime.fromisoformat, help='only dumps written at or after this local time')
    args = parser.parse_args()
    logging.getLogger().setLevel(logging.CRITICAL)  # the library logs a traceback for every dump without a PEB
    dumps = sorted(args.folder.glob('CoH*.dmp'), key=lambda p: p.stat().st_mtime)
    if args.since:
        dumps = [p for p in dumps if datetime.fromtimestamp(p.stat().st_mtime) >= args.since]
    for path in dumps:
        try:
            item = summary(path)
        except Exception as error:  # noqa: BLE001 - report an unreadable dump and go on with the others
            print(f'{path.name}: unreadable ({error})')
            continue
        print(f"{item['time']}  {item['dump']}  {item['exception']} at {item['where']}")
        for name in item['files_on_stack']:
            print(f'    {name}')
    print(f'{len(dumps)} dump(s)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
