"""Capture the client area of a process's main window to a PNG file (Windows, no extra packages).

Used by run-runtime-test.py for screenshots a runtime case asks for (TZ_Capture). The window is
rendered with PrintWindow (PW_RENDERFULLCONTENT), which also works while other windows cover it;
if that yields a black image, the screen area of the window is copied instead. Read-only towards
the game: no input, no focus change.
"""
from __future__ import annotations

import ctypes
import struct
import zlib
from ctypes import wintypes
from pathlib import Path

user32 = ctypes.WinDLL('user32', use_last_error=True)
gdi32 = ctypes.WinDLL('gdi32', use_last_error=True)
# On a scaled display the game draws its window in the screen's own pixels, while Windows tells a program that does not say it knows of
# scaling the window's size in scaled units: at 125 % a capture lacked the window's right and lower fifth, the command card with it, and a
# posted click would land a fifth too near the corner (2026-12-23). So whoever imports this module sees real pixels.
PER_MONITOR_AWARE_V2 = ctypes.c_void_p(-4)
user32.SetProcessDpiAwarenessContext.argtypes = [ctypes.c_void_p]
user32.SetProcessDpiAwarenessContext(PER_MONITOR_AWARE_V2)
PW_RENDERFULLCONTENT = 2
SRCCOPY = 0x00CC0020
DIB_RGB_COLORS = 0
BI_RGB = 0
user32.GetDC.restype = wintypes.HDC
user32.GetDC.argtypes = [wintypes.HWND]
user32.ReleaseDC.argtypes = [wintypes.HWND, wintypes.HDC]
user32.PrintWindow.argtypes = [wintypes.HWND, wintypes.HDC, wintypes.UINT]
gdi32.CreateCompatibleDC.restype = wintypes.HDC
gdi32.CreateCompatibleDC.argtypes = [wintypes.HDC]
gdi32.CreateCompatibleBitmap.restype = wintypes.HBITMAP
gdi32.CreateCompatibleBitmap.argtypes = [wintypes.HDC, ctypes.c_int, ctypes.c_int]
gdi32.SelectObject.restype = wintypes.HGDIOBJ
gdi32.SelectObject.argtypes = [wintypes.HDC, wintypes.HGDIOBJ]
gdi32.BitBlt.argtypes = [wintypes.HDC, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, wintypes.HDC, ctypes.c_int, ctypes.c_int, wintypes.DWORD]
gdi32.GetDIBits.argtypes = [wintypes.HDC, wintypes.HBITMAP, wintypes.UINT, wintypes.UINT, ctypes.c_void_p, ctypes.c_void_p, wintypes.UINT]
gdi32.DeleteObject.argtypes = [wintypes.HGDIOBJ]
gdi32.DeleteDC.argtypes = [wintypes.HDC]


class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [('biSize', wintypes.DWORD), ('biWidth', wintypes.LONG), ('biHeight', wintypes.LONG),
                ('biPlanes', wintypes.WORD), ('biBitCount', wintypes.WORD), ('biCompression', wintypes.DWORD),
                ('biSizeImage', wintypes.DWORD), ('biXPelsPerMeter', wintypes.LONG), ('biYPelsPerMeter', wintypes.LONG),
                ('biClrUsed', wintypes.DWORD), ('biClrImportant', wintypes.DWORD)]


def main_window(pid: int) -> int | None:
    """The largest visible top-level window of the process."""
    found: list[tuple[int, int]] = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def visit(hwnd, _):
        owner = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(owner))
        if owner.value == pid and user32.IsWindowVisible(hwnd):
            rect = wintypes.RECT()
            user32.GetClientRect(hwnd, ctypes.byref(rect))
            found.append((rect.right * rect.bottom, hwnd))
        return True

    user32.EnumWindows(visit, 0)
    return max(found)[1] if found else None


def _pixels(source_dc, width: int, height: int, copy) -> bytes:
    """BGRA rows, top first, of a bitmap that `copy(memory_dc)` fills."""
    memory_dc = gdi32.CreateCompatibleDC(source_dc)
    bitmap = gdi32.CreateCompatibleBitmap(source_dc, width, height)
    previous = gdi32.SelectObject(memory_dc, bitmap)
    try:
        copy(memory_dc)
        header = BITMAPINFOHEADER(ctypes.sizeof(BITMAPINFOHEADER), width, -height, 1, 32, BI_RGB, 0, 0, 0, 0, 0)
        buffer = ctypes.create_string_buffer(width * height * 4)
        gdi32.GetDIBits(memory_dc, bitmap, 0, height, buffer, ctypes.byref(header), DIB_RGB_COLORS)
        return buffer.raw
    finally:
        gdi32.SelectObject(memory_dc, previous)
        gdi32.DeleteObject(bitmap)
        gdi32.DeleteDC(memory_dc)


