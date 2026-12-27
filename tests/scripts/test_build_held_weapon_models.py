"""Tests for scripts/build-held-weapon-models.py: the blueprint text it reads and writes, and its plan on
made-up blueprints and models.

    cd scripts; python -m unittest test-build-held-weapon-models
"""
import importlib.util
from pathlib import Path
import tempfile
import types
import unittest

from kit import SCRIPTS

spec = importlib.util.spec_from_file_location('build', SCRIPTS.joinpath('build-held-weapon-models.py'))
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

    def test_models_go_on_the_lines_after_a_named_entry(self):
        """Before the soldier's mesh, as the stock blueprints list a soldier's weapons (the M2HB crew's
        carried gun after the .30 cal's: run 20261208T080615Z)."""
        text = build.with_models_after(STOCK, ['Allies\\Soldiers\\Weapons\\X'], RIFLEMAN, 'Allies\\Soldiers\\Weapons\\M1_Rifle')
        self.assertEqual(build.entries(text), ['..\\..\\Common\\CommonMeshes.abp', 'Weapons\\M1_RIFLE', '..\\..\\Allies\\Soldiers\\Weapons\\X',
                                               'Rifleman\\Rifleman'])
        self.assertIn('"Weapons\\\\M1_RIFLE", -- in use\r\n\t-- Hedgefire:', text)
        self.assertEqual(text.replace('\r\n', '\n').count('\n') - STOCK.replace('\r\n', '\n').count('\n'), 2)
        with self.assertRaises(ValueError):  # only a live entry counts, not a commented one
            build.with_models_after(STOCK, ['X'], RIFLEMAN, 'Allies\\Soldiers\\Weapons\\Old')


class StubModels(build.Models):
    """Blueprints and the variables each model shows, made up."""

    def __init__(self, blueprints, shows):
        self.blueprint_texts, self.shown = blueprints, shows

    def text(self, blueprint):
        return self.blueprint_texts.get(blueprint)

    def shows(self, model):
        return frozenset(self.shown.get(model, ()))

    def exists(self, model):
        return model in self.shown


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

    def test_a_base_text_is_extended_in_place_of_the_stock_one(self):
        # A blueprint another part writes (the motion tree's carried guns in the US machine gunners'):
        # the soldier's models are added to that text, not to the stock one.
        blueprints = {RIFLEMAN: 'model = { "Rifleman\\\\Rifleman" }'}
        base = 'model = { "Rifleman\\\\Rifleman", "Carried\\\\Gun" }'
        result = build.plan(CONFIG, {'items': ITEMS, 'animators': [animator('races\\allies\\soldiers\\rifleman')]},
                            StubModels(blueprints, SHOWS), bases={RIFLEMAN: base})
        self.assertEqual(result['failures'], [])
        (rifleman,) = result['soldiers']
        self.assertIn('Carried\\\\Gun', rifleman['text'])
        self.assertIn('Flamethrower', rifleman['text'])
        self.assertEqual(rifleman['base'], 'given')

    def test_a_configured_model_that_does_not_show_its_variable_fails(self):
        blueprints = {RIFLEMAN: 'model = { "Rifleman\\\\Rifleman" }'}
        shows = dict(SHOWS)
        shows['art/models/races/axis/soldiers/weapons/g43'] = set()
        result = build.plan(CONFIG, {'items': ITEMS, 'animators': [animator('races\\allies\\soldiers\\rifleman')]}, StubModels(blueprints, shows))
        self.assertTrue(any('shows no meshes on g43_visible' in failure for failure in result['failures']))


OFFICER = 'art/models/races/allies/soldiers/officer_lieutenant.abp'
OWN_CONFIG = dict(CONFIG, models=dict(CONFIG['models'], m1_carbine_visible='Allies\\Soldiers\\Weapons\\M1_Carbine'),
                  own_weapons={'animators': {'races\\allies\\soldiers\\officer_lieutenant':
                                             {'variables': ['M1_Carbine_Visible'], 'for': 'ebps/x/spotter.rgd'}}})
OWN_SHOWS = dict(SHOWS, **{'art/models/races/allies/soldiers/weapons/m1_carbine': {'m1_carbine_visible'}})


class OwnWeaponTests(unittest.TestCase):
    def test_a_soldiers_own_weapon_gets_its_model_and_nothing_the_shops_sell(self):
        blueprints = {OFFICER: 'model = { "Weapons\\\\M1911A1_Colt_45", "Officer\\\\Officer" }'}
        result = build.plan(OWN_CONFIG, {'items': ITEMS, 'animators': []}, StubModels(blueprints, OWN_SHOWS))
        self.assertEqual(result['failures'], [])
        (officer,) = result['soldiers']
        self.assertEqual(officer['blueprint'], OFFICER)
        self.assertEqual(officer['for'], 'ebps/x/spotter.rgd')
        self.assertEqual([a['model'] for a in officer['added']], ['Allies\\Soldiers\\Weapons\\M1_Carbine'])
        self.assertIn(build.OWN_WEAPON, officer['text'])
        self.assertNotIn(build.OWN, officer['text'])

    def test_an_own_weapon_already_shown_adds_nothing(self):
        blueprints = {OFFICER: 'model = { "Weapons\\\\M1_Carbine" }'}
        result = build.plan(OWN_CONFIG, {'items': ITEMS, 'animators': []}, StubModels(blueprints, OWN_SHOWS))
        self.assertEqual(result['failures'], [])
        self.assertIsNone(result['soldiers'][0]['text'])

    def test_a_soldier_in_both_lists_gets_his_own_weapon_and_the_shops_in_one_override(self):
        # The US Lieutenant: the spotter's carbine (own_weapons) and, since every squad of men picks
        # weapons up (2026-12-09), the shops' weapons for the command platoon.
        blueprints = {OFFICER: 'model = { "Officer\\\\Officer" }'}
        result = build.plan(prop_config(['Allies\\Props\\binoculars']),
                            {'items': ITEMS, 'animators': [animator('races\\allies\\soldiers\\officer_lieutenant')]},
                            StubModels(blueprints, PROP_SHOWS))
        self.assertEqual(result['failures'], [])
        (officer,) = result['soldiers']
        self.assertEqual(officer['for'], 'ebps/x/spotter.rgd')
        self.assertEqual(officer['squads'], ['sbps/x.rgd'])
        self.assertEqual([a['model'] for a in officer['added']],
                         ['Allies\\Soldiers\\Weapons\\Flamethrower', 'Axis\\Soldiers\\Weapons\\G43',
                          'Allies\\Soldiers\\Weapons\\M1_Carbine', 'Allies\\Props\\binoculars'])
        self.assertEqual(officer['text'].count('M1_Carbine'), 1)

    def test_a_missing_blueprint_fails(self):
        result = build.plan(OWN_CONFIG, {'items': ITEMS, 'animators': []}, StubModels({}, OWN_SHOWS))
        self.assertTrue(any('own_weapons' in failure for failure in result['failures']))


