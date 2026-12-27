"""Select and install the approved cosmetic variants before launching CoH."""
from __future__ import annotations
from contextlib import contextmanager
import ctypes
from ctypes import wintypes
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import random
import shutil
import tempfile
from places import GAME, KIT

MOD = GAME / 'Hedgefire'
STATE = KIT / 'reports' / 'branding-state.json'
CATALOG = 'Branding/catalog.json'
ALLOWED = {Path('Data/art/ui/textures/textures_fe'), Path('Data/art/ui/textures/hedgefire'), Path('Data/scenarios')}
# Stock title-logo textures (Data/art/ui/textures/textures_fe/<name>.rgt) that the mod overrides with
# the Hedgefire wordmark at their original sizes: the four main-menu logos and the two pause-menu ones.
TITLE_LOGOS = ('coh logo', 'coh_of_logo', 'coh_of_gold_logo', 'coh_of_logo_gold', 'tov_logo', 'tov_logo_small', 'coh_logo_small')


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def inside(root, relative):
    path = root / relative
    if not path.resolve().is_relative_to(root.resolve()) or path.is_symlink():
        raise ValueError(f'Unsafe mod path: {relative}')
    return path


def choose_variant(previous=None, rng=None):
    return (rng or random.SystemRandom()).choice([x for x in 'abc' if x != previous])


def load_catalog(mod_root):
    catalog = json.loads(inside(mod_root, CATALOG).read_text(encoding='utf-8'))
    if catalog.get('version') != 1 or catalog.get('brand') != 'Hedgefire':
        raise ValueError('Unsupported branding catalog')
    return catalog


def build_plan(mod_root, catalog, selection):
    plan = []
    targets = set()
    for surface in ('loading', 'menu'):
        spec = catalog['surfaces'][surface]
        variant = selection[surface]
        if variant not in 'abc' or len(variant) != 1:
            raise ValueError(f'Invalid {surface} variant')
        assets = spec['variants'][variant]
        verified = set()
        for item in spec['targets']:
            relative = Path(item['path'])
            if relative.parent not in ALLOWED or relative.suffix not in ('.rgt', '.tga') or relative in targets:
                raise ValueError(f'Unexpected active texture path: {relative}')
            asset = assets[item['asset']]
            source = inside(mod_root, asset['path'])
            if not Path(asset['path']).is_relative_to('Branding'):
                raise ValueError('Asset must come from the branding catalog')
            if source not in verified:
                if digest(source) != asset['sha256']:
                    raise ValueError(f'Branding asset checksum mismatch: {source.name}')
                verified.add(source)
            plan.append({'source': source, 'target': inside(mod_root, relative), 'path': relative.as_posix(),
                         'sha256': asset['sha256'], 'surface': surface, 'variant': variant})
            targets.add(relative)
    return plan


