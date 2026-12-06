"""Post mouse clicks to a process's main window (Windows, no extra packages).

Used by run-runtime-test.py to drive the real front end in the lobby check (--lobby). The messages go
to the test game's own window: the physical mouse does not move and no window takes the focus. The
owner allows such posted clicks into the test game's window for the lobby, the disc prompt and the
Relic Online login (docs/runtime-testing.md).
"""
from __future__ import annotations

import ctypes
from ctypes import wintypes

from window_capture import main_window, user32

WM_MOUSEMOVE = 0x0200
WM_LBUTTONDOWN = 0x0201
WM_LBUTTONUP = 0x0202
MK_LBUTTON = 0x0001
user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
user32.PostMessageW.restype = wintypes.BOOL


def client_point(width: int, height: int, fx: float, fy: float) -> tuple[int, int]:
    """The client pixel at fractions (fx, fy) of a client area width x height."""
    if not (0 <= fx <= 1 and 0 <= fy <= 1):
        raise ValueError(f'({fx}, {fy}) is outside the window')
    return min(round(fx * width), width - 1), min(round(fy * height), height - 1)


def post_click(pid: int, fx: float, fy: float) -> tuple[int, int]:
    """Post a left click at (fx, fy), fractions of the client area of the window of `pid`: a move,
    a press and a release. Returns the client point clicked."""
    hwnd = main_window(pid)
    if hwnd is None:
        raise RuntimeError(f'No visible window for process {pid}')
    rect = wintypes.RECT()
    user32.GetClientRect(hwnd, ctypes.byref(rect))
    x, y = client_point(rect.right, rect.bottom, fx, fy)
    point = (y << 16) | x
    for message, keys in ((WM_MOUSEMOVE, 0), (WM_LBUTTONDOWN, MK_LBUTTON), (WM_LBUTTONUP, 0)):
        if not user32.PostMessageW(hwnd, message, keys, point):
            raise ctypes.WinError(ctypes.get_last_error())
    return x, y
