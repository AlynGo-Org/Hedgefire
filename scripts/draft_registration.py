"""Guard the player's Windows Settings entry when Velopack installs a local release draft."""
from __future__ import annotations

from contextlib import contextmanager
import json
import os
from pathlib import Path
if os.name == 'nt':
    import winreg

KEY = r'Software\Microsoft\Windows\CurrentVersion\Uninstall\AlynGame.Hedgefire'
BACKUP = 'draft-registration-backup.json'
FIELDS = {'DisplayIcon', 'DisplayName', 'DisplayVersion', 'InstallDate', 'InstallLocation', 'Publisher',
          'QuietUninstallString', 'UninstallString', 'EstimatedSize', 'NoModify', 'NoRepair', 'Language'}
Entry = dict[str, tuple[int, str | int]]


def read() -> Entry | None:
    try:
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, KEY)
    except FileNotFoundError:
        return None
    with key:
        children, count, _ = winreg.QueryInfoKey(key)
        if children:
            raise RuntimeError('Unexpected subkey in launcher registration.')
        values = {}
        for i in range(count):
            name, value, kind = winreg.EnumValue(key, i)
            if kind not in (winreg.REG_SZ, winreg.REG_DWORD, winreg.REG_EXPAND_SZ):
                raise RuntimeError('Unexpected launcher registration value type.')
            values[name] = (kind, value)
        return values


def owned(current: Entry, install: Path) -> bool:
    command = f'"{install / "Update.exe"}" --uninstall'
    paths = {'InstallLocation': str(install), 'DisplayIcon': str(install / 'current' / 'Hedgefire.exe'),
             'UninstallString': command, 'QuietUninstallString': command + ' --silent'}
    return all(current.get(k) == (winreg.REG_SZ, v) for k, v in paths.items())


def restore(install: Path, before: Entry | None) -> None:
    current = read()
    if current == before:
        return
    unknown = (set(current or {}) | set(before or {})) - FIELDS
    if (not current or not owned(current, install)
            or any(current.get(name) != (before or {}).get(name) for name in unknown)
            or read() != current):
        raise RuntimeError(f'Check {BACKUP}. An unrelated launcher registration change was left untouched.')
    if before is None:
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, KEY)
    else:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, KEY, 0, winreg.KEY_SET_VALUE) as key:
            for name, pair in before.items():
                if current.get(name) != pair:
                    winreg.SetValueEx(key, name, 0, *pair)
            for name in current.keys() - before.keys():
                winreg.DeleteValue(key, name)
    if read() != before:
        raise RuntimeError(f'Check {BACKUP}. Launcher registration was not restored.')


@contextmanager
def preserve(install: Path):
    """Keep the original typed values outside the installation until restoration is verified."""
    before = read()
    backup = install.parent / BACKUP
    try:
        with backup.open('x', encoding='utf-8') as file:
            json.dump(before, file, indent=2)
    except FileExistsError as error:
        raise RuntimeError(f'Inspect the previous {BACKUP} before another setup.') from error
    try:
        yield
    finally:
        restore(install, before)
        backup.unlink()