def cut(bgra: bytes, width: int, left: int, top: int, new_width: int, new_height: int) -> bytes:
    """The part of a picture `width` pixels wide that begins at `left`, `top`."""
    return b''.join(bgra[(y * width + left) * 4:(y * width + left + new_width) * 4] for y in range(top, top + new_height))


def write_png(path: Path, width: int, height: int, bgra: bytes) -> None:
    rows = bytearray()
    for y in range(height):
        row = bgra[y * width * 4:(y + 1) * width * 4]
        rgb = bytearray(width * 3)
        rgb[0::3], rgb[1::3], rgb[2::3] = row[2::4], row[1::4], row[0::4]
        rows += b'\0' + rgb

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))

    path.write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0))
                     + chunk(b'IDAT', zlib.compress(bytes(rows), 6)) + chunk(b'IEND', b''))


def read_png(path: Path) -> tuple[int, int, bytes]:
    """Width, height and RGB rows (top first) of a PNG that write_png wrote: 8-bit RGB, every row's
    filter 0, the image data in IDAT chunks."""
    data = path.read_bytes()
    width, height = struct.unpack('>II', data[16:24])
    position, compressed = 8, bytearray()
    while position < len(data):
        length = struct.unpack('>I', data[position:position + 4])[0]
        if data[position + 4:position + 8] == b'IDAT':
            compressed += data[position + 8:position + 8 + length]
        position += 12 + length
    raw = zlib.decompress(bytes(compressed))
    stride = width * 3 + 1
    if any(raw[y * stride] for y in range(height)):
        raise ValueError(f'{path.name}: a row filter other than 0, not a PNG of write_png')
    return width, height, b''.join(raw[y * stride + 1:(y + 1) * stride] for y in range(height))


def changed_pixels(first: Path, second: Path, box: tuple[float, float, float, float], limit: int = 80) -> int:
    """How many pixels inside `box` (left, top, right, bottom as fractions of the image) changed between
    two captures of one window: a pixel counts when one of its colour values moved by more than
    `limit` (a text's glyphs do; the noise of an unchanged lobby row stayed under it)."""
    width, height, a = read_png(first)
    other_width, other_height, b = read_png(second)
    if (other_width, other_height) != (width, height):
        raise ValueError('the captures differ in size')
    left, top = int(box[0] * width), int(box[1] * height)
    right, bottom = max(left + 1, int(box[2] * width)), max(top + 1, int(box[3] * height))
    count = 0
    for y in range(top, bottom):
        for x in range(left, right):
            i = (y * width + x) * 3
            if max(abs(a[i] - b[i]), abs(a[i + 1] - b[i + 1]), abs(a[i + 2] - b[i + 2])) > limit:
                count += 1
    return count


def capture(pid: int, path: Path, whole: bool = False, *, window_only: bool = False) -> str:
    """Save the window of `pid` to `path`; returns the method used, or raises RuntimeError.

    PrintWindow draws the window with its title bar and borders. `whole`: the picture keeps them. Otherwise it is cut to the
    client area, the game's own picture, of which the lobby's places and the posted clicks are fractions. (Until 2026-12-26 it
    began at the title bar: on a screen 1920 pixels wide the lobby check then measured the row above.)"""
    hwnd = main_window(pid)
    if hwnd is None:
        raise RuntimeError(f'No visible window for process {pid}')
    client, frame, origin = wintypes.RECT(), wintypes.RECT(), wintypes.POINT(0, 0)
    user32.GetClientRect(hwnd, ctypes.byref(client))
    if client.right <= 0 or client.bottom <= 0:
        raise RuntimeError('The window has no client area')
    user32.GetWindowRect(hwnd, ctypes.byref(frame))
    user32.ClientToScreen(hwnd, ctypes.byref(origin))
    width, height = frame.right - frame.left, frame.bottom - frame.top
    window_dc = user32.GetDC(hwnd)
    try:
        pixels = _pixels(window_dc, width, height, lambda dc: user32.PrintWindow(hwnd, dc, PW_RENDERFULLCONTENT))
        method = 'PrintWindow'
        if not window_only and not any(pixels[i] for i in range(0, len(pixels), 97)):
            screen_dc = user32.GetDC(None)
            try:
                pixels = _pixels(screen_dc, width, height,
                                 lambda dc: gdi32.BitBlt(dc, 0, 0, width, height, screen_dc, frame.left, frame.top, SRCCOPY))
                method = 'screen copy'
            finally:
                user32.ReleaseDC(None, screen_dc)
    finally:
        user32.ReleaseDC(hwnd, window_dc)
    if not whole:
        pixels = cut(pixels, width, origin.x - frame.left, origin.y - frame.top, client.right, client.bottom)
        width, height = client.right, client.bottom
    path.parent.mkdir(parents=True, exist_ok=True)
    write_png(path, width, height, pixels)
    return method