class ModelSourceTests(unittest.TestCase):
    """Where Models finds a blueprint the stock archive lacks."""

    def models(self, bases, data):
        models = build.Models.__new__(build.Models)
        models.blueprints = types.SimpleNamespace(read=lambda path: None)
        models.bases, models.data = bases, data
        return models

    def test_a_blueprint_this_build_writes_reads_its_base_and_a_copied_one_the_mods_file(self):
        # Blitzkrieg's crew blueprints this build extends (config/blitzkrieg-copies.json art.held_blueprints)
        # are read from Blitzkrieg, never from the mod's file, which is this build's own output; a
        # blueprint they include, copied by scripts/copy-blitzkrieg-art.py, is read from the mod.
        with tempfile.TemporaryDirectory() as folder:
            data = Path(folder)
            soldiers = data / 'art/models/races/allies/soldiers'
            soldiers.mkdir(parents=True)
            (soldiers / 'paratrooper_base82.abp').write_text('model = { "Base" }', encoding='latin-1')
            (soldiers / 'paratrooper82.abp').write_text('model = { "Ours" }', encoding='latin-1')
            models = self.models({'art/models/races/allies/soldiers/paratrooper82.abp': 'model = { "Theirs" }'}, data)
            self.assertEqual(models.text('art/models/races/allies/soldiers/paratrooper82.abp'), 'model = { "Theirs" }')
            self.assertEqual(models.text('art/models/races/allies/soldiers/paratrooper_base82.abp'), 'model = { "Base" }')
            self.assertIsNone(models.text('art/models/races/allies/soldiers/nobody.abp'))


def prop_config(props):
    return dict(OWN_CONFIG, own_weapons={'animators': {'races\\allies\\soldiers\\officer_lieutenant':
                                                       {'variables': ['M1_Carbine_Visible'], 'props': props, 'for': 'ebps/x/spotter.rgd'}}})


PROP_SHOWS = dict(OWN_SHOWS, **{'art/models/races/allies/props/binoculars': set()})


