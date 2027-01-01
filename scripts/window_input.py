"""Post mouse clicks and characters to a process's main window (Windows, no extra packages).

Used by run-runtime-test.py to drive the real front end in the lobby check (--lobby) and by
lan_match.py in the LAN match (--lan). The messages go to the test game's own window: the physical
mouse and keyboard are not used and no window takes the focus. The owner allows such posted input
into the test game's window for the lobby, the disc prompt and the Relic Online login, and for the
LAN match's two games. The camera test also uses individual keys and Alt combinations
in its isolated match (docs/runtime-testing.md).
"""
from __future__ import annotations

import ctypes
import time
from ctypes import wintypes

from window_capture import main_window, user32

WM_KEYDOWN = 0x0100
WM_KEYUP = 0x0101
WM_CHAR = 0x0102
WM_SYSKEYDOWN = 0x0104
WM_SYSKEYUP = 0x0105
VK_MENU = 0x12
WM_MOUSEMOVE = 0x0200
WM_LBUTTONDOWN = 0x0201
WM_LBUTTONUP = 0x0202
MK_LBUTTON = 0x0001
CHARACTER_GAP = 0.05  # seconds between two posted characters; the front end reads one a frame
user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
user32.PostMessageW.restype = wintypes.BOOL


def client_point(width: int, height: int, fx: float, fy: float) -> tuple[int, int]:
    """The client pixel at fractions (fx, fy) of a client area width x height."""
    if not (0 <= fx <= 1 and 0 <= fy <= 1):
        raise ValueError(f'({fx}, {fy}) is outside the window')
    return min(round(fx * width), width - 1), min(round(fy * height), height - 1)


def post_click(pid: int, fx: float, fy: float, *, hover: bool = False) -> tuple[int, int]:
    """Post a left click at (fx, fy), fractions of the client area of the window of `pid`: a move,
    a press and a release. With hover=True only the move is posted. Returns the client point."""
    hwnd = main_window(pid)
    if hwnd is None:
        raise RuntimeError(f'No visible window for process {pid}')
    rect = wintypes.RECT()
    user32.GetClientRect(hwnd, ctypes.byref(rect))
    x, y = client_point(rect.right, rect.bottom, fx, fy)
    point = (y << 16) | x
    messages = ((WM_MOUSEMOVE, 0), (WM_LBUTTONDOWN, MK_LBUTTON), (WM_LBUTTONUP, 0))
    for message, keys in messages[:1] if hover else messages:
        if not user32.PostMessageW(hwnd, message, keys, point):
            raise ctypes.WinError(ctypes.get_last_error())
    return x, y


def post_key(pid: int, key: int, *, hold: float = 0, alt: bool = False) -> None:
    """Post a key to the test window. Camera motion needs several frames before release."""
    if not 0 <= hold <= 1:
        raise ValueError('Key duration must be between zero and one second.')
    hwnd = main_window(pid)
    if hwnd is None:
        raise RuntimeError(f'No visible window for process {pid}')

    def send(code: int, down: bool) -> None:
        scan = user32.MapVirtualKeyW(code, 0) << 16
        if 0x25 <= code <= 0x28:
            scan |= 1 << 24
        message = WM_KEYDOWN if down else WM_KEYUP
        if alt and (down or code != VK_MENU):
            # Windows sends system-key messages while Alt is down.
            message = WM_SYSKEYDOWN if down else WM_SYSKEYUP
            scan |= 1 << 29
        detail = (1 | scan) if down else (0xC0000001 | scan) - (1 << 32)
        if not user32.PostMessageW(hwnd, message, code, detail):
            raise ctypes.WinError(ctypes.get_last_error())

    if alt:
        send(VK_MENU, True)
    try:
        send(key, True)
        try:
            if hold:
                time.sleep(hold)
        finally:
            send(key, False)
    finally:
        if alt:
            send(VK_MENU, False)


def post_text(pid: int, text: str) -> None:
    """Post the characters of `text` to the window of `pid`, for the field that has the caret there."""
    hwnd = main_window(pid)
    if hwnd is None:
        raise RuntimeError(f'No visible window for process {pid}')
    for character in text:
        if not user32.PostMessageW(hwnd, WM_CHAR, ord(character), 1):
            raise ctypes.WinError(ctypes.get_last_error())
        time.sleep(CHARACTER_GAP)
