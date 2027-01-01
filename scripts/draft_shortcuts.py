"""Preserve the two player shortcuts while proving a public installer on this PC."""
from __future__ import annotations

from contextlib import contextmanager
import ctypes
import os
from pathlib import Path, PureWindowsPath
import subprocess


def validate_name(name: str) -> None:
    if not name or PureWindowsPath(name).name != name or name in ('.', '..') or ':' in name:
        raise ValueError('Expected one launcher name.')


def launcher_links(title: str) -> list[Path]:
    """Use the Windows shell paths, including a Desktop redirected to OneDrive."""
    validate_name(title)
    paths = []
    for folder in (0x10, 0x02):  # CSIDL_DESKTOPDIRECTORY, CSIDL_PROGRAMS
        location = ctypes.create_unicode_buffer(260)
        if ctypes.windll.shell32.SHGetFolderPathW(None, folder, None, 0, location) != 0 or not location.value:
            raise RuntimeError('Cannot find the player shortcut folders.')
        paths.append(Path(location.value) / (title + '.lnk'))
    return paths


def points_to(link: Path, target: Path) -> bool:
    """Read the actual link target without invoking it. Pass paths as data."""
    script = ("$ErrorActionPreference='Stop'\n"
              "$shell=New-Object -ComObject WScript.Shell\n"
              "if($shell.CreateShortcut($env:HF_LINK).TargetPath -eq $env:HF_TARGET){'yes'}else{'no'}")
    answer = subprocess.run(['powershell.exe', '-NoProfile', '-NonInteractive', '-Command', script],
                            env={**os.environ, 'HF_LINK': str(link), 'HF_TARGET': str(target)},
                            creationflags=subprocess.CREATE_NO_WINDOW, check=True, timeout=30, capture_output=True)
    return answer.stdout.strip() == b'yes'


def contents(link: Path) -> bytes | None:
    if link.is_symlink() or (link.exists() and (not link.is_file() or link.stat().st_nlink != 1)):
        raise RuntimeError('Unexpected player shortcut type.')
    return link.read_bytes() if link.exists() else None


@contextmanager
def preserve(install: Path, title: str, executable: str):
    """Restore changed draft links immediately, even on an exception or Ctrl+C.

    On abrupt process termination the backup remains beside the draft, outside
    the installer tree. Refuse another run over that evidence.
    """
    validate_name(executable)
    target = install / 'current' / executable
    snapshots = {path: contents(path) for path in launcher_links(title)}
    backup = install.parent / 'draft-link-backup'
    if backup.exists():
        raise RuntimeError('Inspect the previous draft-link-backup before starting another setup.')
    backup.mkdir()
    files = []
    for number, data in enumerate(snapshots.values()):
        file = backup / (str(number) + ('.absent' if data is None else '.lnk.bak'))
        file.write_bytes(data or b'')
        files.append(file)
    try:
        yield
    finally:
        failures = []
        for path, old in snapshots.items():
            try:
                new = contents(path)
                if new == old:
                    continue
                if new is not None and (not points_to(path, target) or contents(path) != new):
                    failures.append('unrelated shortcut edit left untouched')
                    continue
                if old is None:
                    path.unlink()
                else:
                    path.write_bytes(old)
                if contents(path) != old:
                    failures.append('shortcut verification failed')
            except (OSError, RuntimeError, subprocess.SubprocessError) as error:
                failures.append(type(error).__name__)
        if failures:
            raise RuntimeError('Check draft-link-backup. ' + ', '.join(failures))
        for file in files:
            file.unlink()
        backup.rmdir()