class OwnPropTests(unittest.TestCase):
    def test_a_soldiers_own_prop_is_listed_after_his_weapon(self):
        blueprints = {OFFICER: 'model = { "Weapons\\\\M1911A1_Colt_45", "Officer\\\\Officer" }'}
        result = build.plan(prop_config(['Allies\\Props\\binoculars']), {'items': ITEMS, 'animators': []}, StubModels(blueprints, PROP_SHOWS))
        self.assertEqual(result['failures'], [])
        (officer,) = result['soldiers']
        self.assertEqual([a['model'] for a in officer['added']], ['Allies\\Soldiers\\Weapons\\M1_Carbine', 'Allies\\Props\\binoculars'])
        self.assertIn(build.OWN_PROP, officer['text'])
        self.assertIn('"..\\\\..\\\\Allies\\\\Props\\\\binoculars"', officer['text'])
        self.assertLess(officer['text'].index('M1_Carbine'), officer['text'].index('binoculars'))

    def test_a_prop_already_listed_adds_nothing(self):
        blueprints = {OFFICER: 'model = { "Weapons\\\\M1_Carbine", "..\\\\Props\\\\Binoculars" }'}
        result = build.plan(prop_config(['Allies\\Props\\binoculars']), {'items': ITEMS, 'animators': []}, StubModels(blueprints, PROP_SHOWS))
        self.assertEqual(result['failures'], [])
        self.assertIsNone(result['soldiers'][0]['text'])

    def test_a_prop_that_does_not_exist_fails(self):
        blueprints = {OFFICER: 'model = { "Officer\\\\Officer" }'}
        result = build.plan(prop_config(['Allies\\Props\\nothing']), {'items': ITEMS, 'animators': []}, StubModels(blueprints, PROP_SHOWS))
        self.assertTrue(any('own_weapons props' in failure for failure in result['failures']))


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

    def test_the_set_up_tag_keeps_every_names_length(self):
        tag = build.mesh_tag({'id': 'mg42_hmg'}, 'hs')
        self.assertEqual(tag, 'hsmg42h_')
        self.assertNotEqual(tag, build.mesh_tag({'id': 'mg42_hmg'}))
        tagged = build.tagger(tag)
        for name in ('AX_MG42', 'AX_MG42_Goblins', 'mg42_tripod_gun', 'a'):
            self.assertEqual(len(tagged(name)), len(name), name)
        self.assertEqual(tagged('AX_MG42_Goblins'), 'hsmg42h_Goblins')
        self.assertEqual(tagged('AX_MG42'), 'hsmg42h')

    def test_conditions_as_config_text(self):
        conditions = build.parse_conditions(['mood == calm', 'state != fire', 'a == on | b == off'])
        self.assertEqual([(str(c), c.any_of) for c in conditions],
                         [('mood == calm', False), ('state != fire', False), ('a == on', True), ('b == off', True)])
        for lines in (['a == on | b == on', 'c == on | d == on'], ['a = on'], ['a ==']):
            with self.assertRaises(ValueError):
                build.parse_conditions(lines)

    def test_a_tree_node(self):
        import struct
        import relic_chunky as rc
        template = rc.Chunk(b'FOLD', b'NODE', 1, bytes(8), b'x\x00', children=[
            rc.Chunk(b'DATA', b'INFO', 2, bytes(8), b'\x00', b'\x01' * 9),
            rc.Chunk(b'DATA', b'CNBP', 3, bytes(8), b'\x00', bytes(4)),
            rc.Chunk(b'DATA', b'MOTN', 1, bytes(8), b'\x00', bytes(4))])
        leaf = build.tree_node(template, 'fire', 0, build.parse_conditions(['state == fire']), 'HF\\FIRE', 2)
        info, cnbp, motn = (c.data for c in leaf.children)
        self.assertEqual(leaf.label, 'fire')
        self.assertEqual(info, bytes.fromhex('00000000000000803f'))  # as every stock gunner leaf
        self.assertEqual([str(c) for c in rc.read_conditions(cnbp)], ['state == fire'])
        self.assertEqual(motn, rc.pack('HF\\FIRE') + struct.pack('<I9f', 2, 0, 1, 1, 1, 0, 0, 0, 0, 1))
        parent = build.tree_node(template, 'ready', 2, [], children=[leaf])
        self.assertEqual(parent.children[0].data, bytes.fromhex('02000000000000803f'))
        self.assertEqual(parent.children[2].data, bytes(4))
        self.assertIs(parent.children[3], leaf)
        self.assertEqual(template.label, 'x')  # the template is left as it was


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
        cls.set_up = config['set_up']
        archive = build.Archive(cls.gun['carried']['archive'])
        declarations = rc.read(build.Archive(config['declarations']['archive']).read(config['declarations']['model'] + '.rgo'))
        cls.model = build.held_model(cls.gun, {cls.gun['carried']['archive']: archive}, declarations, cls.set_up)
        cls.rgo, cls.rgm = rc.read(cls.model['rgo']), rc.read(cls.model['rgm'])
        cls.team_rgm = rc.read(archive.read(cls.gun['firing']['model'] + '.rgm'))

    def test_the_carried_copy_hands_over_to_the_set_up_copy(self):
        """The carried gun shows while carried (unarmed) and while the gunner sets it up or tears it down
        until the stock events hide it (_carried_hmg_show_mesh off at 2.95 s of the set-up, on at the
        tear-down's start); the planted gun from then on; never both, never while invisible; the team
        weapon's sandbags as the team weapon shows them (never: run 20261203T093654Z)."""
        import itertools
        import relic_chunky as rc
        selectors = rc.selectors(self.rgo)
        carried = [s for s in selectors if s.name.startswith('hfmg42h_')]
        planted = [s for s in selectors if s.name.startswith('hsmg42h_')]
        self.assertEqual(len(carried) + len(planted), len(selectors))
        self.assertEqual({s.name for s in planted}, {'hsmg42h_pod_gun', 'hsmg42h_pod_frontleg', 'hsmg42h_dbags'})
        states = ['invisible', 'unarmed', 'ready', 'aim', 'fire', 'reload', 'cooldown', 'offhand']
        for state, flag, held in itertools.product(states, ('on', 'off'), ('on', 'off')):
            values = {'hf_mg42_hmg_visible': held, 'heavymachinegun_state': state, '_carried_hmg_show_mesh': flag}
            with self.subTest(**values):
                shown = held == 'on' and state != 'invisible'
                for s in carried:
                    self.assertEqual(rc.holds(s.conditions, values), shown and (state == 'unarmed' or flag == 'on'), s.name)
                for s in planted:
                    expected = shown and state != 'unarmed' and flag == 'off' and s.name != 'hsmg42h_dbags'
                    self.assertEqual(rc.holds(s.conditions, values), expected, s.name)

    def test_the_planted_gun_is_the_team_weapons(self):
        """Its two merged meshes, tagged, with every mesh they hold named by a selector, skinned on bones
        the held model has with the team weapon's own bind (the clashing tripod legs renamed); the
        skeleton and the selectors counted (run 20261203T092748Z: uncounted selectors were not read)."""
        import struct
        import relic_chunky as rc
        self.assertEqual(self.model['set_up']['meshes'], ['merged material-[mg42_hmg_setup,Shd_AX_MG42]', 'merged material-[mg42_hmg_setup,Ammo]'])
        held = {b.name.lower(): b for b in rc.read_bones(self.rgm)}
        world, team = rc.bone_frames(self.rgm), rc.bone_frames(self.team_rgm)
        for name in self.model['set_up']['bones']:
            stock = {'hfg_bone01': 'hmg_bone01', 'hfg_bone02': 'hmg_bone02'}.get(name, name)
            self.assertLess(max(abs(a - b) for a, b in zip(world[name.lower()].position, team[stock.lower()].position)), 1e-5, name)
        self.assertEqual(held['hfg_bone02'].parent, 'hmg_tripod_rearlegs_bone')
        group = next(c for c, _ in rc.walk(self.rgm.chunks) if c.cid == b'MGRP')
        inside = set()
        def names_in(data):  # every length-prefixed name in the data
            out = set()
            for at in range(len(data) - 8):
                (length,) = struct.unpack_from('<I', data, at)
                text = data[at + 4:at + 4 + length]
                if 4 <= length <= 63 and len(text) == length and text.replace(b'_', b'a').isalnum() and text.isascii():
                    out.add(text.decode().lower())
            return out
        for mesh in (c for c in group.children if c.cid == b'MESH' and 'mg42_hmg_setup' in c.label):
            strings = set().union(*(names_in(k.data) for k, _ in rc.walk(mesh.children) if k.kind == b'DATA'))
            self.assertNotIn('hmg_bone02', strings)
            self.assertFalse({s for s in strings if s.startswith(('hmg_', 'hfg_', 'ax_mg42'))} - set(held), mesh.label)
            inside |= {s for s in strings if s.startswith('hsmg42h')}
        shown = {m.lower() for s in rc.selectors(self.rgo) if s.name.startswith('hsmg42h_') for m in s.meshes}
        self.assertEqual(inside, shown)
        msbp = next(c for c, _ in rc.walk(self.rgo.chunks) if c.cid == b'MSBP')
        self.assertEqual(struct.unpack('<I', msbp.children[0].data), (len(rc.selectors(self.rgo)),))
        skeleton = next(c for c, _ in rc.walk(self.rgm.chunks) if c.cid == b'SKEL')
        self.assertEqual(struct.unpack('<I', next(c for c in skeleton.children if c.cid == b'INFO').data), (len(held),))

    def test_firing_actions_markers_and_tracer(self):
        """The firing markers hang on the planted gun's bone as on the team weapon: the engine turns the
        gunner until his weapon's muzzle faces the target (run 20261203T090222Z: with them on the carried
        gun, which lies across him in its bind, he knelt at a right angle to it)."""
        import relic_chunky as rc
        self.assertEqual(self.model['tracer'], 'hf_mg42_hmg_mg42_tracer')
        self.assertIn('hf_mg42_hmg_mg42_tracer', self.model['actions'])
        self.assertNotIn('hf_mg42_hmg_death', self.model['actions'])  # the physics orphan stays out
        markers = rc.read_markers(next(c for c, _ in rc.walk(self.rgm.chunks) if c.cid == b'MRKS').data)
        team = {m.name: m for m in rc.read_markers(next(c for c, _ in rc.walk(self.team_rgm.chunks) if c.cid == b'MRKS').data)}
        barrel = next(m for m in markers if m.name == 'hf_mg42_hmg_marker_mg42_heavy_barrel_end')
        self.assertEqual(barrel.parent, 'hmg_gun_bone')
        self.assertEqual(barrel.transform, team['marker_mg42_heavy_barrel_end'].transform)
        self.assertTrue(all(m.parent == 'hmg_gun_bone' for m in markers if m.name.startswith('hf_')))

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
        cls.models = {g['id']: build.held_model(g, archives, declarations, config['set_up']) for g in config['guns'] if g['id'] in ('m1919', 'cal50')}

    def test_every_selected_mesh_exists(self):
        import relic_chunky as rc
        for gun, model in self.models.items():
            meshes = {c.label.lower() for c, _ in rc.walk(rc.read(model['rgm']).chunks) if c.cid == b'MESH'}
            for selector in rc.selectors(rc.read(model['rgo'])):
                with self.subTest(gun=gun, selector=selector.name):
                    self.assertLessEqual({m.lower() for m in selector.meshes}, meshes)

    def test_tripods_wait_for_the_set_up(self):
        """The carried gun's tripod shows while it is being set up, until the planted gun shows."""
        import relic_chunky as rc
        for gun, model in self.models.items():
            tripod = next(s for s in rc.selectors(rc.read(model['rgo'])) if s.name.startswith('hf') and 'tripod' in ''.join(s.meshes).lower())
            self.assertEqual([str(c) for c in tripod.conditions][2:], ['heavymachinegun_state != unarmed', '_carried_hmg_show_mesh == on'], gun)

    def test_the_planted_gun_is_the_team_weapons(self):
        """The team weapon's planted gun, tripod, ammunition box and belts (the reloading belt while
        reloading, the other else), on its own bones and with its belts' material and textures."""
        import itertools
        import struct
        import relic_chunky as rc
        for gun, model in self.models.items():
            rgm, rgo = rc.read(model['rgm']), rc.read(model['rgo'])
            meshes = {c.label.lower() for c, _ in rc.walk(rgm.chunks) if c.cid == b'MESH'}
            bones = {b.name.lower() for b in rc.read_bones(rgm)}
            group = next(c for c, _ in rc.walk(rgm.chunks) if c.cid == b'MGRP')
            nodes = [rc.read_node(c.data) for c in group.children if c.cid == b'NODE']
            materials = {c.label for c, _ in rc.walk(rgm.chunks) if c.cid == b'MTRL'}
            with self.subTest(gun=gun):
                self.assertEqual(len(model['set_up']['textures']), 4)
                self.assertEqual(len(materials), 2)
                self.assertTrue(all(n.bone.lower() in bones for n in nodes if n.bone))
                planted = [s for s in rc.selectors(rgo) if s.name.startswith('hs')]
                self.assertTrue(all(m.lower() in meshes for s in planted for m in s.meshes))
                belts = [s for s in planted if any('ammobelt' in m.lower() for m in s.meshes)]
                self.assertEqual(len(belts), 2)
                variable = f"hf_{gun}_visible"
                for state in ('ready', 'fire', 'reload'):
                    values = {variable: 'on', 'heavymachinegun_state': state, '_carried_hmg_show_mesh': 'off'}
                    self.assertEqual(sum(rc.holds(s.conditions, values) for s in belts), 1, state)
                msbp = next(c for c, _ in rc.walk(rgo.chunks) if c.cid == b'MSBP')
                self.assertEqual(struct.unpack('<I', msbp.children[0].data), (len(rc.selectors(rgo)),))

    def test_the_muzzle_marker_hangs_on_the_planted_gun(self):
        import relic_chunky as rc
        for gun, model in self.models.items():
            markers = rc.read_markers(next(c for c, _ in rc.walk(rc.read(model['rgm']).chunks) if c.cid == b'MRKS').data)
            self.assertTrue(all(m.parent == 'm1919_hinge_pivot01' for m in markers if m.name.startswith('hf_')), gun)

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


