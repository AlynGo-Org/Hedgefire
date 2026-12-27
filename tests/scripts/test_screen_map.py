"""Tests for scripts/screen_map.py."""
import unittest

import kit  # noqa: F401  (puts scripts/ on the path)
import screen_map

# The homography measured on 2026-11-09 in the river map session (viewport 2281 x 1306).
MEASURED = [[2.6163307042709474, -1.1209233987063387, 1140.0], [-0.8471952721373232, -0.847195272137326, 643.0796513825388],
            [0.0006558803971774606, 0.0006558803971774578, 1.0]]


class ScreenMapTests(unittest.TestCase):
    def test_fit_recovers_known_homography(self):
        world = [(-200, -150), (180, -120), (150, 200), (-170, 160), (0, 0), (60, -40)]
        pairs = [(screen_map.to_screen(MEASURED, x, z), (x, z)) for x, z in world]
        fitted = screen_map.fit(pairs)
        for x, z in [(-100, 30), (220, 10), (5, -230)]:
            for a, b in zip(screen_map.to_screen(fitted, x, z), screen_map.to_screen(MEASURED, x, z)):
                self.assertAlmostEqual(a, b, places=3)

    def test_fit_needs_four_pairs(self):
        with self.assertRaises(ValueError):
            screen_map.fit([((0, 0), (0, 0))] * 3)


if __name__ == '__main__':
    unittest.main()
