"""Headless checks for window_capture.py: the PNG it writes, and a process without a window."""
from pathlib import Path
import struct
import tempfile
import unittest
import zlib

import kit  # noqa: F401  (puts scripts/ on the path)
import window_capture


class PngTests(unittest.TestCase):

    def test_bgra_rows_become_an_rgb_png(self):
        # 2 by 2 pixels, rows top first, each pixel B, G, R, A.
        bgra = bytes([255, 0, 0, 255, 0, 255, 0, 255,
                      0, 0, 255, 255, 10, 20, 30, 255])
        with tempfile.TemporaryDirectory(prefix='capture-test-') as folder:
            path = Path(folder) / 'shot.png'
            window_capture.write_png(path, 2, 2, bgra)
            data = path.read_bytes()
        self.assertEqual(data[:8], b'\x89PNG\r\n\x1a\n')
        width, height, depth, color = struct.unpack('>IIBB', data[16:26])
        self.assertEqual((width, height, depth, color), (2, 2, 8, 2), '8-bit RGB')
        start = data.index(b'IDAT') + 4
        length = struct.unpack('>I', data[start - 8:start - 4])[0]
        rows = zlib.decompress(data[start:start + length])
        self.assertEqual(rows, bytes([0, 0, 0, 255, 0, 255, 0,      # filter 0, blue, green
                                      0, 255, 0, 0, 30, 20, 10]))   # filter 0, red, (30, 20, 10)


class CutTests(unittest.TestCase):

    def test_the_client_area_is_cut_out_of_the_window(self):
        # 4 by 3 pixels, each marked by its column and row; the client area begins below the first row and right of the first column.
        whole = b''.join(bytes([x, y, 0, 255]) for y in range(3) for x in range(4))
        self.assertEqual(window_capture.cut(whole, 4, 1, 1, 2, 2), b''.join(bytes([x, y, 0, 255]) for y in (1, 2) for x in (1, 2)))


class WindowTests(unittest.TestCase):

    def test_a_process_without_a_window_has_none(self):
        self.assertIsNone(window_capture.main_window(0x7FFFFFF0))
        with self.assertRaises(RuntimeError):
            window_capture.capture(0x7FFFFFF0, Path(tempfile.gettempdir()) / 'never-written.png')


if __name__ == '__main__':
    unittest.main()