@unittest.skipUnless(BK_ART.exists() and ART_HIGH.exists(), 'Blitzkrieg or the stock archives not installed')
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
        cls.built = build.motion_tree(cls.config, {})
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
        gunner = f"|{self.tree['entry']['to']}|"  # the gun entity's gunner under the set-up node: its own test
        held_paths = {p[prefix:] for p in self.copy_nodes if p.startswith(self.held_layer) and gunner not in p[prefix:]}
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

    def test_the_set_up_node_plays_the_gun_entitys_gunner(self):
        """For every state of the gun, mood and suppression, exactly one branch of each level of the held
        set-up node holds, and it plays the gun entity's gunner as the stock gun entity's tree does: firing,
        the MG42's reload at an MG42 and the Browning's at the others, the tense or calm idles at random,
        else the centre aim pose (owner's report of 2026-12-03: holding the set-up's last frame, the gunner
        knelt beside his gun at a right angle to it)."""
        import struct
        import relic_chunky as rc
        node = self.copy_nodes[f"{self.held_layer}|{self.tree['entry']['to']}"]
        self.assertEqual(next(c.data for c in node.children if c.cid == b'MOTN'), bytes(4))
        stock_leaf = self.stock_nodes[f"{self.stock_layer}|{self.tree['entry']['to']}"]
        self.assertEqual(next(c.data for c in stock_leaf.children if c.cid == b'MOTN'), bytes(4))  # the team weapon's plays nothing
        prefix = self.tree['gunner']['prefix'] + 'SETUP\\KNEEL\\STOP\\'
        own = {c.label for c, _ in rc.walk(rc.read(self.built['files'][build.model_path(self.tree['model']) + '.rga']).chunks)
               if c.kind == b'FOLD' and c.cid == b'ANIM'}

        def plays(chunk):
            motn = next(c.data for c in chunk.children if c.cid == b'MOTN')
            name, pos = rc._string(motn, 0)
            return name, struct.unpack_from('<I', motn, pos)[0]

        def choose(chunk, values):
            kind = struct.unpack_from('<I', next(c.data for c in chunk.children if c.cid == b'INFO'))[0]
            children = [c for c in chunk.children if c.cid == b'NODE']
            if kind == 0:
                return [plays(chunk)]
            if kind == 2:
                return sorted(plays(c) for c in children)
            held = [c for c in children if rc.holds(self.conditions(c), values)]
            self.assertEqual(len(held), 1, (chunk.label, values, [c.label for c in held]))
            return choose(held[0], values)

        calm = sorted((prefix + f'CALM_IDLES\\HUB_A\\0{i}', 0) for i in range(1, 6))
        tense = sorted((prefix + f'TENSE_IDLES\\HUB_A\\0{i}', 0) for i in range(1, 7))
        for state in ('ready', 'aim', 'fire', 'reload', 'cooldown', 'offhand'):
            for mood, suppression, gun in self.product(self.domains['mood'], self.domains['suppression'], self.held):
                values = {'heavymachinegun_state': state, 'mood': mood, 'suppression': suppression,
                          **{v: 'off' for v in self.held}, gun: 'on'}
                expected = {'fire': [(prefix + 'FIRE_MG42_TRI\\M_Centre', 2)],
                            'reload': [(prefix + ('RELOAD\\Reload_MG42_tri' if 'mg42' in gun else 'RELOAD\\Reload_Browning30cal_Tri'), 1)],
                            'ready': calm if (mood, suppression) == ('calm', 'normal') else tense}.get(state, [(prefix + 'AIM_MG42_TRI\\M_Centre', 2)])
                with self.subTest(**values):
                    chosen = choose(node, values)
                    self.assertEqual(chosen, expected)
                    self.assertTrue({name for name, _ in chosen} <= own)

    def test_the_gunner_animations_pose_the_soldier_as_the_gun_entity_poses_its_gunner(self):
        """Each converted animation puts every bone of the soldier, on the gunners' tree's skeleton, where
        the stock one puts the gun entity's gunner on its own skeleton, and every bone of the gun where it
        puts the gun's (run 20261203T093654Z: the held gunner kneels behind his gun, as the stock gunner)."""
        import relic_chunky as rc
        high = build.Archive(self.tree['archive'])
        stock = rc.read(high.read(self.tree['animations']))
        theirs = {c.label: c for c, _ in rc.walk(stock.chunks) if c.kind == b'FOLD' and c.cid == b'ANIM'}
        ours = {c.label: c for c, _ in rc.walk(rc.read(self.built['files'][build.model_path(self.tree['model']) + '.rga']).chunks)
                if c.kind == b'FOLD' and c.cid == b'ANIM'}
        soldier = rc.read_bones(rc.read(self.built['files'][build.model_path(self.tree['model']) + '.rgm']))
        gun_model = rc.read(build.Archive(self.config['set_up']['gun_model']['archive']).read(self.config['set_up']['gun_model']['model'] + '.rgm'))
        gun = rc.read_bones(gun_model)
        renamed = {v.lower(): k.lower() for k, v in self.config['set_up']['rename_bones'].items()}
        channels = lambda anim: rc.read_channels(next(c for c, _ in rc.walk(anim.children) if c.cid == b'CHRC').data)
        self.assertEqual(sorted(ours), sorted(self.tree['gunner']['prefix'] + n for n in build.gunner_names(self.tree)))
        for name, anim in ours.items():
            mine, stock_channels = channels(anim), channels(theirs[name[len(self.tree['gunner']['prefix']):]])
            plain = {c.bone.lower() for c in stock_channels[0] if c.kind in (3, 4)}
            for t in (0.0, 0.3, 0.71, 1.0):
                a, b = rc.posed(soldier, *mine, t), rc.posed(gun, *stock_channels, t)
                compared = 0
                for bone, frame in a.items():
                    if bone.startswith('metarig_'):
                        other = 'gunner_' + bone
                    elif renamed.get(bone, bone) in plain and not bone.startswith(('hmg_bone', 'brown_leg')):
                        other = renamed.get(bone, bone)
                    else:
                        continue
                    compared += 1
                    with self.subTest(animation=name, t=t, bone=bone):
                        self.assertLess(max(abs(x - y) for x, y in zip(frame.position, b[other].position)), 1e-4)
                        self.assertLess(max(abs(x - y) for p, q in zip(frame.rotation, b[other].rotation) for x, y in zip(p, q)), 1e-4)
                self.assertGreaterEqual(compared, 54, name)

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
        """The tree's mesh is the stock high detail one, which the low one equals but for its build time,
        with the gun entity's gun bones after its own (the gunner animations move them)."""
        import relic_chunky as rc
        files = self.built['files']
        base = build.model_path(self.tree['model'])
        self.assertEqual(self.built['failures'], [])
        # The stock tree's 82, every one in the high and the low animation file, and Blitzkrieg's for its
        # layer, in the mod's copy of the model they name (the failures check both).
        self.assertEqual(self.built['animations'], 82 + len(self.built['blitzkrieg_layer']['animations']))
        high, low = (build.Archive(self.tree[k]).read(self.tree['stock'] + '.rgm') for k in ('archive', 'low_archive'))
        self.assertEqual(build.burnt(high), build.burnt(low))
        stock, built = rc.read_bones(rc.read(high)), rc.read_bones(rc.read(files[base + '.rgm']))
        self.assertEqual(built[:len(stock)], stock)
        gun_model = rc.read(build.Archive(self.config['set_up']['gun_model']['archive']).read(self.config['set_up']['gun_model']['model'] + '.rgm'))
        self.assertEqual(built[len(stock):], build.set_up_bones(gun_model, self.config['set_up']))
        self.assertEqual([b.name for b in built[len(stock):]][:3], ['hmg_root_bone', 'hmg_tripod_bone', 'hmg_gun_bone'])
        self.assertIn(base + '.sua', files)

    def test_the_tree_plays_its_own_animation_file_by_name(self):
        """The gunner animations are the tree's own file's, counted there; the tree names them in its nodes
        only, as the stock gun entity's tree plays its own (run 20261203T093353Z: a reference to the
        model's own file was not loaded)."""
        import relic_chunky as rc
        base = build.model_path(self.tree['model'])
        rga = rc.read(self.built['files'][base + '.rga'])
        self.assertEqual(rc.animation_count(next(c for c in rga.chunks if c.cid == b'MODL')), len(build.gunner_names(self.tree)))
        self.assertEqual(rc.animation_count(next(c for c in self.copy.chunks if c.cid == b'MODL')),
                         rc.animation_count(next(c for c in self.stock.chunks if c.cid == b'MODL'))
                         + len(self.built['blitzkrieg_layer']['animations']))
        own_model = 'art\\models\\races\\' + self.tree['model'].lower()
        self.assertFalse([x for c, _ in rc.walk(self.copy.chunks) if c.cid == b'XREF' for x in [rc.read_xref(c.data)] if x[0].lower() == own_model])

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


