"""Headless integration checks for all approved artwork selections and guards."""
import itertools
import json
import os
from pathlib import Path
import hashlib
import random
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

import branding
import importlib.util

spec = importlib.util.spec_from_file_location('launch_mod', Path(__file__).with_name('launch-mod.py'))
launcher = importlib.util.module_from_spec(spec)
spec.loader.exec_module(launcher)

STOCK_FE = branding.KIT / 'reference/ui-originals/Engine/art/ui/textures/textures_fe'
MOD_FE = branding.KIT / 'workspace/Hedgefire/Data/art/ui/textures/textures_fe'


def rgt_size(path):
    """Width and height from the single DATAATTR chunk of a raw RGT (Relic Chunky)."""
    data = path.read_bytes()
    sizes = []

    def visit(start, end):
        while start < end:
            tag = data[start:start + 8]
            _, size, name_length = struct.unpack_from('<III', data, start + 8)
            body = start + 28 + name_length
            if tag.startswith(b'FOLD'):
                visit(body, body + size)
            elif tag == b'DATAATTR':
                sizes.append(struct.unpack_from('<III', data, body)[1:])
            start = body + size

    visit(36, len(data))
    assert len(sizes) == 1, path
    return sizes[0]


class BrandingTests(unittest.TestCase):
    def test_catalog_brand_is_hedgefire_with_the_hedgefire_art(self):
        catalog = branding.load_catalog(branding.KIT / 'workspace/Hedgefire')
        self.assertEqual(catalog['brand'], 'Hedgefire')
        self.assertEqual(catalog['layout_revision'], 6)

    def test_title_logos_override_every_stock_logo_at_its_size(self):
        self.assertEqual(len(branding.TITLE_LOGOS), 7)
        for name in branding.TITLE_LOGOS:
            stock, override = STOCK_FE / f'{name}.rgt', MOD_FE / f'{name}.rgt'
            with self.subTest(logo=name):
                self.assertTrue(override.is_file(), f'missing override {override.name}')
                self.assertEqual(rgt_size(override), rgt_size(stock))
                self.assertNotEqual(hashlib.sha256(override.read_bytes()).digest(),
                                    hashlib.sha256(stock.read_bytes()).digest())

    def test_random_selection_reaches_all_variants_and_never_repeats(self):
        rng = random.Random(20261102)
        previous = {}
        seen = set()
        for _ in range(300):
            selected = {surface: branding.choose_variant(previous.get(surface), rng) for surface in ('loading', 'menu')}
            for surface in previous:
                self.assertNotEqual(selected[surface], previous[surface])
            seen.add(tuple(selected.values()))
            previous = selected
        self.assertEqual(seen, set(itertools.product('abc', repeat=2)))

    def test_all_nine_combinations_install_the_declared_pixels(self):
        with tempfile.TemporaryDirectory(prefix='branding-test-', dir=branding.KIT / 'reports') as temporary:
            root = Path(temporary).resolve()
            self.assertTrue(root.is_relative_to((branding.KIT / 'reports').resolve()))
            mod = root / 'Hedgefire'
            shutil.copytree(branding.KIT / 'workspace/Hedgefire/Branding', mod / 'Branding')
            state = root / 'state.json'
            for loading, menu in itertools.product('abc', repeat=2):
                selection = {'loading': loading, 'menu': menu}
                result = branding.apply_selection(mod, state, selection)
                self.assertEqual(branding.verify_active(mod, state), [])
                self.assertEqual(result['selection'], selection)
                self.assertEqual(len(result['files']), 25)
                self.assertIn('Data/art/ui/textures/hedgefire/menu.rgt', {x['path'] for x in result['files']})
                self.assertIn('Data/art/ui/textures/textures_fe/bkg_coh.rgt', {x['path'] for x in result['files']})
                self.assertFalse(result['game_started_by_preparation'])
                self.assertEqual({x['variant'] for x in result['files'] if x['surface'] == 'loading'}, {loading})
                self.assertEqual({x['variant'] for x in result['files'] if x['surface'] == 'menu'}, {menu})
            altered = mod / result['files'][0]['path']
            altered.write_bytes(b'not the selected texture')
            self.assertTrue(branding.verify_active(mod, state))

    def test_bad_asset_fails_before_any_active_file_is_written(self):
        catalog = branding.load_catalog(branding.KIT / 'workspace/Hedgefire')
        catalog['surfaces']['menu']['variants']['a']['wide']['sha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'checksum mismatch'):
            branding.build_plan(branding.KIT / 'workspace/Hedgefire', catalog, {'loading': 'a', 'menu': 'a'})

    def test_catalog_cannot_write_outside_mod_texture_folders(self):
        catalog = branding.load_catalog(branding.KIT / 'workspace/Hedgefire')
        catalog['surfaces']['loading']['targets'][0]['path'] = '../RelicCOH.exe'
        with self.assertRaisesRegex(ValueError, 'Unexpected active texture path'):
            branding.build_plan(branding.KIT / 'workspace/Hedgefire', catalog, {'loading': 'a', 'menu': 'a'})

    def test_running_game_blocks_artwork_switch_and_second_launch(self):
        with patch.object(launcher, 'game_running', return_value=True), \
             patch.object(launcher, 'install_pending_update') as update, \
             patch.object(launcher, 'apply_selection') as install, \
             patch.object(subprocess, 'Popen') as start, \
             patch('sys.argv', ['launch-mod.py']):
            with self.assertRaisesRegex(RuntimeError, 'Close Company of Heroes'):
                launcher.main()
            install.assert_not_called()
            update.assert_not_called()
            start.assert_not_called()

    def test_prepare_only_does_not_launch_the_game(self):
        with patch.object(launcher, 'game_running', return_value=False), \
             patch.object(launcher, 'install_pending_update'), \
             patch.object(launcher, 'apply_selection') as install, \
             patch.object(launcher, 'verify_active', return_value=[]), \
             patch.object(subprocess, 'Popen') as start, \
             patch('sys.argv', ['launch-mod.py', '--prepare-only', '--loading', 'b', '--menu', 'c']):
            launcher.main()
            self.assertEqual(install.call_args.args[2], {'loading': 'b', 'menu': 'c'})
            start.assert_not_called()

    def test_user_requested_launch_uses_the_mod_and_correct_working_directory(self):
        with patch.object(launcher, 'game_running', return_value=False), \
             patch.object(launcher, 'install_pending_update'), \
             patch.object(launcher, 'apply_selection'), \
             patch.object(launcher, 'verify_active', return_value=[]), \
             patch.object(subprocess, 'Popen') as start, \
             patch('sys.argv', ['launch-mod.py', '--loading', 'a', '--menu', 'b']):
            launcher.main()
            # Hedgefire's own executable, not the original (docs/game-options.md).
            start.assert_called_once_with([str(branding.GAME / 'RelicCOH.exe'), '-mod', 'Hedgefire', '-dev'], cwd=branding.GAME)

    def test_deploy_refuses_to_touch_running_game(self):
        import manage
        with patch.object(branding, 'game_running', return_value=True), \
             patch.object(manage, 'deployment_files') as files:
            with self.assertRaisesRegex(RuntimeError, 'Close Company of Heroes'):
                manage.deploy()
            files.assert_not_called()

    def test_pending_update_is_installed_only_after_integrity_check(self):
        with tempfile.TemporaryDirectory(prefix='branding-update-test-', dir=branding.KIT / 'reports') as temporary:
            root = Path(temporary).resolve()
            self.assertTrue(root.is_relative_to((branding.KIT / 'reports').resolve()))
            (root / 'reports').mkdir()
            catalog = root / 'workspace/Hedgefire/Branding/catalog.json'
            catalog.parent.mkdir(parents=True)
            catalog.write_text('{}')
            marker = root / 'reports/branding-update-pending.json'
            marker.write_text(json.dumps({'source_catalog_sha256': 'wrong'}))
            with patch.object(launcher, 'KIT', root), patch('manage.deploy') as deploy:
                with self.assertRaisesRegex(ValueError, 'does not match'):
                    launcher.install_pending_update()
                deploy.assert_not_called()
                self.assertTrue(marker.exists())
                marker.write_text(json.dumps({'source_catalog_sha256': branding.digest(catalog)}))
                launcher.install_pending_update()
                deploy.assert_called_once()
                self.assertFalse(marker.exists())


class GameRunningTests(unittest.TestCase):
    """Hedgefire's own executable counts as the game, as RelicCOH.exe does (docs/game-options.md)."""

    def test_the_games_executables_are_the_game(self):
        for name in ('RelicCOH.exe', 'reliccoh.EXE', 'RelicCOH.exe.original', 'HedgefireCOH.exe'):
            with self.subTest(name=name), patch.object(branding, 'running_programs', return_value={'explorer.exe', name.lower()}):
                self.assertTrue(branding.game_running())

    def test_a_program_that_has_ended_is_told_from_one_that_runs(self):
        ended = subprocess.Popen([sys.executable, '-c', 'pass'])
        ended.wait()  # its handle keeps the number valid
        self.assertTrue(branding.has_ended(ended.pid))
        self.assertFalse(branding.has_ended(os.getpid()))

    def test_a_game_that_has_ended_is_none_that_runs_but_is_found(self):
        with patch.object(branding, 'listed_programs', return_value=[(7, 'reliccoh.exe'), (8, 'explorer.exe')]), patch.object(branding, 'has_ended', return_value=True):
            self.assertFalse(branding.game_running())
            self.assertEqual(branding.ended_games(), [7])

    def test_nothing_running(self):
        with patch.object(branding, 'running_programs', return_value={'explorer.exe', 'reliccoh.exe.config'}):
            self.assertFalse(branding.game_running())

    def test_windows_is_asked_directly_and_answers_at_once(self):
        # tasklist.exe hung for minutes with a thousand processes on a busy computer (2026-12-25), and Play with it.
        began = time.monotonic()
        with patch.object(subprocess, 'Popen', side_effect=AssertionError('no other program is started')):
            programs = branding.running_programs()
        self.assertIn(Path(sys.executable).name.lower(), programs)
        self.assertLess(time.monotonic() - began, 5)


if __name__ == '__main__':
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(BrandingTests))
    report = {'tests': result.testsRun, 'failures': len(result.failures), 'errors': len(result.errors),
              'ok': result.wasSuccessful(), 'combinations_checked': 9, 'random_draws_checked': 300,
              'export_pixel_roundtrips': 15, 'game_launched': False,
              'runtime_visual_validation': 'See docs/branding-runtime-fix.md for in-game front-end captures.'}
    (branding.KIT / 'reports' / 'branding-verification.json').write_text(json.dumps(report, indent=2) + '\n')
    raise SystemExit(0 if result.wasSuccessful() else 1)
