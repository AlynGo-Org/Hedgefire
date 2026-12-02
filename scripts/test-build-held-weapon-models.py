"""Tests for scripts/build-held-weapon-models.py: the blueprint text it reads and writes, and its plan on
made-up blueprints and models.

    cd scripts; python -m unittest test-build-held-weapon-models
"""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('build', Path(__file__).with_name('build-held-weapon-models.py'))
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)

RIFLEMAN = 'art/models/races/allies/soldiers/rifleman.abp'
STOCK = ('model =\r\n{\r\n\t"..\\\\..\\\\Common\\\\CommonMeshes.abp",\r\n\t-- "Weapons\\\\Old",\r\n'
         '\t"Weapons\\\\M1_RIFLE", -- in use\r\n\t"Rifleman\\\\Rifleman"\r\n}\r\n\r\nsimvis_attributes =\r\n{\r\n\tx = 1,\r\n}\r\n')


class BlueprintTextTests(unittest.TestCase):
    def test_entries_skip_comments_and_unescape(self):
        self.assertEqual(build.entries(STOCK), ['..\\..\\Common\\CommonMeshes.abp', 'Weapons\\M1_RIFLE', 'Rifleman\\Rifleman'])

    def test_resolve_relative_entries_and_odd_separators(self):
        self.assertEqual(build.resolve(RIFLEMAN, '..\\..\\Common\\CommonMeshes.abp'), 'art/models/races/common/commonmeshes.abp')
        self.assertEqual(build.resolve(RIFLEMAN, 'Weapons\\M1_RIFLE'), 'art/models/races/allies/soldiers/weapons/m1_rifle')
        self.assertEqual(build.resolve('art/models/races/axis/structures/bunker.abp', '..//Soldiers//Weapons//MG42_Heavy_Tripod'),
                         'art/models/races/axis/soldiers/weapons/mg42_heavy_tripod')

    def test_reference_climbs_to_races(self):
        self.assertEqual(build.reference(RIFLEMAN, 'Axis\\Soldiers\\Weapons\\G43 Sniper Rifle'),
                         '..\\\\..\\\\Axis\\\\Soldiers\\\\Weapons\\\\G43 Sniper Rifle')
        deeper = 'art/models/races/allies/soldiers/extra/one.abp'
        self.assertTrue(build.reference(deeper, 'A\\B').startswith('..\\\\..\\\\..\\\\'))

    def test_added_models_go_before_the_brace_with_a_comma_after_the_last_entry(self):
        text = build.with_models(STOCK, ['Axis\\Soldiers\\Weapons\\G43 Sniper Rifle'], RIFLEMAN)
        self.assertIn('"Rifleman\\\\Rifleman",\r\n\t-- Hedgefire:', text)
        self.assertTrue(text.endswith('Sniper Rifle",\r\n}\r\n\r\nsimvis_attributes =\r\n{\r\n\tx = 1,\r\n}\r\n'))
        self.assertEqual(build.entries(text)[-1], '..\\..\\Axis\\Soldiers\\Weapons\\G43 Sniper Rifle')
        self.assertEqual(text.replace('\r\n', '\n').count('\n') - STOCK.replace('\r\n', '\n').count('\n'), 2)

    def test_a_brace_on_an_entry_line_and_lf_endings(self):
        text = build.with_models('model = { "A\\\\B", "C" }\n', ['X\\Y'], RIFLEMAN)
        self.assertEqual(build.entries(text), ['A\\B', 'C', '..\\..\\X\\Y'])
        self.assertNotIn('\r', text)

    def test_a_trailing_comma_is_kept_single(self):
        text = build.with_models('model =\n{\n\t"A",\n}\n', ['X'], RIFLEMAN)
        self.assertNotIn(',,', text)

    def test_a_table_without_its_brace(self):
        with self.assertRaises(ValueError):
            build.entries('model = { "A",\n')


