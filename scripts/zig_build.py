"""Compiles the kit's C: Hedgefire's link layer (scripts/build-net-dll.py) and the small programs its tests need
(scripts/test-net-dll.py, scripts/lan_match.py).

The compiler is Zig 0.17.1 in tools/zig (reports/zig-provenance.json), which brings its own headers and libraries for
32-bit Windows: nothing has to be installed, and the same sources give the same bytes in every folder.
"""
from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
ZIG = KIT / 'tools' / 'zig' / 'zig.exe'
VERSION = '0.17.1'
# The game is a 32-bit program. -s leaves out the debug database, whose path would differ from folder to folder.
FLAGS = ['-target', 'x86-windows-gnu', '-std=c17', '-O2', '-s', '-Wall', '-Wextra', '-Werror']


def environment() -> dict[str, str]:
    """The compiler's caches stay beside it, not in the user's profile."""
    cache = ZIG.parent / 'cache'
    return dict(os.environ, ZIG_GLOBAL_CACHE_DIR=str(cache / 'global'), ZIG_LOCAL_CACHE_DIR=str(cache / 'local'))


def zig() -> Path:
    """The pinned compiler; another version would give other bytes."""
    if not ZIG.is_file():
        raise RuntimeError(f'No compiler at {ZIG.relative_to(KIT)}: unpack Zig {VERSION} there (reports/zig-provenance.json).')
    found = subprocess.run([ZIG, 'version'], capture_output=True, text=True, check=True, env=environment()).stdout.strip()
    if found != VERSION:
        raise RuntimeError(f'{ZIG.relative_to(KIT)} is Zig {found}; the kit builds with {VERSION}.')
    return ZIG


def compile_c(sources: list[Path], output: Path, shared: bool = True, libraries: tuple[str, ...] = ('ws2_32',)) -> None:
    """Compile and link the sources into a library, or into a program with shared=False; import libraries may stand among
    them. A warning is an error."""
    with tempfile.TemporaryDirectory(prefix='hedgefire-net-') as folder:
        built = Path(folder) / output.name
        command = [zig(), 'cc', *FLAGS, *(['-shared'] if shared else []), '-o', built, *sources, *(f'-l{name}' for name in libraries)]
        # Run beside the sources: started in a folder above its own, such as the game's, the compiler takes its C library
        # for new files and compiles all of it again, for minutes.
        result = subprocess.run([str(part) for part in command], capture_output=True, text=True, check=False, env=environment(),
                                cwd=sources[0].parent)
        if result.returncode or not built.is_file():
            raise RuntimeError(f'{output.name} did not compile:\n{result.stderr.strip()}')
        shutil.copy2(built, output)  # and nothing else: the compiler leaves an import library beside it


def import_library(definition: Path, output: Path) -> None:
    """The import library of a .def file, for a program that asks a library for functions by their numbers."""
    subprocess.run([zig(), 'dlltool', '-m', 'i386', '-k', '-d', definition, '-l', output], capture_output=True, check=True, env=environment())


def source_hashes(folder: Path) -> dict[str, str]:
    """The SHA-256 of each C source and header, by name, whichever line endings Git gave the file."""
    return {path.name: hashlib.sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest() for path in sorted(folder.glob('*.[ch]'))}