@unittest.skipUnless(BK_ART.exists() and ART_HIGH.exists(), 'Blitzkrieg or the stock archives not installed')
class BlitzkriegLayerTests(unittest.TestCase):
    """Blitzkrieg's layer for its own team guns (weapon_m1919) in the gunners' tree, as Blitzkrieg has it, so
    that the copied M1919A4 and M2HB teams' gunners carry, set up and man their guns (the owner's scene of
    2026-12-07; run 20261208T064858Z: on the stock tree the gunner walked beside the gun set up and carried
    none): its nodes, transitions, animations, events and actions are Blitzkrieg's, every variable they and
    the carried guns' models name is declared as Blitzkrieg declares it, and the stock layer is untouched."""

    @classmethod
    def setUpClass(cls):
        import json
        import relic_chunky as rc
        cls.config = json.loads(build.CONFIG.read_text(encoding='utf-8'))['heavy_machine_guns']
        cls.tree = cls.config['motion_tree']
        cls.port = cls.tree['blitzkrieg_layer']
        cls.layer = cls.port['layer']
        cls.built = build.motion_tree(cls.config, {})
        cls.copy = rc.read(cls.built['files'][build.model_path(cls.tree['model']) + '.rgo'])
        cls.stock = rc.read(build.Archive(cls.tree['archive']).read(cls.tree['stock'] + '.rgo'))
        cls.archives = [build.Archive(path) for path in cls.port['archives']]
        cls.theirs = rc.read(cls.blitzkrieg(cls.port['model'] + '.rgo'))

    @classmethod
    def blitzkrieg(cls, path):
        """A file of Blitzkrieg's, as its module mounts its archives."""
        return next(d for d in (a.read(path) for a in cls.archives) if d is not None)

    def nodes(self, chunky):
        return build.node_paths(next(c for c in build.chunk(chunky.chunks, b'MTRE').children if c.cid == b'NODE'))

    def transitions(self, chunky):
        return [c for c in build.chunk(chunky.chunks, b'MTRE').children if c.cid == b'TRNS']

    def inside(self, transition):
        import relic_chunky as rc
        step = rc.read_transition(build.chunk(transition.children, b'DATA').data)
        return all(p == self.layer or p.startswith(self.layer + '|') for p in (step.source, step.target))

    def events(self, chunky):
        kids = build.chunk(chunky.chunks, b'EVCT').children
        return [(kids[i].data, kids[i + 1].data) for i in range(0, len(kids), 2)]

    def actions(self, chunky):
        return {c.label: c.data for c in build.chunk(chunky.chunks, b'ACTC').children}

    def test_the_layer_is_blitzkriegs_beside_the_stock_one(self):
        import relic_chunky as rc
        ours, theirs = self.nodes(self.copy), self.nodes(self.theirs)
        self.assertEqual(rc._write(ours[self.layer]), rc._write(theirs[self.layer]))
        parent = ours[self.layer.rsplit('|', 1)[0]]
        self.assertEqual([c.label for c in parent.children if c.cid == b'NODE'],
                         [self.tree['layer'].rsplit('|', 1)[1], self.layer.rsplit('|', 1)[1], self.tree['held_layer']])

    def test_its_transitions_are_blitzkriegs_after_the_stock_ones(self):
        import relic_chunky as rc
        theirs = [rc._write(t) for t in self.transitions(self.theirs) if self.inside(t)]
        self.assertEqual(len(theirs), 11)
        stock = len(self.transitions(self.stock))
        self.assertEqual([rc._write(t) for t in self.transitions(self.copy)][stock:stock + len(theirs)], theirs)
        self.assertEqual(len([t for t in self.transitions(self.copy) if self.inside(t)]), len(theirs))

    def test_the_animations_it_plays_are_blitzkriegs(self):
        """The four it adds are Blitzkrieg's references to its M1919A4's carried model; the stock tree's stay
        as they are. One it shares with the stock tree, the instant set-up, Blitzkrieg takes from its own
        copy of the gun entity's animations, which holds the stock animation byte for byte."""
        import relic_chunky as rc
        anims = lambda chunky: {c.label.lower(): c for c in build.chunk(chunky.chunks, b'MODL').children if c.cid == b'ANIM'}
        ours, stock, theirs = anims(self.copy), anims(self.stock), anims(self.theirs)
        added = [label for label in ours if label not in stock]
        self.assertEqual(added, ['m1919_sync_setup', 'm1919_sync_attach', 'm1919_sync_teardown', 'm1919_sync_detach'])
        self.assertEqual(self.built['blitzkrieg_layer']['animations'], [ours[label].label for label in added])
        for label in added:
            self.assertEqual(rc._write(ours[label]), rc._write(theirs[label]))
        for label, anim in stock.items():
            self.assertEqual(rc._write(ours[label]), rc._write(anim), label)
        steps = [t for t in self.transitions(self.copy) if self.inside(t)]
        played = {rc._string(c.data, 0)[0].lower() for c, _ in rc.walk([self.nodes(self.copy)[self.layer]] + steps)
                  if c.cid == b'MOTN' and len(c.data) > 4}
        self.assertLessEqual(played, set(ours))
        self.assertEqual(sorted(label for label in played & set(stock) if rc._write(stock[label]) != rc._write(theirs[label])), ['instant_setup'])
        animation = lambda rga, name: next(rc._write(c) for c, _ in rc.walk(rc.read(rga).chunks)
                                           if c.kind == b'FOLD' and c.cid == b'ANIM' and c.label.lower() == name.lower())
        model, name = rc.read_xref(build.chunk(theirs['instant_setup'].children, b'XREF').data)
        self.assertEqual(animation(self.blitzkrieg(model.replace('\\', '/').lower() + '.rga'), name),
                         animation(build.Archive(self.tree['archive']).read(self.tree['animations']), name))

    def test_its_events_and_actions_are_blitzkriegs(self):
        """Blitzkrieg's twelve events of the four animations follow the stock events; every action an event
        names is the tree's; the five actions they add are Blitzkrieg's, and the stock ones, the editor's
        preview action (_currentview) included, stay as they are."""
        import relic_chunky as rc
        stock, ours, theirs = self.events(self.stock), self.events(self.copy), self.events(self.theirs)
        self.assertEqual(ours[:len(stock)], stock)
        self.assertEqual(ours[len(stock):], [e for e in theirs if e not in stock])
        self.assertEqual(len(ours) - len(stock), 12)
        mine, base, bk = self.actions(self.copy), self.actions(self.stock), self.actions(self.theirs)
        named = {rc._string(e, rc._string(e, 0)[1] + 4)[0] for e, _ in ours}
        self.assertLessEqual(named, set(mine))
        self.assertEqual({k: v for k, v in mine.items() if k in base}, base)
        added = [k for k in mine if k not in base]
        self.assertEqual(added, ['act_hide_m1919_setup', 'act_show_m1919_setup', 'hmg_attach_skeleton_2.30',
                                 'carried_hmg_hide_mesh_3.85', 'hmg_attach_skeleton_3.85'])
        for name in added + sorted(named & set(base)):
            self.assertEqual(mine[name], bk[name], name)

    def test_every_variable_it_names_is_declared_as_blitzkrieg_declares_it(self):
        """Its nodes, transitions and events, the states its actions set and the selectors of the carried
        guns the slot weapon list adds name four variables the stock tree does not declare; a condition on a
        variable that no model of the soldier declares never holds (docs/held-weapon-models.md)."""
        import relic_chunky as rc
        declared = lambda chunky: rc.read_variables(build.chunk(chunky.chunks, b'DTBP').data)[1]
        ours, stock, theirs = declared(self.copy), declared(self.stock), declared(self.theirs)
        self.assertEqual(ours[:len(stock)], stock)
        bk = {v.name.lower(): v for v in theirs}
        added = [v for v in ours[len(stock):] if v.name.lower() in bk]
        self.assertEqual(sorted(v.name for v in added), ['garrisoned_state', 'm1919a4_hmg_visible', 'm2hb_hmg_visible', 'tripod_hmg_setup'])
        for v in added:
            self.assertEqual((v.values, v.default), (bk[v.name.lower()].values, bk[v.name.lower()].default), v.name)
        steps = [t for t in self.transitions(self.copy) if self.inside(t)]
        lists = [c.data for c, _ in rc.walk([self.nodes(self.copy)[self.layer]] + steps) if c.cid == b'CNBP']
        lists += [c for _, c in self.events(self.copy)]
        names = {x.variable.lower() for data in lists for x in rc.read_conditions(data)}
        for model in {m for carried in self.tree['carried'] for m in carried['models']}:
            rgo = rc.read((build.DATA / (build.model_path(model) + '.rgo')).read_bytes())
            names |= {x.variable.lower() for s in rc.selectors(rgo) for x in s.conditions}
        actions = b''.join(self.actions(self.copy).values())
        names |= {v.name.lower() for v in theirs if rc.pack(v.name) in actions}
        self.assertLessEqual(names, {v.name.lower() for v in ours})
        self.assertIn('tripod_hmg_setup', names)

    def test_a_blitzkrieg_gunner_takes_its_layer_and_no_other(self):
        """With the M1919A4's or the M2HB's variable on, the layer takes the gunner (carrying while unarmed,
        the set-up node once set up) and neither the stock nor the held layer holds a node that plays; with a
        stock team weapon's or a held gun's on, the layer rests in its noweaspon node."""
        import relic_chunky as rc
        nodes = self.nodes(self.copy)
        holds = lambda path, values: rc.holds(rc.read_conditions(build.chunk(nodes[path].children, b'CNBP').data), values)
        guns = ['m1919a4_hmg_visible', 'm2hb_hmg_visible']
        others = [v.lower() for v in self.tree['team_variables']] + [g['variable'].lower() for g in self.config['guns']]
        base = {'locomotion': 'stand_stop', 'mood': 'calm', 'suppression': 'normal', 'heavymachinegun_ownership': 'owner',
                'heavymachinegun_attach': 'detached', **{v: 'off' for v in guns + others}}
        held_layer = self.tree['layer'].rsplit('|', 1)[0] + '|' + self.tree['held_layer']
        for gun in guns:
            for state in ('unarmed', 'ready', 'fire'):
                values = {**base, gun: 'on', 'heavymachinegun_state': state}
                with self.subTest(gun=gun, state=state):
                    self.assertTrue(holds(self.layer + '|-', values))
                    self.assertFalse(holds(self.layer + '|noweaspon', values))
                    self.assertEqual(holds(self.layer + '|-|mobile', values), state == 'unarmed')
                    self.assertEqual(holds(self.layer + '|-|setup', values) and holds(self.layer + '|-|setup|m1919', values), state != 'unarmed')
                    for other in (self.tree['layer'], held_layer):
                        self.assertFalse(holds(other + '|-', values), other)
                        self.assertFalse(holds(other + '|invisible', values), other)
        for other in others:
            values = {**base, other: 'on', 'heavymachinegun_state': 'unarmed'}
            with self.subTest(other=other):
                self.assertFalse(holds(self.layer + '|-', values))
                self.assertTrue(holds(self.layer + '|noweaspon', values))

    def test_the_carried_guns_are_listed_where_their_gunners_find_them(self):
        """Each list is its stock blueprint with the carried models added, which the mod holds: the slot
        weapon list every soldier names, as Blitzkrieg's commonmeshes.abp lists them (run 20261208T064858Z:
        no gun carried), and the M2HB crew's own animator, the stock US machine gun crew's, which names its
        own carried gun and not the slot weapon list, in Blitzkrieg too (run 20261208T075233Z: the M2HB's
        gunner carried nothing)."""
        lists = {c['blueprint']: [build.model_path(m) for m in c['models']] for c in self.tree['carried']}
        for carried in self.tree['carried']:
            blueprint = carried['blueprint']
            with self.subTest(blueprint=blueprint):
                stock = build.Archive(carried['archive']).read(blueprint).decode('latin-1')
                text = self.built['files'][blueprint].decode('latin-1')
                expected = [build.resolve(blueprint, e) for e in build.entries(stock)]
                at = expected.index(build.model_path(carried['after'])) + 1 if carried.get('after') else len(expected)
                expected[at:at] = lists[blueprint]
                self.assertEqual([build.resolve(blueprint, e) for e in build.entries(text)], expected)
                for model in lists[blueprint]:
                    for ext in ('.rgo', '.rgm'):
                        self.assertTrue((build.DATA / (model + ext)).is_file(), model + ext)
        common = 'art/models/races/common/commonmeshes.abp'
        theirs = {build.resolve(common, e) for e in build.entries(self.blitzkrieg(common).decode('latin-1'))}
        self.assertLessEqual(set(lists[common]), theirs)
        self.assertIn('art/models/weapons/american/small_arms/m2hb_hmg/m2hb_hmg_sync', lists['art/models/races/allies/soldiers/mg_gunner.abp'])


