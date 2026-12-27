"""Tests for the river map layout, height map and checks (docs/plans/2026-11-09-river-map-build.md)."""
from collections import Counter
from pathlib import Path
import math
import unittest

import kit  # noqa: F401  (puts scripts/ on the path)
from places import KIT
import river_map

LAYOUT_PATH = KIT / 'design' / 'maps' / 'river-crossing' / 'layout.json'


def distance_to_river(x, z, layout):
    """Shortest distance from (x, z) to the river centre line, sampled every 0.5 m."""
    half = layout['size_m'] / 2
    best = math.inf
    steps = int(layout['size_m'] * 2)
    for i in range(steps + 1):
        rx = -half + i * 0.5
        best = min(best, math.hypot(x - rx, z - river_map.river_z(rx, layout)))
    return best


class LayoutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layout = river_map.load_layout(LAYOUT_PATH)
        cls.placements = river_map.expand(cls.layout)

    def test_counts(self):
        kinds = Counter(p.kind for p in self.placements)
        self.assertEqual(kinds['base'], 8)
        self.assertEqual(kinds['entry'], 8)
        self.assertEqual(kinds['vp'], 3)
        self.assertEqual(kinds['fuel'], 6)
        self.assertEqual(kinds['mun'], 8)
        self.assertEqual(kinds['point'], 10)
        self.assertEqual(kinds['bridge'], 2)
        self.assertEqual(kinds['island_bridge'], 2)
        self.assertEqual(kinds['footbridge'], 2)
        self.assertEqual(kinds['ford'], 2)
        self.assertEqual(kinds['chokepoint'], 16)

    def test_players(self):
        bases = {p.player: p for p in self.placements if p.kind == 'base'}
        self.assertEqual(sorted(bases), list(range(8)))
        for player in range(4):
            north, south = bases[player], bases[player + 4]
            self.assertGreater(north.z, 0)
            self.assertAlmostEqual(south.x, -north.x)
            self.assertAlmostEqual(south.z, -north.z)
            expected = self.layout['blueprints']['base_even' if player % 2 == 0 else 'base_odd']
            self.assertEqual(north.blueprint, expected)
            self.assertEqual(south.blueprint, expected)

    def test_point_symmetry(self):
        self.assertEqual(river_map.find_asymmetries(self.placements), [])

    def test_asymmetry_detected(self):
        moved = list(self.placements)
        index = next(i for i, p in enumerate(moved) if p.kind == 'fuel')
        target = moved[index]
        moved[index] = target._replace(x=target.x + 2.0)
        messages = river_map.find_asymmetries(moved)
        self.assertTrue(messages)
        self.assertTrue(any('fuel' in m and f'{target.x + 2.0:.1f}' in m for m in messages), messages)

    def test_points_clear_of_river(self):
        minimum = self.layout['river']['width_m'] / 2 + 15
        for p in self.placements:
            if p.kind in ('vp', 'fuel', 'mun', 'point') and (p.x, p.z) != (0, 0):
                self.assertGreaterEqual(distance_to_river(p.x, p.z, self.layout), minimum, p)

    def test_island_vp_at_centre(self):
        centre = [p for p in self.placements if p.kind == 'vp' and p.x == 0 and p.z == 0]
        self.assertEqual(len(centre), 1)


class HeightTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layout = river_map.load_layout(LAYOUT_PATH)

    def test_heightmap_point_symmetric(self):
        n = 513
        pixels = river_map.heightmap_pixels(self.layout, n, 32.0, flip_z=False)
        self.assertEqual(len(pixels), n * n)
        for j in range(0, n, 4):
            for i in range(0, n, 4):
                self.assertEqual(pixels[j * n + i], pixels[(n - 1 - j) * n + (n - 1 - i)], (i, j))

    def test_heightmap_covers_terrain_border(self):
        """Pixel 0 is the terrain edge (-terrain/2), not the playable edge (-size/2)."""
        n = 769
        pixels = river_map.heightmap_pixels(self.layout, n, 32.0)
        x = z = -self.layout['terrain_m'] / 2
        self.assertEqual(pixels[0], round(river_map.height_at(x, z, self.layout) / 32.0 * 255))
        centre = (n - 1) // 2
        self.assertEqual(pixels[centre * n + centre], round(river_map.height_at(0, 0, self.layout) / 32.0 * 255))

    def test_bases_are_flat(self):
        for base in (p for p in river_map.expand(self.layout) if p.kind == 'base'):
            heights = [river_map.height_at(base.x + dx, base.z + dz, self.layout)
                       for dx in range(-40, 41, 2) for dz in range(-40, 41, 2) if dx * dx + dz * dz <= 1600]
            self.assertLess(max(heights) - min(heights), 0.5, base)

    def test_river_levels(self):
        river = self.layout['river']
        self.assertAlmostEqual(river_map.height_at(-120, river_map.river_z(-120, self.layout), self.layout), river['bed_m'])
        self.assertAlmostEqual(river_map.height_at(225, river_map.river_z(225, self.layout), self.layout), self.layout['ford']['bed_m'])
        self.assertAlmostEqual(river_map.height_at(0, 0, self.layout), self.layout['island']['top_m'])

    def test_bridge_ends_meet_terrain(self):
        """Each bridge's ends rest on the bank top: stock bridges sit 4 m below the bank, deck at bank level."""
        lengths = {'bridge': 35.0, 'island_bridge': 25.0, 'footbridge': 25.0}
        deck = self.layout['river']['bank_m']
        for c in (p for p in river_map.expand(self.layout) if p.kind in lengths):
            a = math.radians(c.heading)
            for side in (1, -1):
                reach = side * lengths[c.kind] / 2
                ground = river_map.height_at(c.x + reach * math.cos(a), c.z + reach * math.sin(a), self.layout)
                self.assertLess(abs(ground - deck), 1.5, (c.kind, c.x, c.z, side, round(ground, 2)))

    def test_tga_header(self):
        import struct
        import tempfile
        n = 33
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'h.tga'
            river_map.write_tga(path, bytes(range(n)) * n, n)
            data = path.read_bytes()
        self.assertEqual(len(data), 18 + n * n * 4)
        self.assertEqual(data[2], 2)
        self.assertEqual(struct.unpack_from('<HH', data, 12), (n, n))
        self.assertEqual((data[16], data[17]), (32, 0x08))


class SnapAndCheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layout = river_map.load_layout(LAYOUT_PATH)
        cls.targets = [p for p in river_map.expand(cls.layout) if p.blueprint]

    def exact_entities(self):
        """Entities standing exactly on every target, base owners as planned."""
        identity = (1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0)
        return {1000 + i: river_map.sgb.Entity(t.blueprint, (t.x, 10.0, t.z), identity, t.player, 0)
                for i, t in enumerate(self.targets)}

    def test_snap_moves_nearest(self):
        placed = self.exact_entities()
        fuel_id = next(k for k, e in placed.items() if e.blueprint.endswith('fuel_point'))
        target = placed[fuel_id]
        placed[fuel_id] = target._replace(position=(target.position[0] + 20, 10.0, target.position[2] - 15))
        base_id = next(k for k, e in placed.items() if e.owner == 2)
        placed[base_id] = placed[base_id]._replace(position=(250.0, 10.0, 250.0))   # template corner
        moves = river_map.snap_targets(placed, self.targets, self.layout)
        x, y, z = moves[fuel_id][0]
        self.assertEqual((x, z), (target.position[0], target.position[2]))
        self.assertAlmostEqual(y, river_map.height_at(x, z, self.layout))
        base = next(t for t in self.targets if t.kind == 'base' and t.player == 2)
        self.assertEqual((moves[base_id][0][0], moves[base_id][0][2]), (base.x, base.z))

    def test_snap_rejects_missing(self):
        placed = self.exact_entities()
        del placed[next(k for k, e in placed.items() if e.blueprint.endswith('munition_point'))]
        with self.assertRaises(river_map.SnapError):
            river_map.snap_targets(placed, self.targets, self.layout)

    def test_check_accepts_exact_map(self):
        self.assertEqual(river_map.check_entities(self.exact_entities(), self.layout), [])

    def test_check_reports_wrong_owner(self):
        placed = self.exact_entities()
        a = next(k for k, e in placed.items() if e.owner == 1)
        b = next(k for k, e in placed.items() if e.owner == 2)
        placed[a], placed[b] = placed[a]._replace(owner=2), placed[b]._replace(owner=1)
        messages = river_map.check_entities(placed, self.layout)
        self.assertTrue(any('owner' in m for m in messages), messages)

    def test_check_reports_extra_and_missing(self):
        placed = self.exact_entities()
        key = next(k for k, e in placed.items() if e.blueprint.endswith('victory_point'))
        placed[key] = placed[key]._replace(position=(placed[key].position[0] + 5, 10.0, placed[key].position[2]))
        messages = river_map.check_entities(placed, self.layout)
        self.assertTrue(any(m.startswith('missing vp') for m in messages), messages)
        self.assertTrue(any(m.startswith('extra') for m in messages), messages)


if __name__ == '__main__':
    unittest.main()
