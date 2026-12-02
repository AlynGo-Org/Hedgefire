"""Tests for scripts/relic_chunky.py against the stock weapon models in WW2ArtHigh.sga.

    cd scripts; python -m unittest test-relic-chunky
"""
from pathlib import Path
import runpy
import unittest
import zlib

import relic_chunky as rc

KIT = Path(__file__).resolve().parents[1]
ARCHIVE = KIT.parent / 'WW2' / 'Archives' / 'WW2ArtHigh.sga'
WEAPONS = 'art/models/races/{}/soldiers/weapons/{}'


def stock_files(pattern):
    sga = runpy.run_path(str(KIT / 'scripts/inspect-ui-assets.py'))['Sga'](ARCHIVE)
    out = {}
    with ARCHIVE.open('rb') as stream:
        for entry in sga.entries:
            path = entry['path'].replace('\\', '/').lower()
            if pattern(path):
                stream.seek(sga.offset + entry['offset'])
                data = stream.read(entry['compressed'])
                out[path] = zlib.decompress(data) if entry['compressed'] != entry['size'] else data
    return out


@unittest.skipUnless(ARCHIVE.exists(), 'stock WW2ArtHigh.sga not installed')
class StockModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = stock_files(lambda path: '/soldiers/weapons/' in path and path.endswith(('.rgo', '.rgm'))
                                or path in ('art/models/races/common/base/basemotion.rgo',
                                            'art/models/races/common/weapons/heavy_machine_guns_sync.rgo'))

    def test_every_stock_weapon_model_writes_back_byte_for_byte(self):
        self.assertGreater(len(self.files), 90)
        for path, data in self.files.items():
            with self.subTest(path=path):
                self.assertEqual(rc.write(rc.read(data)), data)

    def test_every_condition_list_writes_back_with_its_flags(self):
        seen, flags = set(), set()
        for path, data in self.files.items():
            if not path.endswith('.rgo'):
                continue
            for chunk, _ in rc.walk(rc.read(data).chunks):
                if chunk.cid == b'CNBP':
                    conditions = rc.read_conditions(chunk.data)
                    seen.update(c.kind for c in conditions)
                    flags.update(c.any_of for c in conditions)
                    self.assertEqual(rc.write_conditions(conditions), chunk.data, path)
        self.assertEqual(seen, {1, 2, 3, 4})
        self.assertEqual(flags, {False, True})

    def test_any_of_conditions(self):
        # The .30 cal team weapon shows its gun while its mesh flag is on or it is abandoned, and only
        # while visible and not invisible: flags 1 0 0 1.
        chunky = rc.read(self.files[WEAPONS.format('allies', '30cal_m1917_browning.rgo')])
        gun = next(s for s in rc.selectors(chunky) if len(s.conditions) == 4)
        self.assertEqual([c.any_of for c in gun.conditions], [True, False, False, True])
        values = {'_hmg_show_mesh': 'on', 'heavymachinegun_state': 'fire', 'm1917_browning_visible': 'on',
                  'heavymachinegun_manned': 'manned'}
        self.assertTrue(rc.holds(gun.conditions, values))
        self.assertFalse(rc.holds(gun.conditions, {**values, '_hmg_show_mesh': 'off'}))
        self.assertTrue(rc.holds(gun.conditions, {**values, '_hmg_show_mesh': 'off', 'heavymachinegun_manned': 'abandoned'}))
        self.assertFalse(rc.holds(gun.conditions, {**values, 'heavymachinegun_state': 'invisible'}))

    def test_variables_and_selectors_write_back(self):
        data = self.files[WEAPONS.format('axis', 'mg42_heavy_tripod.rgo')]
        chunky = rc.read(data)
        for chunk, _ in rc.walk(chunky.chunks):
            if chunk.cid == b'DTBP':
                events, variables, rest = rc.read_variables(chunk.data)
                self.assertEqual(events, ['death', 'nis_overheat_00'])
                self.assertIn(rc.Variable('_hmg_show_mesh', ['off', 'on'], 'off'), variables)
                self.assertEqual(rc.write_variables(events, variables, rest), chunk.data)
            if chunk.cid == b'MSD ' and chunk.version == 2:
                self.assertEqual(rc.write_selector(*rc.read_selector(chunk.data)), chunk.data)

    def test_what_shows_a_model(self):
        shows = lambda race, name: rc.shown_by(rc.read(self.files[WEAPONS.format(race, name)]))
        self.assertIn('boys_at_rifle_visible', shows('commonwealth', 'boys_at_rifle.rgo'))  # "!= off"
        self.assertIn('leeenfield_visible', shows('commonwealth', 'lee_enfield_mk1.rgo'))
        self.assertEqual(shows('axis', 'g43 sniper rifle.rgo'), {'g43_visible'})
        self.assertEqual(shows('allies', 'flamethrower.rgo'), shows('axis', 'flamethrower.rgo'))
        sync = shows('axis', 'mg42_heavy_tripod_sync.rgo')
        self.assertEqual(sync, {'_carried_hmg_show_mesh', 'mg42_tripod_visible'})

    def test_transitions(self):
        chunky = rc.read(self.files['art/models/races/common/weapons/heavy_machine_guns_sync.rgo'])
        bodies = [c.data for c, parent in rc.walk(chunky.chunks) if c.cid == b'DATA' and parent is not None and parent.cid == b'TRNS']
        self.assertEqual(len(bodies), 17)
        for body in bodies:
            self.assertEqual(rc.write_transition(rc.read_transition(body)), body)
        first = rc.read_transition(bodies[1])
        self.assertEqual((first.kind, first.source, first.target),
                         (5, 'weapon|heavymachinegun|weapon|invisible', 'weapon|heavymachinegun|weapon|-|setup|mg42'))

    def test_animation_references(self):
        chunky = rc.read(self.files['art/models/races/common/weapons/heavy_machine_guns_sync.rgo'])
        xrefs = [rc.read_xref(c.data) for c, _ in rc.walk(chunky.chunks) if c.cid == b'XREF']
        self.assertEqual(len(xrefs), 82)
        self.assertEqual(xrefs[0], ('Art\\Models\\Races\\Common\\Weapons\\HEAVY_MACHINE_GUNS', 'MOBILE\\CROUCH\\FAST\\GESTURES\\01'))
        with self.assertRaises(ValueError):
            rc.read_xref(rc.pack('a') + rc.pack('b') + b'x')

    def test_a_selector_with_its_conditions(self):
        chunky = rc.read(self.files[WEAPONS.format('axis', 'mg42_heavy_tripod_sync.rgo')])
        gun = rc.selectors(chunky)[0]
        self.assertEqual(gun.name, 'carried_hmg_gun_mesh')
        self.assertIn('carried_ax_mg42', gun.meshes)
        self.assertEqual([str(c) for c in gun.conditions],
                         ['_carried_hmg_show_mesh == on', 'heavymachinegun_state != invisible', 'mg42_tripod_visible == on'])


