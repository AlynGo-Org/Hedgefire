"""Tests for scripts/copy-blitzkrieg-art.py: the events it retimes in a copy (config art.event_times).

    cd scripts; python -m unittest test-copy-blitzkrieg-art
"""
import importlib.util
import json
from pathlib import Path
import struct
import unittest

spec = importlib.util.spec_from_file_location('copier', Path(__file__).with_name('copy-blitzkrieg-art.py'))
copier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(copier)
import relic_chunky as rc

GUN_TREE = 'art/models/weapons/heavy_machineguns.rgo'


def events(data: bytes) -> list[tuple[str, float, str]]:
    """An .rgo's events: the animation, the time and the action of each."""
    modl = next(c for c in rc.read(data).chunks if c.cid == b'MODL')
    out = []
    for event in next(c for c in modl.children if c.cid == b'EVCT').children[0::2]:
        name, pos = rc._string(event.data, 0)
        out.append((name, round(struct.unpack_from('<f', event.data, pos)[0], 3), rc._string(event.data, pos + 4)[0]))
    return out


def installed() -> bool:
    config = json.loads(copier.CONFIG.read_text(encoding='utf-8'))
    return all((copier.GAME / path).is_file() for path in config['art']['archives'])


@unittest.skipUnless(installed(), "Blitzkrieg's archives not installed")
class EventTimesTests(unittest.TestCase):
    """Blitzkrieg's gun entity tree shows its planted gun and hides its set-up tripod at 3.86 s of its 3.87 s
    M1919 set-up, and hides them at 3.86 s of its tear-down, 0.01 s after the gunner is attached; the stock
    gun entity shows its gun at the end of its set-up, an event time of 999. At 3.86 s Blitzkrieg's M2HB
    stood hidden on its tripod while it fired after some set-ups (probe_team_gun_set_ups, run
    20261208T084326Z: 1 of 3; probe_team_gun_visibility, runs 080615Z, 081652Z, 083316Z); at 999, after
    none of 8 (runs 084753Z, 085048Z)."""

    @classmethod
    def setUpClass(cls):
        cls.config = json.loads(copier.CONFIG.read_text(encoding='utf-8'))
        cls.original = copier.Sources(cls.config).read(GUN_TREE)
        cls.repaired = copier.retimed(cls.original, cls.config['art']['event_times'][GUN_TREE], GUN_TREE)

    def test_the_gun_trees_end_events_take_the_stock_end_time(self):
        changed = [(before, after) for before, after in zip(events(self.original), events(self.repaired)) if before != after]
        self.assertEqual(sorted(before[2] for before, _ in changed),
                         ['act_hide_m1919_setup', 'act_hide_m1919_setup', 'hmg_hide_mesh', 'hmg_show_mesh'])
        for before, after in changed:
            self.assertEqual((before[0], before[1], before[2]), (after[0], 3.86, after[2]))
            self.assertEqual(after[1], 999.0)
            self.assertIn(after[0].lower(), ('m1919_set_up', 'm1919_teardown'))

    def test_nothing_else_changes(self):
        self.assertEqual(len(self.repaired), len(self.original))
        self.assertLessEqual(sum(a != b for a, b in zip(self.original, self.repaired)), 4 * 4)

    def test_the_stock_gun_shows_its_gun_at_the_end_of_its_set_up(self):
        stock = copier.Sources(self.config).read_stock('art/models/races/common/weapons/heavy_machine_guns.rgo')
        shown = [e for e in events(stock) if e[2] == 'hmg_show_mesh']
        self.assertTrue(shown)
        self.assertEqual({e[1] for e in shown}, {999.0})

    def test_a_repair_that_matches_no_event_is_refused(self):
        with self.assertRaises(SystemExit):
            copier.retimed(self.original, [{'animation': 'm1919_set_up', 'from': 1.5, 'to': 999}], GUN_TREE)


if __name__ == '__main__':
    unittest.main()