class SharedAnimationTests(unittest.TestCase):
    """An animation Blitzkrieg's layer plays under a name the stock tree has is taken as the stock tree has
    it only when it is the same animation: the same chunk, or references to the same bytes (Blitzkrieg's
    instant set-up names its own copy of the stock animation)."""

    def anim(self, model, name):
        import relic_chunky as rc
        xref = rc.Chunk(b'DATA', b'XREF', 1, b'', b'', rc.pack(model) + rc.pack(name))
        return rc.Chunk(b'FOLD', b'ANIM', 1, b'', b'Instant_Setup\x00', children=[xref])

    def test_references_to_the_same_bytes_are_the_same_animation(self):
        files = {('a', 'x'): b'one', ('b', 'x'): b'one', ('c', 'x'): b'two'}
        animation = lambda model, name: files.get((model, name))
        ours = self.anim('a', 'x')
        self.assertTrue(build.same_animation(ours, self.anim('a', 'x'), animation))
        self.assertTrue(build.same_animation(ours, self.anim('b', 'x'), animation))
        self.assertFalse(build.same_animation(ours, self.anim('c', 'x'), animation))
        self.assertFalse(build.same_animation(ours, self.anim('d', 'x'), animation))  # found nowhere


class TakenOffTests(unittest.TestCase):
    """The light machine guns' motion (config light_machine_guns): its conditions with the guns it leaves to
    the stock motion taken as never on."""

    def condition(self, name, value='on', any_of=False, negate=False):
        import relic_chunky as rc
        return rc.Condition(2, negate, name, value, any_of)

    def test_a_condition_that_holds_while_they_are_off_goes(self):
        c, off = self.condition, {'bren_visible', 'mg42_visible'}
        kept = build.taken_off([c('mg42_visible', 'off'), c('bren_visible', 'off'), c('mg34_visible', 'off')], off, 'test')
        self.assertEqual([str(x) for x in kept], ['mg34_visible == off'])
        self.assertEqual(build.taken_off([c('bren_visible', negate=True)], off, 'test'), [])  # != on

    def test_an_any_of_condition_that_needs_one_on_leaves_its_group(self):
        c, off = self.condition, {'bren_visible', 'mg42_visible'}
        kept = build.taken_off([c('lmg_state', 'invisible', negate=True), c('mg42_visible', any_of=True), c('mg34_visible', any_of=True)], off, 'test')
        self.assertEqual([(str(x), x.any_of) for x in kept], [('lmg_state != invisible', False), ('mg34_visible == on', True)])

    def test_a_list_that_needs_one_on_cannot_hold(self):
        c, off = self.condition, {'bren_visible', 'mg42_visible'}
        self.assertIsNone(build.taken_off([c('lmg_state', 'reload'), c('bren_visible')], off, 'test'))
        self.assertIsNone(build.taken_off([c('bren_visible', 'off', negate=True)], off, 'test'))  # != off
        self.assertIsNone(build.taken_off([c('bren_visible', any_of=True), c('mg42_visible', any_of=True), c('mg34_visible', 'off')], off, 'test'))

    def test_what_one_list_cannot_say_is_refused(self):
        c, off = self.condition, {'bren_visible'}
        with self.assertRaises(ValueError):  # an alternative that always holds: its whole group would hold
            build.taken_off([c('bren_visible', 'off', any_of=True), c('mg34_visible', any_of=True)], off, 'test')
        with self.assertRaises(ValueError):
            build.taken_off([c('bren_visible', 'maybe')], off, 'test')

    def test_the_motion_blueprint_lists_the_motion_once(self):
        blueprint = 'art/models/races/common/completemotiontree.abp'
        stock = 'model =\r\n{\r\n\t"Weapons\\\\RIFLE",\r\n}\r\n'
        text = build.with_motion(stock, blueprint, '..\\Weapons\\LIGHT_MACHINEGUNS')
        self.assertEqual([build.resolve(blueprint, e) for e in build.entries(text)],
                         ['art/models/races/common/weapons/rifle', 'art/models/weapons/light_machineguns'])
        self.assertEqual(build.with_motion(text, blueprint, '..\\Weapons\\LIGHT_MACHINEGUNS'), text)