class StubModels(build.Models):
    """Blueprints and the variables each model shows, made up."""

    def __init__(self, blueprints, shows):
        self.blueprint_texts, self.shown = blueprints, shows

    def text(self, blueprint):
        return self.blueprint_texts.get(blueprint)

    def shows(self, model):
        return frozenset(self.shown.get(model, ()))


CONFIG = {
    'archives': {'blueprints': 'stub'},
    'models': {'g43_visible': 'Axis\\Soldiers\\Weapons\\G43',
               'flamethrower_visible': {'allies': 'Allies\\Soldiers\\Weapons\\Flamethrower', 'axis': 'Axis\\Soldiers\\Weapons\\Flamethrower'}},
    'pending': {'items': ['slot_item/hmg.rgd']},
    'not_soldiers': {'races\\axis\\soldiers\\weapons\\gun': 'a gun'},
    'not_mounted': {},
}
SHOWS = {'art/models/races/axis/soldiers/weapons/g43': {'g43_visible'},
         'art/models/races/allies/soldiers/weapons/flamethrower': {'flamethrower_visible'},
         'art/models/races/axis/soldiers/weapons/flamethrower': {'flamethrower_visible'},
         'art/models/races/axis/soldiers/pioneer/pioneer': set()}
ITEMS = [{'item': 'slot_item/g43.rgd', 'visibility': 'G43_Visible'},
         {'item': 'slot_item/flamer_a.rgd', 'visibility': 'Flamethrower_Visible'},
         {'item': 'slot_item/flamer_b.rgd', 'visibility': 'Flamethrower_Visible'},
         {'item': 'slot_item/hmg.rgd', 'visibility': ''}]


def animator(key):
    return {'animator': key, 'squads': ['sbps/x.rgd'], 'soldiers': []}


class PlanTests(unittest.TestCase):
    def plan(self, blueprints, animators, items=ITEMS):
        return build.plan(CONFIG, {'items': items, 'animators': animators}, StubModels(blueprints, SHOWS))

    def test_each_side_gets_its_own_flamethrower_and_a_shown_variable_adds_nothing(self):
        blueprints = {RIFLEMAN: 'model = { "Rifleman\\\\Rifleman" }',
                      'art/models/races/axis/soldiers/engineer.abp': 'model = { "Pioneer\\\\Pioneer", "Weapons\\\\Flamethrower" }'}
        result = self.plan(blueprints, [animator('races\\allies\\soldiers\\rifleman'), animator('races\\axis\\soldiers\\engineer')])
        self.assertEqual(result['failures'], [])
        rifleman, pioneer = result['soldiers']
        self.assertEqual([a['model'] for a in rifleman['added']], ['Allies\\Soldiers\\Weapons\\Flamethrower', 'Axis\\Soldiers\\Weapons\\G43'])
        self.assertEqual([a['model'] for a in pioneer['added']], ['Axis\\Soldiers\\Weapons\\G43'])
        self.assertEqual(result['variables'], {'g43_visible': ['slot_item/g43.rgd'],
                                               'flamethrower_visible': ['slot_item/flamer_a.rgd', 'slot_item/flamer_b.rgd']})

    def test_a_soldier_who_shows_everything_gets_no_override(self):
        blueprints = {'art/models/races/axis/soldiers/engineer.abp':
                      'model = { "Weapons\\\\Flamethrower", "Weapons\\\\G43" }'}
        result = self.plan(blueprints, [animator('races\\axis\\soldiers\\engineer')])
        self.assertIsNone(result['soldiers'][0]['text'])

    def test_listed_animators_stay_outside_and_unknown_ones_fail(self):
        result = self.plan({}, [animator('races\\axis\\soldiers\\weapons\\gun'), animator('races\\axis\\soldiers\\nobody')])
        self.assertEqual([o['animator'] for o in result['outside']], ['races\\axis\\soldiers\\weapons\\gun'])
        self.assertEqual(len(result['failures']), 1)
        self.assertIn('nobody', result['failures'][0])

    def test_an_item_without_a_visibility_variable_must_be_pending(self):
        with self.assertRaises(ValueError):
            self.plan({}, [], ITEMS + [{'item': 'slot_item/odd.rgd', 'visibility': ''}])

    def test_a_configured_model_that_does_not_show_its_variable_fails(self):
        blueprints = {RIFLEMAN: 'model = { "Rifleman\\\\Rifleman" }'}
        shows = dict(SHOWS)
        shows['art/models/races/axis/soldiers/weapons/g43'] = set()
        result = build.plan(CONFIG, {'items': ITEMS, 'animators': [animator('races\\allies\\soldiers\\rifleman')]}, StubModels(blueprints, shows))
        self.assertTrue(any('shows no meshes on g43_visible' in failure for failure in result['failures']))


