"""Hedgefire's link layer, Hedgefire\\HedgefireNet.dll, built from net/ (net/README.md; docs/rustdesk-play.md).

    python scripts\\build-net-dll.py --write    build it into the mod source, with its report
    python scripts\\build-net-dll.py --check    build it again elsewhere and compare byte for byte

manage.py check needs no compiler: it compares the library and the sources with the report (net_library_problems).
"""
import hashlib
import json
import sys
import tempfile
from pathlib import Path

from places import KIT, SOURCE
from zig_build import VERSION, compile_c, source_hashes

SOURCES = KIT / 'net'
LIBRARY = SOURCE / 'Hedgefire' / 'HedgefireNet.dll'
REPORT = KIT / 'reports' / 'net-dll.json'


def build() -> bytes:
    """The library, compiled in a folder of its own that is gone afterwards: no path of this PC gets into it."""
    with tempfile.TemporaryDirectory(prefix='hedgefire-net-') as folder:
        output = Path(folder) / LIBRARY.name
        compile_c(sorted(SOURCES.glob('*.c')), output)
        return output.read_bytes()


def main(argv: list[str]) -> int:
    if argv not in (['--write'], ['--check']):
        print(__doc__)
        return 2
    library = build()
    digest = hashlib.sha256(library).hexdigest()
    if argv == ['--write']:
        LIBRARY.write_bytes(library)
        report = {'library': LIBRARY.relative_to(KIT).as_posix(), 'sha256': digest, 'bytes': len(library),
                  'compiler': f'Zig {VERSION}', 'sources': source_hashes(SOURCES)}
        REPORT.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
        print(f'Wrote {LIBRARY.name}: {digest}, {len(library)} bytes')
        return 0
    if not LIBRARY.is_file() or LIBRARY.read_bytes() != library:
        print(f'{LIBRARY.name} in {LIBRARY.parent.relative_to(KIT).as_posix()} differs from the build: run --write')
        return 1
    print(f'{LIBRARY.name} matches the build ({digest})')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