def blitzkrieg_installed() -> bool:
    import json
    spec = json.loads(build.CONFIG.read_text(encoding='utf-8')).get('light_machine_guns')
    return bool(spec) and all((build.GAME / path).is_file() for path in spec['archives'])


@unittest.skipUnless(blitzkrieg_installed(), "Blitzkrieg's archives not installed")
class LightMachineGunMotionTests(unittest.TestCase):
    """Blitzkrieg's light machine guns' motion as the build writes it: its tree moves only a soldier holding
    one of its guns (the Bren and the stock MG42 stay with the stock motion), it shows no mesh, and its
    mesh, animation and simbox files are Blitzkrieg's own."""

    @classmethod
    def setUpClass(cls):
        import json
        import relic_chunky as rc
        cls.config = json.loads(build.CONFIG.read_text(encoding='utf-8'))
        cls.spec = cls.config['light_machine_guns']
        cls.built = build.light_machine_gun_motion(cls.config, {})
        cls.base = cls.built['base']
        cls.rgo = rc.read(cls.built['files'][cls.base + '.rgo'])

    def lists(self):
        import relic_chunky as rc
        return [(parent, rc.read_conditions(c.data)) for c, parent in rc.walk(self.rgo.chunks) if c.cid == b'CNBP']

    def test_no_condition_names_a_gun_taken_off(self):
        off = {v.lower() for v in self.spec['taken_off']}
        for parent, conditions in self.lists():
            with self.subTest(parent=parent.label):
                self.assertFalse({c.variable.lower() for c in conditions} & off)

    def test_the_weapon_node_answers_its_guns_and_the_no_weapon_node_their_absence(self):
        guns = {v.lower() for v in self.spec['variables']}
        nodes = [(p.label, cs) for p, cs in self.lists() if p.cid == b'NODE' and any(c.variable.lower().endswith('_visible') for c in cs)]
        weapon = [cs for label, cs in nodes if any(c.any_of for c in cs)]
        none = [cs for label, cs in nodes if label == 'noweapon']
        self.assertEqual(len(weapon), 1)
        self.assertEqual({c.variable.lower() for c in weapon[0] if c.any_of}, guns)
        self.assertEqual(len(none), 1)
        self.assertEqual({(c.variable.lower(), str(c.value).lower()) for c in none[0]}, {(g, 'off') for g in guns})

    def test_it_shows_no_mesh_and_keeps_blitzkriegs_files(self):
        import relic_chunky as rc
        self.assertEqual(rc.selectors(self.rgo), [])
        archives = [build.Archive(path) for path in self.spec['archives']]
        for ext in ('.rgm', '.rga', '.sua'):
            with self.subTest(ext=ext):
                stock = next(a.read(self.base + ext) for a in archives if a.read(self.base + ext) is not None)
                self.assertEqual(self.built['files'][self.base + ext], stock)

    def test_every_transition_names_nodes_of_the_tree(self):
        import relic_chunky as rc
        root = next(c for c in build.chunk(self.rgo.chunks, b'MTRE').children if c.cid == b'NODE')
        nodes = build.node_paths(root)
        steps = [rc.read_transition(c.data) for c, parent in rc.walk(self.rgo.chunks) if c.cid == b'DATA' and parent is not None and parent.cid == b'TRNS']
        self.assertTrue(steps)
        for step in steps:
            self.assertIn(step.source, nodes)
            self.assertIn(step.target, nodes)

    def test_no_other_motion_object_has_its_layers(self):
        """Of two objects of one soldier with a layer of one name only the later one's plays: under the stock
        MG42's layer name, the copy's no-weapon node left a soldier holding the Bren or the MG42 unposed."""
        import relic_chunky as rc

        def layers(data):
            root = next(c for c in build.chunk(rc.read(data).chunks, b'MTRE').children if c.cid == b'NODE')
            return {path for path in build.node_paths(root) if path.count('|') == 1}

        blueprint = 'art/models/races/common/completemotiontree.abp'
        own = layers(self.built['files'][self.base + '.rgo'])
        self.assertTrue(own)
        text = (build.DATA / blueprint).read_text(encoding='latin-1')
        archive = build.Archive('WW2/Archives/WW2ArtHigh.sga')
        seen = 0
        for path in {build.resolve(blueprint, entry) for entry in build.entries(text)} - {self.base}:
            file = build.DATA / (path + '.rgo')
            data = file.read_bytes() if file.is_file() else archive.read(path + '.rgo')
            if data is None or b'MTRE' not in data:
                continue
            seen += 1
            with self.subTest(model=path):
                self.assertFalse(own & layers(data))
        self.assertGreater(seen, 10)

    def test_its_gun_variables_are_the_two_lists(self):
        import relic_chunky as rc
        _, variables, _ = rc.read_variables(build.chunk(self.rgo.chunks, b'DTBP').data)
        guns = {v.name.lower() for v in variables if v.name.lower().endswith('_visible')}
        self.assertEqual(guns, {v.lower() for v in self.spec['variables'] + self.spec['taken_off']})


if __name__ == '__main__':
    unittest.main()