class HeldPartsTests(unittest.TestCase):
    def test_mesh_tags_keep_eight_characters(self):
        for gun in ({'id': 'mg42_hmg'}, {'id': 'm1919'}, {'id': 'cal50'}, {'id': 'x'}):
            self.assertEqual(len(build.mesh_tag(gun)), 8)
        self.assertNotEqual(build.mesh_tag({'id': 'm1919'}), build.mesh_tag({'id': 'cal50'}))

    def test_rename_keeps_an_exact_bone_name(self):
        import relic_chunky as rc
        body = rc.pack('Carried_AX_MG42') + rc.pack('carried_ax_mg42') + rc.pack('carried_ax_mg42_clips')
        out = build.rename_ci(body, {'carried_ax_mg42', 'carried_ax_mg42_clips'}, lambda n: 'hfmg42h_' + n[8:], frozenset({'carried_ax_mg42'}))
        self.assertEqual(out, rc.pack('hfmg42h_AX_MG42') + rc.pack('carried_ax_mg42') + rc.pack('hfmg42h_ax_mg42_clips'))

    def test_a_marker_through_unrotated_nodes(self):
        import relic_chunky as rc
        identity = build.IDENTITY
        markers = {'barrel': rc.Marker('barrel', 'pivot01', (0.0, 0.0, -1.0) * 3 + (-1.0, 0.0, 0.0), bytes(4)),
                   'pivot01': rc.Marker('pivot01', 'pivot', identity + (0.0, 0.5, 0.0), bytes(4)),
                   'pivot': rc.Marker('pivot', 'hmg_gun_bone', identity + (-0.1, 0.0, 0.0), bytes(4))}
        self.assertEqual(build.to_gun_bone(markers, 'barrel')[9:], (-1.1, 0.5, 0.0))
        markers['pivot'] = rc.Marker('pivot', 'hmg_gun_bone', (0.0, 1.0, 0.0, -1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0, 0, 0), bytes(4))
        with self.assertRaises(ValueError):
            build.to_gun_bone(markers, 'barrel')


class KeptModelTests(unittest.TestCase):
    def test_a_recorded_model_is_kept_and_a_changed_one_refused(self):
        import tempfile
        gun = {'id': 'cal50', 'model': 'Allies\\Soldiers\\Weapons\\Held'}
        base = build.model_path(gun['model'])
        with tempfile.TemporaryDirectory() as folder:
            saved, build.DATA = build.DATA, Path(folder)
            try:
                for ext, data in (('.rgm', b'mesh'), ('.rgo', b'object')):
                    (Path(folder) / (base + ext)).parent.mkdir(parents=True, exist_ok=True)
                    (Path(folder) / (base + ext)).write_bytes(data)
                previous = {'held_models': [{'id': 'cal50', 'tracer': 'hf_cal50_50cal_tracer'}]}
                earlier = {base + '.rgm': build.sha(b'mesh'), base + '.rgo': build.sha(b'object')}
                kept = build.kept_model(gun, previous, earlier)
                self.assertEqual((kept['rgm'], kept['rgo'], kept['tracer']), (b'mesh', b'object', 'hf_cal50_50cal_tracer'))
                earlier[base + '.rgo'] = build.sha(b'other')
                with self.assertRaises(ValueError):
                    build.kept_model(gun, previous, earlier)
                with self.assertRaises(ValueError):
                    build.kept_model(gun, {}, earlier)
            finally:
                build.DATA = saved