def atomic_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(prefix=path.name + '.', suffix='.tmp', dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as stream:
            json.dump(data, stream, indent=2)
            stream.write('\n')
        os.replace(temp, path)
    finally:
        Path(temp).unlink(missing_ok=True)


def apply_selection(mod_root, state_file, selection):
    if mod_root.resolve() != mod_root.absolute():
        raise ValueError('The mod root must not redirect through a symbolic link')
    catalog = load_catalog(mod_root)
    plan = build_plan(mod_root, catalog, selection)
    for item in plan:
        target = item['target']
        target.parent.mkdir(parents=True, exist_ok=True)
        fd, name = tempfile.mkstemp(prefix=target.name + '.', suffix='.tmp', dir=target.parent)
        os.close(fd)
        temporary = Path(name)
        try:
            shutil.copyfile(item['source'], temporary)
            os.replace(temporary, target)
        finally:
            temporary.unlink(missing_ok=True)
    state = {'selected_at_utc': datetime.now(timezone.utc).isoformat(), 'selection': selection,
             'files': [{k: item[k] for k in ('path', 'sha256', 'surface', 'variant')} for item in plan],
             'game_started_by_preparation': False}
    atomic_json(state_file, state)
    return state


def verify_active(mod_root=MOD, state_file=STATE):
    if not state_file.exists():
        return ['Branding selection has not been prepared; run Start-Mod.cmd.']
    state = json.loads(state_file.read_text(encoding='utf-8'))
    plan = build_plan(mod_root, load_catalog(mod_root), state['selection'])
    expected = {item['path']: item['sha256'] for item in plan}
    recorded = {item['path']: item['sha256'] for item in state['files']}
    problems = []
    if recorded != expected:
        problems.append('Active branding manifest does not match the selected catalog variants.')
    for item in plan:
        target = item['target']
        if not target.is_file() or digest(target) != item['sha256']:
            problems.append(f'Active branding mismatch: {item["path"]}')
    return problems


# The game, its untouched original started for comparisons, and the separate copy an older Hedgefire
# installed beside it (before the patch moved into RelicCOH.exe, 2026-12-07); and the copy the harness's LAN match
# (scripts/lan_match.py) starts twice, so that nothing else starts, deploys or changes artwork meanwhile.
LAN_TEST_EXECUTABLE = 'HedgefireLanTest.exe'
GAME_EXECUTABLES = ('RelicCOH.exe', 'RelicCOH.exe.original', 'HedgefireCOH.exe', LAN_TEST_EXECUTABLE)


class ProcessEntry(ctypes.Structure):
    """PROCESSENTRY32W, one program of a snapshot."""
    _fields_ = [('dwSize', wintypes.DWORD), ('cntUsage', wintypes.DWORD), ('th32ProcessID', wintypes.DWORD),
                ('th32DefaultHeapID', ctypes.c_size_t), ('th32ModuleID', wintypes.DWORD), ('cntThreads', wintypes.DWORD),
                ('th32ParentProcessID', wintypes.DWORD), ('pcPriClassBase', wintypes.LONG), ('dwFlags', wintypes.DWORD),
                ('szExeFile', wintypes.WCHAR * 260)]


def has_ended(process: int) -> bool:
    """Whether a program Windows still lists has already ended: a game that was killed from outside while it ran stood in the list
    for good, behind a box of its crash handler (2026-12-26, 2026-12-27). One that cannot be asked counts as running."""
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    kernel.OpenProcess.restype = wintypes.HANDLE
    kernel.GetExitCodeProcess.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    handle = kernel.OpenProcess(0x1000, False, process)  # PROCESS_QUERY_LIMITED_INFORMATION
    if not handle:
        return False
    try:
        code = wintypes.DWORD()
        return bool(kernel.GetExitCodeProcess(handle, ctypes.byref(code))) and code.value != 259  # STILL_ACTIVE
    finally:
        kernel.CloseHandle(handle)


def listed_programs() -> list[tuple[int, str]]:
    """The number and the file name, in lower case, of every program in Windows' own snapshot. tasklist.exe, asked until 2026-12-25, hung for
    minutes with a thousand processes on a busy computer."""
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    kernel.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
    kernel.Process32FirstW.argtypes = kernel.Process32NextW.argtypes = [wintypes.HANDLE, ctypes.POINTER(ProcessEntry)]
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    snapshot = kernel.CreateToolhelp32Snapshot(2, 0)  # TH32CS_SNAPPROCESS
    if snapshot == wintypes.HANDLE(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        found, entry = [], ProcessEntry(dwSize=ctypes.sizeof(ProcessEntry))
        more = kernel.Process32FirstW(snapshot, ctypes.byref(entry))
        while more:
            found.append((entry.th32ProcessID, entry.szExeFile.lower()))
            more = kernel.Process32NextW(snapshot, ctypes.byref(entry))
        return found
    finally:
        kernel.CloseHandle(snapshot)


def is_game(name: str, executables: tuple[str, ...] = GAME_EXECUTABLES) -> bool:
    return name.lower() in {executable.lower() for executable in executables}


def running_programs() -> set[str]:
    """The file names, in lower case, of every running program; a copy of the game that has ended is left out."""
    return {name for process, name in listed_programs() if not is_game(name) or not has_ended(process)}


def ended_games(executables: tuple[str, ...] = GAME_EXECUTABLES) -> list[int]:
    """The copies of the game that have ended and are still listed."""
    return [process for process, name in listed_programs() if is_game(name, executables) and has_ended(process)]


def game_running():
    running = running_programs()
    return any(name.lower() in running for name in GAME_EXECUTABLES)


@contextmanager
def preparation_lock():
    path = KIT / 'reports' / 'branding.lock'
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        raise RuntimeError('Another branding preparation is running. If it ended unexpectedly, remove reports/branding.lock.') from None
    try:
        os.close(fd)
        yield
    finally:
        path.unlink(missing_ok=True)
