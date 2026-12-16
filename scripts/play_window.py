"""The window a hand-played scene opens in (run-runtime-test.py --play): large, but never full screen.

The game takes its window size from the player's configuration.lua only; there is no option for it.
PlayWindow therefore writes the size there for one game and puts the player's own size back when the
game has closed. The player's values are kept in a record file meanwhile, so a scene whose runner was
killed is put right by the next run (restore_size). A window does not confine the mouse: the engine
only does that in full screen or with -lockMouse.
"""
from __future__ import annotations

import ctypes
import json
import re
import time
from ctypes import wintypes
from pathlib import Path
from typing import Callable

from window_capture import main_window

# Share of the primary screen, width and height alike: everything is readable and the desktop stays
# in reach around it (2176 by 1224 on a 2560 by 1440 screen).
SCREEN_SHARE = 0.85
# What the game writes back on exit; the prev* pair is its note of the last size that worked.
SIZE_SETTINGS = ('width', 'height', 'prevwidth', 'prevheight')
SM_CXSCREEN, SM_CYSCREEN = 0, 1
SPI_GETWORKAREA = 0x0030
SWP_NOSIZE, SWP_NOZORDER, SWP_NOACTIVATE = 0x0001, 0x0004, 0x0010
# The window came 35 s after the start on 2026-12-16.
WINDOW_SECONDS = 180

user32 = ctypes.WinDLL('user32', use_last_error=True)
user32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, wintypes.UINT]
user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]


def window_size(screen_width: int, screen_height: int) -> tuple[int, int]:
    """The client size of the window: SCREEN_SHARE of the screen, in whole multiples of 8."""
    return tuple(int(side * SCREEN_SHARE) // 8 * 8 for side in (screen_width, screen_height))


def _setting(name: str) -> re.Pattern[bytes]:
    return re.compile(rb'(setting\s*=\s*"' + name.encode() + rb'",\s*value\s*=\s*)(\d+)')


def read_size(configuration: Path) -> dict[str, int]:
    """The player's own values of SIZE_SETTINGS; one the file does not hold is left out."""
    data = configuration.read_bytes()
    found = {name: _setting(name).search(data) for name in SIZE_SETTINGS}
    return {name: int(match.group(2)) for name, match in found.items() if match}


def write_size(configuration: Path, values: dict[str, int]) -> None:
    """Set these settings and leave every other byte of the file as it is."""
    data = configuration.read_bytes()
    for name, value in values.items():
        data, count = _setting(name).subn(lambda match: match.group(1) + str(value).encode(), data)
        if count != 1:
            raise RuntimeError(f'{configuration.name} holds the setting "{name}" {count} times, not once.')
    configuration.write_bytes(data)


def restore_size(configuration: Path, record: Path) -> bool:
    """Put back the player's own size that a scene left in the record. True if there was one."""
    if not record.is_file():
        return False
    write_size(configuration, json.loads(record.read_text(encoding='utf-8')))
    record.unlink()
    return True


class PlayWindow:
    """The player's configuration.lua with the window's size in it, for one game."""

    def __init__(self, configuration: Path, record: Path, size: tuple[int, int] | None = None):
        self.configuration, self.record = configuration, record
        self.size = size or window_size(user32.GetSystemMetrics(SM_CXSCREEN), user32.GetSystemMetrics(SM_CYSCREEN))

    def __enter__(self) -> 'PlayWindow':
        restore_size(self.configuration, self.record)
        own = read_size(self.configuration)
        if not {'width', 'height'} <= own.keys():
            raise RuntimeError(f'{self.configuration} holds no window size; start the game once and set its resolution.')
        self.record.parent.mkdir(parents=True, exist_ok=True)
        self.record.write_text(json.dumps(own), encoding='utf-8')
        write_size(self.configuration, {'width': self.size[0], 'height': self.size[1]})
        return self

    def __exit__(self, *_exc) -> None:
        restore_size(self.configuration, self.record)


def centre(pid: int, size: tuple[int, int], running: Callable[[], bool], seconds: float = WINDOW_SECONDS) -> bool:
    """Wait for the game's window of this client size and move it to the middle of the work area, once
    (the game opens it in the top left corner). False if it never came or the game closed."""
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline and running():
        hwnd = main_window(pid)
        client, frame, area = wintypes.RECT(), wintypes.RECT(), wintypes.RECT()
        if hwnd and user32.GetClientRect(hwnd, ctypes.byref(client)) and (client.right, client.bottom) == size:
            user32.GetWindowRect(hwnd, ctypes.byref(frame))
            user32.SystemParametersInfoW(SPI_GETWORKAREA, 0, ctypes.byref(area), 0)
            left = area.left + max(0, (area.right - area.left - (frame.right - frame.left)) // 2)
            top = area.top + max(0, (area.bottom - area.top - (frame.bottom - frame.top)) // 2)
            return bool(user32.SetWindowPos(hwnd, None, left, top, 0, 0, SWP_NOSIZE | SWP_NOZORDER | SWP_NOACTIVATE))
        time.sleep(0.25)
    return False