ART_HIGH = build.GAME / 'WW2' / 'Archives' / 'WW2ArtHigh.sga'


@unittest.skipUnless(ART_HIGH.exists(), 'stock WW2ArtHigh.sga not installed')
class StockHeldModelTests(unittest.TestCase):
    """The held MG42, built from the stock archives as config/held-weapon-models.json gives it."""

    @classmethod
    def setUpClass(cls):
        import json
        import relic_chunky as rc
        config = json.loads(build.CONFIG.read_text(encoding='utf-8'))['heavy_machine_guns']
        cls.gun = next(g for g in config['guns'] if g['id'] == 'mg42_hmg')
        archive = build.Archive(cls.gun['carried']['archive'])
        declarations = rc.read(build.Archive(config['declarations']['archive']).read(config['declarations']['model'] + '.rgo'))
        cls.model = build.held_model(cls.gun, {cls.gun['carried']['archive']: archive}, declarations)
        cls.rgo, cls.rgm = rc.read(cls.model['rgo']), rc.read(cls.model['rgm'])

    def test_selectors_show_on_the_gun_variable_whenever_held(self):
        import relic_chunky as rc
        selectors = rc.selectors(self.rgo)
        self.assertEqual(len(selectors), 2)
        for selector in selectors:
            self.assertTrue(selector.name.startswith('hfmg42h_'))
            self.assertTrue(all(m.startswith('hfmg42h_') for m in selector.meshes))
            self.assertEqual([str(c) for c in selector.conditions], ['hf_mg42_hmg_visible == on', 'heavymachinegun_state != invisible'])

    def test_firing_actions_markers_and_tracer(self):
        import relic_chunky as rc
        self.assertEqual(self.model['tracer'], 'hf_mg42_hmg_mg42_tracer')
        self.assertIn('hf_mg42_hmg_mg42_tracer', self.model['actions'])
        self.assertNotIn('hf_mg42_hmg_death', self.model['actions'])  # the physics orphan stays out
        markers = rc.read_markers(next(c for c, _ in rc.walk(self.rgm.chunks) if c.cid == b'MRKS').data)
        barrel = next(m for m in markers if m.name == 'hf_mg42_hmg_marker_mg42_heavy_barrel_end')
        self.assertEqual(barrel.parent, 'carried_hmg_gun_bone')
        self.assertAlmostEqual(barrel.transform[9], -1.019, places=3)

    def test_bones_keep_their_names_and_meshes_take_the_tag(self):
        bones = [c.label for c, _ in __import__('relic_chunky').walk(self.rgm.chunks) if c.cid == b'BONE']
        self.assertIn('carried_ax_mg42', bones)
        self.assertNotIn(b'Carried_AX_MG42_Heavy_Tripod_Pin', self.model['rgm'])
        self.assertIn(b'hfmg42h_AX_MG42_Heavy_Tripod_Pin', self.model['rgm'])

    def test_the_gun_variable_is_declared_off_and_the_carried_flag_on(self):
        import relic_chunky as rc
        _, variables, _ = rc.read_variables(next(c for c, _ in rc.walk(self.rgo.chunks) if c.cid == b'DTBP').data)
        defaults = {v.name: v.default for v in variables}
        self.assertEqual(defaults['hf_mg42_hmg_visible'], 'off')
        self.assertEqual(defaults['_carried_hmg_show_mesh'], 'on')
        self.assertNotIn('mg42_tripod_visible', defaults)

    def test_every_condition_list_has_one_flag_per_condition(self):
        assert_condition_flags(self, self.model['rgo'])


def assert_condition_flags(test, rgo: bytes):
    """Every condition list reads with exactly one flag per condition and writes back unchanged (the
    first held models kept a selector's stock flags: 3 or 5 of them for 2 or 3 conditions)."""
    import relic_chunky as rc
    for c, parent in rc.walk(rc.read(rgo).chunks):
        if c.cid == b'CNBP':
            with test.subTest(owner=f'{parent.id} {parent.label}'):
                test.assertEqual(rc.write_conditions(rc.read_conditions(c.data)), c.data)


