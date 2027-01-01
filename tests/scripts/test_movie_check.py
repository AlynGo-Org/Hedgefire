"""Verify the intro comparison without launching a game or an encoder."""
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import kit  # noqa: F401
import movie_check
from window_capture import write_png


class MovieTests(unittest.TestCase):
    def test_letterboxed_picture_matches_the_correct_time_and_black_does_not(self):
        size = movie_check.PIXELS
        samples = bytearray(size * movie_check.RATE * 15)
        position = 14 * movie_check.RATE
        samples[position * size:(position + 1) * size] = bytes([20] * 12 + [200] * 12) * 14
        output = SimpleNamespace(stdout=samples, returncode=0)
        with tempfile.TemporaryDirectory() as folder, patch.object(movie_check.subprocess, 'run', return_value=output) as run:
            path = Path(folder) / 'frame.png'
            match = movie_check.movie_matcher(Path(folder))
            self.assertIn('-an', run.call_args.args[0])
            bar = bytes(160 * 4 * 15)
            row = bytes([20, 20, 20, 255] * 80 + [200, 200, 200, 255] * 80)
            write_png(path, 160, 120, bar + row * 90 + bar)
            self.assertEqual(match(path), 14)
            write_png(path, 160, 120, bytes(160 * 120 * 4))
            self.assertIsNone(match(path))
            reverse = row[320:] + row[:320]
            write_png(path, 160, 120, bar + reverse * 90 + bar)
            self.assertIsNone(match(path))

    def test_incomplete_video_is_rejected_before_launch(self):
        with patch.object(movie_check.subprocess, 'run', return_value=SimpleNamespace(stdout=b'', returncode=0)):
            with self.assertRaisesRegex(RuntimeError, '15-second'):
                movie_check.movie_matcher(Path('.'))