BK_ART = KIT.parent / 'Blitzkrieg' / 'Archives' / 'BKArt.sga'
BK_GUN = 'art/models/weapons/american/small_arms/{0}_hmg/{0}_hmg{1}.rgm'


@unittest.skipUnless(BK_ART.exists(), 'Blitzkrieg not installed')
class FrameTests(unittest.TestCase):
    """Blitzkrieg keeps one gun twice: on the team weapon (hmg_gun_bone) and carried by the gunner
    (carried_hmg_gun_bone). Moving the first by the two bones' frames must give the second: that proves
    the transform convention, the vertex layout and the packed normals' byte order."""

    @classmethod
    def setUpClass(cls):
        sga = runpy.run_path(str(KIT / 'scripts/inspect-ui-assets.py'))['Sga'](BK_ART)
        wanted = {BK_GUN.format(g, s) for g in ('m1919a4', 'm2hb') for s in ('', '_sync')}
        cls.files = {}
        with BK_ART.open('rb') as stream:
            for entry in sga.entries:
                path = entry['path'].replace('\\', '/').lower()
                if path in wanted:
                    stream.seek(sga.offset + entry['offset'])
                    data = stream.read(entry['compressed'])
                    cls.files[path] = rc.read(zlib.decompress(data) if entry['compressed'] != entry['size'] else data)

    def trim(self, chunky, name):
        folder = next(c for c, _ in rc.walk(chunky.chunks) if c.cid == b'TRIM' and c.label.lower() == name.lower())
        return {c.cid: c.data for c in folder.children}

    def test_a_carried_guns_node_is_its_bones_world_transform(self):
        sync = self.files[BK_GUN.format('m1919a4', '_sync')]
        node = next(rc.read_node(c.data) for c, _ in rc.walk(sync.chunks) if c.cid == b'NODE' and b'carried_AL_30cal_Gun' in c.data)
        bone = rc.bone_frames(sync)[node.bone.lower()]
        self.assertEqual(node.bone, 'carried_hmg_gun_bone')
        for a, b in zip(node.frame.rotation + (node.frame.position,), bone.rotation + (bone.position,)):
            for x, y in zip(a, b):
                self.assertAlmostEqual(x, y, places=4)
        self.assertEqual(rc.write_node(node), next(c.data for c, _ in rc.walk(sync.chunks) if c.cid == b'NODE' and b'carried_AL_30cal_Gun' in c.data))

    def test_moving_the_team_weapons_gun_gives_the_carried_gun(self):
        import struct
        for gun, cal in (('m1919a4', '30cal'), ('m2hb', '50cal')):
            full, sync = self.files[BK_GUN.format(gun, '')], self.files[BK_GUN.format(gun, '_sync')]
            frame = rc.bone_frames(full)['hmg_gun_bone'].inverse().then(rc.bone_frames(sync)['carried_hmg_gun_bone'])
            source, target = self.trim(full, f'AL_{cal}_Gun'), self.trim(sync, f'carried_AL_{cal}_Gun')
            moved, points = rc.moved_trim(source[b'DATA'], frame)
            start, vertices, stride, vectors = rc._vertex_layout(target[b'DATA'])
            self.assertEqual(len(moved), len(target[b'DATA']), gun)
            offsets, worst_byte = [], 0
            for i in range(vertices):
                at = start + i * stride
                a, b = struct.unpack_from('<3f', moved, at), struct.unpack_from('<3f', target[b'DATA'], at)
                offsets.append([x - y for x, y in zip(a, b)])
                for offset in vectors:
                    worst_byte = max(worst_byte, *(abs(x - y) for x, y in zip(moved[at + offset:at + offset + 4], target[b'DATA'][at + offset:at + offset + 4])))
                self.assertEqual(moved[at + 24:at + 28], target[b'DATA'][at + 24:at + 28])  # texture coordinates
            # Blitzkrieg put each carried gun a little off the team weapon's place on the bone (M1919A4 4 mm,
            # M2HB 2.4 cm): one offset for every vertex, so the turn is exact.
            mean = [sum(o[k] for o in offsets) / vertices for k in range(3)]
            self.assertLess(max(abs(o[k] - mean[k]) for o in offsets for k in range(3)), 0.001, gun)
            self.assertLess(max(abs(m) for m in mean), 0.03, gun)
            self.assertLessEqual(worst_byte, 1, gun)
            self.assertEqual(moved[start + vertices * stride:], target[b'DATA'][start + vertices * stride:], gun)  # triangles, material
            own = [struct.unpack_from('<3f', target[b'DATA'], start + i * stride) for i in range(vertices)]
            box = rc.bounding_volume(own)  # the box Blitzkrieg stored around the carried gun's own vertices
            self.assertEqual(box[:1], target[b'BVOL'][:1])
            for x, y in zip(struct.unpack_from('<15f', box, 1), struct.unpack_from('<15f', target[b'BVOL'], 1)):
                self.assertAlmostEqual(x, y, delta=0.01)

    def test_frames(self):
        turn = rc.Frame(((0, 0, -1), (0, 1, 0), (1, 0, 0)), (1, 2, 3))
        self.assertEqual(turn.then(turn.inverse()).apply((4, 5, 6)), (4, 5, 6))
        self.assertEqual(turn.apply((1, 0, 0)), (1, 2, 2))