BK_ART = build.GAME / 'Blitzkrieg' / 'Archives' / 'BKArt.sga'


@unittest.skipUnless(BK_ART.exists() and ART_HIGH.exists(), 'Blitzkrieg or the stock archives not installed')
class BlitzkriegHeldModelTests(unittest.TestCase):
    """The held M1919 and .50 cal: every mesh a selector names exists in the .rgm under that name (run
    20261202T182304Z: Blitzkrieg keeps each mesh as its own FOLDMESH, and selectors renamed without
    the chunks left the guns unloaded), and their tripods show only once set up."""

    @classmethod
    def setUpClass(cls):
        import json
        import relic_chunky as rc
        config = json.loads(build.CONFIG.read_text(encoding='utf-8'))['heavy_machine_guns']
        archives = {path: build.Archive(path) for path in {g[k]['archive'] for g in config['guns'] for k in ('carried', 'firing')}}
        declarations = rc.read(build.Archive(config['declarations']['archive']).read(config['declarations']['model'] + '.rgo'))
        cls.models = {g['id']: build.held_model(g, archives, declarations) for g in config['guns'] if g['id'] in ('m1919', 'cal50')}

    def test_every_selected_mesh_exists(self):
        import relic_chunky as rc
        for gun, model in self.models.items():
            meshes = {c.label.lower() for c, _ in rc.walk(rc.read(model['rgm']).chunks) if c.cid == b'MESH'}
            for selector in rc.selectors(rc.read(model['rgo'])):
                with self.subTest(gun=gun, selector=selector.name):
                    self.assertLessEqual({m.lower() for m in selector.meshes}, meshes)

    def test_tripods_wait_for_the_set_up(self):
        import relic_chunky as rc
        for gun, model in self.models.items():
            tripod = next(s for s in rc.selectors(rc.read(model['rgo'])) if 'tripod' in ''.join(s.meshes).lower())
            self.assertIn('heavymachinegun_state != unarmed', [str(c) for c in tripod.conditions], gun)

    def test_the_muzzle_flash_condition_can_hold(self):
        import relic_chunky as rc
        for gun, model in self.models.items():
            rgo = rc.read(model['rgo'])
            _, variables, _ = rc.read_variables(next(c for c, _ in rc.walk(rgo.chunks) if c.cid == b'DTBP').data)
            self.assertEqual({v.name: v.default for v in variables}.get('piercing_state'), 'off', gun)

    def test_every_condition_list_has_one_flag_per_condition(self):
        for gun, model in self.models.items():
            with self.subTest(gun=gun):
                assert_condition_flags(self, model['rgo'])

    def test_the_team_weapons_tripod_stands_under_the_held_gun(self):
        """Mapped back through the held gun bone, each tripod vertex is where the team weapon has it
        under its own gun bone; the set-up tripod, which lay at the model's origin, is gone."""
        import json
        import struct
        import relic_chunky as rc
        config = {g['id']: g for g in json.loads(build.CONFIG.read_text(encoding='utf-8'))['heavy_machine_guns']['guns']}
        for gun, model in self.models.items():
            spec = config[gun]
            tag = build.mesh_tag(spec)
            held = rc.read(model['rgm'])
            full = rc.read(build.Archive(spec['firing']['archive']).read(spec['firing']['model'] + '.rgm'))
            to_team = rc.bone_frames(held)['carried_hmg_gun_bone'].inverse().then(rc.bone_frames(full)['hmg_gun_bone'])
            nodes = {rc.read_node(c.data).mesh.lower(): rc.read_node(c.data) for c, _ in rc.walk(held.chunks) if c.cid == b'NODE'}
            for name in spec['tripod']['meshes']:
                new = tag + name[len(tag):]
                with self.subTest(gun=gun, mesh=new):
                    self.assertEqual(nodes[new.lower()].bone, 'carried_hmg_gun_bone')
                    ours = [p for t in rc.mesh_triangles(held, {new.lower()}) for p in t]
                    theirs = [p for t in rc.mesh_triangles(full, {name.lower()}) for p in t]
                    self.assertEqual(len(ours), len(theirs))
                    worst = max(abs(a - b) for p, q in zip(ours, theirs) for a, b in zip(to_team.apply(p), q))
                    self.assertLess(worst, 1e-4)
            replaced = (tag + spec['tripod']['replaces'][len(tag):]).lower()
            self.assertNotIn(replaced, nodes)
            self.assertNotIn(replaced, {c.label.lower() for c, _ in rc.walk(held.chunks) if c.cid == b'MESH'})
            shown = {m.lower() for s in rc.selectors(rc.read(model['rgo'])) for m in s.meshes}
            self.assertNotIn(replaced, shown)
            self.assertTrue({(tag + n[len(tag):]).lower() for n in spec['tripod']['meshes']} <= shown)


