"""Tests for scripts/copy-blitzkrieg-art.py: the events it retimes in a copy (config art.event_times), and how it
reads what a copy names: the actions an action calls, the texture names in a mesh's raw text, the DXT textures the
engine cannot load, and the report those make.

    cd scripts; python -m unittest test-copy-blitzkrieg-art
"""
import importlib.util
import json
from pathlib import Path
import struct
import unittest

from kit import SCRIPTS

spec = importlib.util.spec_from_file_location('copier', SCRIPTS.joinpath('copy-blitzkrieg-art.py'))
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


@unittest.skipUnless(installed(), "Blitzkrieg's archives not installed")
class ReadingTests(unittest.TestCase):
    """What the copier reads in the files it copies (found 2026-12-10 against the art log of run
    20261210T115826Z): an action calls another by its path under art/actions with or without a leading backslash;
    a mesh may store a texture set's name without its NUL, so a chunk header follows it in the raw text; a mesh
    names the model its motion comes from; Blitzkrieg's 234/3 normal map is a DXT texture of 1024 x 533."""

    @classmethod
    def setUpClass(cls):
        cls.sources = copier.Sources(json.loads(copier.CONFIG.read_text(encoding='utf-8')))

    def test_an_action_call_is_read_with_or_without_its_leading_backslash(self):
        self.assertEqual(copier.action_calls(self.sources.read_stock('art/actions/weapons/deflect_shell_88mm_armour.action')),
                         {'Weapons\\deflect_shell_88mm_metal'})
        self.assertEqual(copier.action_calls(self.sources.read_stock('art/actions/weapons/hit_shell_88mm_metal.action')),
                         {'weapons\\hit_shell_88mm_armour', '\\Terrain\\physics_big_explosion'})
        self.assertIn('art/actions/weapons/deflect_shell_88mm_metal.action', self.sources.stock)

    def test_a_chunk_header_after_a_texture_name_is_not_part_of_it(self):
        mesh = self.sources.read('art/models/races/axis/vehicles/sdkfz11/sdkfz11.rgm')
        glued = sorted(name for name in copier.strings(mesh) if name.endswith('FOLDTSET') and name.startswith('art'))
        self.assertEqual(len(glued), 4)
        self.assertEqual({copier.CHUNK_HEADER_TAIL.sub('', name) for name in glued},
                         {f'art\\models\\races\\axis\\vehicles\\sdkfz11\\sdkfz11\\model\\sdkfz11_{map_}' for map_ in ('dif', 'nrm', 'gls', 'spc')})

    def test_a_dxt_textures_size_is_read(self):
        folder = 'art/models/races/axis/vehicles/sdkfz234_3/textures/'
        self.assertEqual(copier.dxt_size(self.sources.read(folder + 'sdkfz234_3_nrm.rgt')), (1024, 533))
        self.assertEqual(copier.dxt_size(self.sources.read(folder + 'sdkfz234_wheels_camo_nrm.rgt')), (1024, 1024))
        self.assertIsNone(copier.dxt_size(self.sources.read(folder + 'sdkfz234_3_gls.rgt')))  # uncompressed

    def test_the_report_lists_no_action_call_model_or_glued_name_as_missing(self):
        report = json.loads(copier.REPORT.read_text(encoding='utf-8'))
        for entry in report['missing']:
            with self.subTest(entry=entry):
                if 'sound' in entry:
                    action = 'art/actions/' + entry['sound'][len('sound/'):-len('.bsc')] + '.action'
                    self.assertFalse(action in self.sources.stock or self.sources.read(action) is not None, 'an action call')
                if 'texture' in entry:
                    self.assertFalse(entry['texture'].endswith(('foldtset.rgt', 'data.rgt')), 'a chunk header glued on')
                    base = entry['texture'][:-len('.rgt')]
                    self.assertFalse(any(base + suffix in self.sources.stock for suffix in ('.rgm', '.rgo')), 'a model')
        unreadable = [entry['texture'] for entry in report['missing'] if 'unreadable' in entry]
        self.assertIn('art/models/races/axis/vehicles/sdkfz234_3/textures/sdkfz234_3_nrm.rgt', unreadable)


if __name__ == '__main__':
    unittest.main()