class FormatTests(unittest.TestCase):
    def test_not_a_chunky_file(self):
        with self.assertRaises(ValueError):
            rc.read(b'RIFF' + bytes(60))

    def test_a_chunk_past_its_parent(self):
        header = rc.SIGNATURE + (3).to_bytes(4, 'little') + (1).to_bytes(4, 'little') + (36).to_bytes(4, 'little') \
            + (28).to_bytes(4, 'little') + (1).to_bytes(4, 'little')
        chunk = b'DATAXXXX' + (1).to_bytes(4, 'little') + (99).to_bytes(4, 'little') + bytes(12)
        with self.assertRaises(ValueError):
            rc.read(header + chunk)

    def test_conditions_round_trip(self):
        conditions = [rc.Condition(2, False, 'a_visible', 'on'), rc.Condition(1, True, 'death', None, any_of=True),
                      rc.Condition(4, False, 'pivot_angle', bytes(range(8)), any_of=True)]
        body = rc.write_conditions(conditions)
        self.assertEqual(body[-12:], bytes(4) + (1).to_bytes(4, 'little') * 2)  # one flag per condition
        self.assertEqual(rc.read_conditions(body), conditions)
        self.assertEqual(rc.write_conditions([]), bytes(4))

    def test_an_unknown_condition_kind(self):
        with self.assertRaises(ValueError):
            rc.read_conditions((1).to_bytes(4, 'little') + (9).to_bytes(4, 'little') + b'\0' + (1).to_bytes(4, 'little') + b'x')

    def test_flags_that_are_not_one_per_condition(self):
        one = rc.write_conditions([rc.Condition(2, False, 'a_visible', 'on')])
        for body in (one + bytes(4), one[:-4], one[:-4] + (2).to_bytes(4, 'little')):
            with self.assertRaises(ValueError):
                rc.read_conditions(body)

    def test_required_and_any_of(self):
        a, b, c = (rc.Condition(2, False, name, 'on') for name in 'abc')
        b.any_of = c.any_of = True
        self.assertTrue(rc.holds([a, b, c], {'a': 'on', 'b': 'off', 'c': 'on'}))
        self.assertFalse(rc.holds([a, b, c], {'a': 'on', 'b': 'off', 'c': 'off'}))
        self.assertFalse(rc.holds([a, b, c], {'a': 'off', 'b': 'on', 'c': 'on'}))
        self.assertTrue(rc.holds([], {}))
        self.assertTrue(rc.holds([rc.Condition(2, True, 'a', 'on')], {'a': 'off'}))
        with self.assertRaises(ValueError):
            rc.holds([rc.Condition(1, False, 'death', None)], {})


if __name__ == '__main__':
    unittest.main()