@unittest.skipUnless(ART_HIGH.exists(), 'stock WW2ArtHigh.sga not installed')
class MotionTreeTests(unittest.TestCase):
    """The gunners' motion tree with the held guns' layer: a soldier holding a gun is animated as the
    MG42 team weapon's gunner, every way into the set-up node plays the gunner's set-up, and the stock
    gunners exactly as before (owner's report of 2026-12-02: held heavy machine guns were not held
    naturally; runs 20261202T203433Z and 203637Z: a gunner who took a gun up already set up stood at it)."""

    @classmethod
    def setUpClass(cls):
        import itertools
        import json
        import relic_chunky as rc
        cls.config = json.loads(build.CONFIG.read_text(encoding='utf-8'))['heavy_machine_guns']
        cls.tree = cls.config['motion_tree']
        cls.built = build.motion_tree(cls.config)
        high = build.Archive(cls.tree['archive'])
        cls.stock = rc.read(high.read(cls.tree['stock'] + '.rgo'))
        cls.copy = rc.read(cls.built['files'][build.model_path(cls.tree['model']) + '.rgo'])
        root = lambda chunky: next(c for c in next(c for c, _ in rc.walk(chunky.chunks) if c.cid == b'MTRE').children if c.cid == b'NODE')
        cls.stock_nodes, cls.copy_nodes = build.node_paths(root(cls.stock)), build.node_paths(root(cls.copy))
        _, variables, _ = rc.read_variables(next(c for c, _ in rc.walk(cls.stock.chunks) if c.cid == b'DTBP').data)
        cls.domains = {v.name.lower(): v.values for v in variables}
        cls.held = [g['variable'].lower() for g in cls.config['guns']]
        cls.team = [v.lower() for v in cls.tree['team_variables']]
        cls.stock_layer = cls.tree['layer']
        cls.held_layer = cls.stock_layer.rsplit('|', 1)[0] + '|' + cls.tree['held_layer']
        cls.product = itertools.product

    def transitions(self, chunky):
        import relic_chunky as rc
        out = []
        for c, _ in rc.walk(chunky.chunks):
            if c.cid == b'TRNS':
                parts = {k.cid: k.data for k in c.children}
                motion = rc._string(parts[b'MOTN'], 0)[0] if len(parts[b'MOTN']) > 4 else ''
                out.append((rc.read_transition(parts[b'DATA']), motion, parts[b'MOTN'], parts[b'CNBP']))
        return out

    def assignments(self, names):
        domains = [self.domains.get(n, ['off', 'on']) + ['<other>'] for n in names]
        for values in self.product(*domains):
            yield dict(zip(names, values))

    def conditions(self, node):
        import relic_chunky as rc
        return rc.read_conditions(next(c for c in node.children if c.cid == b'CNBP').data)

    def test_the_stock_layer_and_its_transitions_are_unchanged(self):
        import relic_chunky as rc
        self.assertEqual(rc._write(self.copy_nodes[self.stock_layer]), rc._write(self.stock_nodes[self.stock_layer]))
        own = lambda node: [c.data for c in node.children if c.kind == b'DATA']
        for path, node in self.stock_nodes.items():
            self.assertEqual(own(self.copy_nodes[path]), own(node), path)
        key = lambda t, m: (t.kind, t.source, t.target, t.rest, m)
        stock = [key(t, motn) + (c,) for t, _, motn, c in self.transitions(self.stock)]
        copy = [key(t, motn) + (c,) for t, _, motn, c in self.transitions(self.copy)]
        self.assertEqual(copy[:len(stock)], stock)

    def test_a_held_gun_is_animated_as_the_mg42s_gunner(self):
        """Each node of the held layer holds with one held gun shown when its stock twin holds with the
        MG42 shown; the nodes only a team weapon uses are not in it."""
        import relic_chunky as rc
        prefix = len(self.held_layer)
        held_paths = {p[prefix:] for p in self.copy_nodes if p.startswith(self.held_layer)}
        stock_paths = {p[len(self.stock_layer):] for p in self.stock_nodes if p.startswith(self.stock_layer)}
        dropped = {p for p in stock_paths if set(p.split('|')) & set(self.tree['drop'])}
        self.assertEqual(held_paths, stock_paths - dropped)
        self.assertEqual({p.rsplit('|', 1)[-1] for p in dropped}, set(self.tree['drop']))
        for rest in held_paths:
            stock = self.conditions(self.stock_nodes[self.stock_layer + rest])
            copy = self.conditions(self.copy_nodes[self.held_layer + rest])
            names = sorted({x.variable.lower() for x in stock + copy} - set(self.held) - set(self.team))
            for variable in self.held:
                for values in self.assignments(names):
                    held = {**values, **{n: 'off' for n in self.team + self.held}, variable: 'on'}
                    crew = {**values, **{n: 'off' for n in self.team + self.held}, 'mg42_tripod_visible': 'on'}
                    self.assertEqual(rc.holds(copy, held), rc.holds(stock, crew), (rest, variable, values))
            for values in self.assignments(names):  # no held gun: the layer rests in noweaspon
                none = {**values, **{n: 'off' for n in self.team + self.held}}
                if rest in ('|invisible', '|-'):
                    self.assertFalse(rc.holds(copy, none), rest)
            if rest == '|noweaspon':
                self.assertTrue(rc.holds(copy, {n: 'off' for n in self.team + self.held}))

    def test_every_way_into_set_up_plays_the_gunners_set_up(self):
        stock = [(t, m, motn, c) for t, m, motn, c in self.transitions(self.stock) if t.source.startswith(self.stock_layer + '|')]
        copy = [(t, m, motn, c) for t, m, motn, c in self.transitions(self.copy) if t.source.startswith(self.held_layer + '|')]
        set_up_motn = next(motn for t, m, motn, c in stock if m == self.tree['set_up_motion'])
        twins = {}
        for t, m, motn, c in stock:
            if set((t.source + '|' + t.target).split('|')) & set(self.tree['drop']):
                continue
            key = (self.held_layer + t.source[len(self.stock_layer):], self.held_layer + t.target[len(self.stock_layer):])
            twins[key] = (t.kind, t.rest, set_up_motn if m in self.tree['replace_motions'] else motn, c)
        entry = (f"{self.held_layer}|{self.tree['entry']['from']}", f"{self.held_layer}|{self.tree['entry']['to']}")
        found = {(t.source, t.target): (t.kind, t.rest, motn, c) for t, m, motn, c in copy}
        self.assertEqual(set(found), set(twins) | {entry})
        for key, value in twins.items():
            self.assertEqual(found[key], value, key)
        self.assertEqual(found[entry][2], set_up_motn)
        into = [m for t, m, motn, c in self.transitions(self.copy) if t.target == entry[1]]
        self.assertEqual(set(into), {self.tree['set_up_motion']})  # invisible, user, owner, noweaspon
        self.assertEqual(len(into), 4)

    def test_the_set_up_node_holds_the_set_ups_last_frame(self):
        import struct
        import relic_chunky as rc
        leaf = self.copy_nodes[f"{self.held_layer}|{self.tree['entry']['to']}"]
        motn = next(c.data for c in leaf.children if c.cid == b'MOTN')
        name, pos = rc._string(motn, 0)
        self.assertEqual(name, self.tree['set_up_motion'])
        instant = next(m for t, n, m, c in self.transitions(self.stock) if n == self.tree['hold_like'])
        self.assertEqual(motn[pos:], instant[len(rc._string(instant, 0)[0]) + 4:])  # once, from 0.999, as the instant set-up
        self.assertEqual(struct.unpack_from('<I', motn, pos)[0], 2)
        self.assertAlmostEqual(struct.unpack_from('<f', motn, pos + 4)[0], 0.999, places=3)
        stock_leaf = self.stock_nodes[f"{self.stock_layer}|{self.tree['entry']['to']}"]
        self.assertEqual(next(c.data for c in stock_leaf.children if c.cid == b'MOTN'), bytes(4))  # the team weapon's plays nothing

    def test_every_transition_names_nodes_of_the_tree(self):
        for t, m, motn, c in self.transitions(self.copy):
            self.assertIn(t.source, self.copy_nodes)
            self.assertIn(t.target, self.copy_nodes)

    def test_the_held_variables_are_declared_off(self):
        import relic_chunky as rc
        _, variables, _ = rc.read_variables(next(c for c, _ in rc.walk(self.copy.chunks) if c.cid == b'DTBP').data)
        declared = {v.name: (v.values, v.default) for v in variables}
        for variable in self.held:
            self.assertEqual(declared[variable], (['off', 'on'], 'off'))

    def test_one_copy_serves_both_detail_levels(self):
        files = self.built['files']
        base = build.model_path(self.tree['model'])
        self.assertEqual(self.built['failures'], [])
        self.assertEqual(self.built['animations'], 82)  # every one in the high and the low animation file
        low = build.Archive(self.tree['low_archive']).read(self.tree['stock'] + '.rgm')
        self.assertEqual(build.burnt(files[base + '.rgm']), build.burnt(low))
        self.assertIn(base + '.sua', files)

    def test_held_conditions_refuse_what_one_list_cannot_say(self):
        import relic_chunky as rc
        on = lambda name, any_of=False: rc.Condition(2, False, name, 'on', any_of)
        team, held = {'mg42_tripod_visible'}, ['hf_a', 'hf_b']
        with self.assertRaises(ValueError):  # (mg42 shown) and (a or b): two any-of groups
            build.held_conditions([on('mg42_tripod_visible'), on('a', True), on('b', True)], team, held, 'test')
        with self.assertRaises(ValueError):  # not shown, as an alternative
            build.held_conditions([rc.Condition(2, False, 'mg42_tripod_visible', 'off', True), on('b', True)], team, held, 'test')
        result = build.held_conditions([on('state'), on('mg42_tripod_visible')], team, held, 'test')
        self.assertEqual([(str(c), c.any_of) for c in result], [('state == on', False), ('hf_a == on', True), ('hf_b == on', True)])

    def test_the_motion_blueprint_names_the_copy(self):
        blueprint = self.tree['blueprint']
        stock = build.Archive(self.config['motion_tree']['blueprint_archive']).read(blueprint).decode('latin-1')
        text = self.built['files'][blueprint].decode('latin-1')
        before = [build.resolve(blueprint, e) for e in build.entries(stock)]
        after = [build.resolve(blueprint, e) for e in build.entries(text)]
        self.assertEqual(after, [build.model_path(self.tree['model']) if e == self.tree['stock'] else e for e in before])
        self.assertEqual(text.count('\r\n'), stock.count('\r\n') + 1)  # one comment line added


if __name__ == '__main__':
    unittest.main()
