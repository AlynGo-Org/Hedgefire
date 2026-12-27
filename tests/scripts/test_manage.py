"""Headless checks for manage.py deployment into a temporary game folder."""
import configparser
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import kit  # noqa: F401  (puts scripts/ on the path)
import branding
import manage


class IdentityCheckWiringTests(unittest.TestCase):
    """manage.py check reports forbidden identifiers found in tracked files and the deployed mod."""

    def test_findings_become_problems_named_by_term_index(self):
        with tempfile.TemporaryDirectory(prefix='manage-identity-test-') as folder:
            terms, tracked, deployed = Path(folder) / 'terms.txt', Path(folder) / 'tracked.md', Path(folder) / 'deployed.txt'
            terms.write_text('# a word of the first file\nSecret Name\n', encoding='utf-8')
            tracked.write_text('written by secret name', encoding='utf-8')
            deployed.write_text('clean', encoding='utf-8')
            problems = manage.identity_problems(terms, files=((Path(folder), [tracked]), (Path(folder), [deployed])))
        self.assertTrue(problems)
        self.assertTrue(all(problem.startswith('Forbidden identifier') and 'term#1' in problem for problem in problems))

    def test_a_missing_terms_file_is_a_problem_not_a_pass(self):
        problems = manage.identity_problems(Path(tempfile.gettempdir()) / 'no-such-identity-terms.txt')
        self.assertEqual(len(problems), 1)
        self.assertIn('Identity check not possible', problems[0])


class SpeechTests(unittest.TestCase):
    """The module has to name the stock game's list of voices, or every match is mute."""

    @staticmethod
    def module(cache):
        parsed = configparser.ConfigParser()
        parsed.read_string(f'[global]\nName = X\nSpeechManagerCache = {cache}\n')
        return parsed

    def test_the_stock_list_passes_and_one_of_our_own_name_does_not(self):
        stock = self.module('SpeechManagerCoH.cache')
        self.assertEqual(manage.speech_problems(self.module('SpeechManagerCoH.cache'), stock), [])
        self.assertIn('no soldier would speak', manage.speech_problems(self.module('SpeechManagerHedgefire.cache'), stock)[0])


class LanguageTests(unittest.TestCase):
    def test_every_language_has_the_mods_texts_first(self):
        module = manage.parse_module(manage.SOURCE / manage.MODULES[0])
        self.assertGreaterEqual(sum(1 for section in module.sections() if section.startswith('locale:')), 12)
        self.assertEqual(manage.language_problems(module), [])
        module['locale:german']['folder.01'] = 'CoH\\Locale\\German'
        self.assertEqual(manage.language_problems(module), ["The mod's texts are not the first of [locale:german]."])


class LineEndTests(unittest.TestCase):
    def test_a_module_file_with_other_line_ends_is_a_problem(self):
        self.assertEqual(manage.line_end_problems('X.module', b'[global]\r\nName = X\r\n'), [])
        self.assertIn('would not start', manage.line_end_problems('X.module', b'[global]\nName = X\r\n')[0])


class OriginalFileTests(unittest.TestCase):
    """manage.py check guards the original game files; RelicCOH.exe may be Hedgefire's build
    as long as the untouched file is kept beside it as RelicCOH.exe.original (AGENTS.md)."""

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='manage-originals-test-')
        self.game = Path(self.temporary.name)
        self.baseline = []
        for name in ('RelicCOH.exe', 'WorldBuilder.exe'):
            (self.game / name).write_bytes(b'original ' + name.encode())
            self.baseline.append({'path': name, 'sha256': manage.sha256(self.game / name)})

    def tearDown(self):
        self.temporary.cleanup()

    def patch_file(self, name, keep_original=True):
        path = self.game / name
        if keep_original:
            (self.game / f'{name}.original').write_bytes(path.read_bytes())
        path.write_bytes(b'patched ' + name.encode())

    def test_untouched_files_pass(self):
        self.assertEqual(manage.original_file_problems(self.game, self.baseline), [])

    def test_a_patched_executable_passes_when_the_original_is_kept_beside_it(self):
        self.patch_file('RelicCOH.exe')
        self.assertEqual(manage.original_file_problems(self.game, self.baseline), [])

    def test_a_patched_executable_without_the_original_is_reported(self):
        self.patch_file('RelicCOH.exe', keep_original=False)
        self.assertEqual(manage.original_file_problems(self.game, self.baseline), ['Original file changed: RelicCOH.exe'])

    def test_a_kept_copy_that_is_not_the_original_is_reported(self):
        self.patch_file('RelicCOH.exe')
        (self.game / 'RelicCOH.exe.original').write_bytes(b'something else')
        self.assertEqual(manage.original_file_problems(self.game, self.baseline), ['Original file changed: RelicCOH.exe'])

    def test_other_original_files_may_not_be_patched_even_with_a_kept_copy(self):
        self.patch_file('WorldBuilder.exe')
        self.assertEqual(manage.original_file_problems(self.game, self.baseline), ['Original file changed: WorldBuilder.exe'])

    def test_a_missing_original_file_is_reported(self):
        (self.game / 'WorldBuilder.exe').unlink()
        self.assertEqual(manage.original_file_problems(self.game, self.baseline), ['Original file changed: WorldBuilder.exe'])

    def test_a_missing_executable_is_reported_even_with_the_original_kept(self):
        self.patch_file('RelicCOH.exe')
        (self.game / 'RelicCOH.exe').unlink()
        self.assertEqual(manage.original_file_problems(self.game, self.baseline), ['Original file changed: RelicCOH.exe'])


class DeployRetirementTests(unittest.TestCase):
    """A file that an earlier deployment installed and the source no longer has is moved to the backup."""

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='manage-test-')
        root = Path(self.temporary.name)
        self.kit, self.game = root / 'game' / 'Hedgefire' / 'Source', root / 'game'
        self.source = self.kit / 'mod'
        for name in manage.MODULES:
            self.write(self.source / name, f'[global]\nname = {name}\n')
        self.write(self.source / manage.EXECUTABLE, 'the built executable')
        self.write(self.source / manage.NAME / 'DataAttrib/attrib/kept.rgd', 'kept')
        self.write(self.game / manage.NAME / 'DataAttrib/attrib/kept.rgd', 'kept')
        self.retired = self.game / manage.NAME / 'DataAttrib/attrib/retired.rgd'
        self.write(self.retired, 'retired')
        self.foreign = self.game / manage.NAME / 'Data/art/active.rgt'
        self.write(self.foreign, 'written by the launcher, never deployed')
        files = [{'path': f'{manage.NAME}/DataAttrib/attrib/{name}.rgd', 'sha256': manage.sha256(self.game / manage.NAME / f'DataAttrib/attrib/{name}.rgd')}
                 for name in ('kept', 'retired')]
        self.write(self.kit / 'reports/deployment.json', json.dumps({'files': files}))
        # The game's own executable: its untouched original kept beside it, as deploy requires.
        self.write(self.game / 'RelicCOH.exe.original', 'the stock executable')
        self.write(self.kit / 'reports/original-baseline.json',
                   json.dumps([{'path': 'RelicCOH.exe', 'sha256': manage.sha256(self.game / 'RelicCOH.exe.original')}]))
        self.patches = [patch.object(manage, 'KIT', self.kit), patch.object(manage, 'GAME', self.game),
                        patch.object(manage, 'SOURCE', self.source), patch.object(manage, 'BACKUPS', self.kit / 'backups'), patch.object(manage, 'PATCHES', ()), patch.object(branding, 'game_running', return_value=False)]
        for item in self.patches:
            item.start()

    def tearDown(self):
        for item in self.patches:
            item.stop()
        self.temporary.cleanup()

    @staticmethod
    def write(path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')

    def backups(self):
        return list((self.kit / 'backups').glob(f'before-deploy-*/{manage.NAME}/DataAttrib/attrib/retired.rgd'))

    def test_retired_file_moves_to_backup(self):
        manage.deploy()
        self.assertFalse(self.retired.exists())
        self.assertEqual([path.read_text(encoding='utf-8') for path in self.backups()], ['retired'])
        manifest = json.loads((self.kit / 'reports/deployment.json').read_text(encoding='utf-8'))
        self.assertEqual(manifest['retired'], [f'{manage.NAME}/DataAttrib/attrib/retired.rgd'])
        self.assertNotIn(f'{manage.NAME}/DataAttrib/attrib/retired.rgd', [item['path'] for item in manifest['files']])

    def test_folders_emptied_by_retiring_are_removed(self):
        nested = self.game / manage.NAME / 'DataAttrib/attrib/ebps/environment/house/house.rgd'
        self.write(nested, 'house')
        manifest = json.loads((self.kit / 'reports/deployment.json').read_text(encoding='utf-8'))
        manifest['files'].append({'path': f'{manage.NAME}/DataAttrib/attrib/ebps/environment/house/house.rgd', 'sha256': manage.sha256(nested)})
        self.write(self.kit / 'reports/deployment.json', json.dumps(manifest))
        manage.deploy()
        self.assertFalse((self.game / manage.NAME / 'DataAttrib/attrib/ebps').exists())
        self.assertTrue((self.game / manage.NAME / 'DataAttrib/attrib/kept.rgd').exists())

    def test_files_the_deployment_never_installed_are_left_alone(self):
        manage.deploy()
        self.assertTrue(self.foreign.exists())
        self.assertTrue((self.game / manage.NAME / 'DataAttrib/attrib/kept.rgd').exists())

    def test_a_changed_file_is_backed_up_and_replaced_and_an_unchanged_one_is_not_written(self):
        old, new = self.game / manage.NAME / 'Data/changed.rgd', self.source / manage.NAME / 'Data/changed.rgd'
        kept = self.game / manage.NAME / 'DataAttrib/attrib/kept.rgd'
        self.write(old, 'old')
        self.write(new, 'new')
        written = kept.stat().st_mtime_ns
        manage.deploy()
        self.assertEqual(old.read_text(encoding='utf-8'), 'new')
        self.assertEqual([path.read_text(encoding='utf-8') for path in (self.kit / 'backups').glob(f'before-deploy-*/{manage.NAME}/Data/changed.rgd')], ['old'])
        self.assertEqual(kept.stat().st_mtime_ns, written)
        recorded = {item['path']: item['sha256'] for item in json.loads((self.kit / 'reports/deployment.json').read_text(encoding='utf-8'))['files']}
        self.assertEqual(recorded, {target.relative_to(self.game).as_posix(): manage.sha256(target) for _, target in manage.deployment_files()})

    def test_a_changed_retired_file_is_refused(self):
        self.write(self.retired, 'edited in the deployed folder after deployment')
        with self.assertRaisesRegex(RuntimeError, 'changed since it was deployed'):
            manage.deploy()
        self.assertTrue(self.retired.exists())

    def test_the_executable_deploys_beside_the_modules(self):
        manage.deploy()
        self.assertEqual((self.game / manage.EXECUTABLE).read_text(encoding='utf-8'), 'the built executable')
        manifest = json.loads((self.kit / 'reports/deployment.json').read_text(encoding='utf-8'))
        self.assertIn(manage.EXECUTABLE, [item['path'] for item in manifest['files']])

    def test_deploy_refuses_a_workspace_without_the_executable(self):
        (self.source / manage.EXECUTABLE).unlink()
        with self.assertRaises(FileNotFoundError):
            manage.deploy()
        self.assertFalse((self.game / manage.EXECUTABLE).exists())


class ProgramTests(unittest.TestCase):
    """The game's two programs are made from the game's own files by the patches, and only where they are not there or not right."""

    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='manage-program-test-')
        self.addCleanup(temporary.cleanup)
        self.game, self.source = Path(temporary.name) / 'game', Path(temporary.name) / 'mod'
        data = manage.KIT / 'tests' / 'data' / 'patches'
        self.result = (data / 'result.bin').read_bytes()
        for path, name in ((self.source / 'patches/Game.json', 'patch.json'), (self.game / 'Game.exe.original', 'stock.bin'), (self.game / 'Game.exe', 'result.bin')):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes((data / name).read_bytes())
        for item in (patch.object(manage, 'GAME', self.game), patch.object(manage, 'SOURCE', self.source), patch.object(manage, 'PATCHES', ('patches/Game.json',))):
            item.start()
            self.addCleanup(item.stop)

    def test_a_missing_program_is_reported_made_from_the_kept_file_and_then_left(self):
        self.assertEqual(manage.program_problems(), ['mod/Game.exe is not what mod/patches/Game.json gives (scripts/manage.py deploy makes it)'])
        self.assertEqual(manage.make_programs(), ['Game.exe'])
        self.assertEqual((self.source / 'Game.exe').read_bytes(), self.result)
        self.assertEqual((manage.program_problems(), manage.make_programs()), ([], []))

    def test_one_that_is_not_right_is_made_anew(self):
        (self.source / 'Game.exe').write_bytes(b'an older build')
        self.assertEqual(manage.make_programs(), ['Game.exe'])
        self.assertEqual((self.source / 'Game.exe').read_bytes(), self.result)

    def test_without_a_kept_file_the_games_own_is_taken(self):
        (self.game / 'Game.exe.original').replace(self.game / 'Game.exe')
        self.assertEqual(manage.make_programs(), ['Game.exe'])

    def test_baseline_guards_the_stock_executable(self):
        baseline = json.loads((manage.KIT / 'reports' / 'original-baseline.json').read_text(encoding='utf-8'))
        stock = json.loads((manage.KIT / 'config' / 'executable-patch.json').read_text(encoding='utf-8'))['stock']
        self.assertEqual([item['sha256'] for item in baseline if item['path'] == 'RelicCOH.exe'], [stock['sha256']])


class NetLibraryTests(unittest.TestCase):
    """The link layer in the mod is the one scripts/build-net-dll.py made from the sources as they are now
    (docs/rustdesk-play.md, 'Building it'); the check needs no compiler."""

    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='manage-net-test-')
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)
        self.library, self.report, self.sources = self.folder / 'HedgefireNet.dll', self.folder / 'net-dll.json', self.folder / 'net'
        self.library.write_bytes(b'built')
        self.sources.mkdir()
        (self.sources / 'link.c').write_bytes(b'int a;\nint b;\n')
        self.report.write_text(json.dumps({'sha256': manage.sha256(self.library), 'sources': manage.source_hashes(self.sources)}), encoding='utf-8')

    def problems(self):
        return manage.net_library_problems(self.library, self.report, self.sources)

    def test_the_built_library_passes_with_either_line_ending(self):
        self.assertEqual(self.problems(), [])
        (self.sources / 'link.c').write_bytes(b'int a;\r\nint b;\r\n')
        self.assertEqual(self.problems(), [])

    def test_a_library_that_is_not_the_build_is_reported(self):
        self.library.write_bytes(b'another')
        self.assertEqual(self.problems(), ['HedgefireNet.dll is not the build of scripts/build-net-dll.py (run --write)'])

    def test_sources_changed_since_the_build_are_reported(self):
        (self.sources / 'link.c').write_bytes(b'int a;\n')
        (self.sources / 'new.h').write_bytes(b'int c;\n')
        self.assertEqual(self.problems(), ['net/ changed since HedgefireNet.dll was built: link.c, new.h (run scripts/build-net-dll.py --write)'])

    def test_a_missing_library_or_report_is_reported(self):
        self.report.unlink()
        self.assertEqual(self.problems(), ['No build report for HedgefireNet.dll'])
        self.library.unlink()
        self.assertEqual(self.problems(), ['Missing HedgefireNet.dll in the workspace'])


class FormerRootFileTests(DeployRetirementTests):
    """Hedgefire's separate executable, deployed into the game root before its patch moved into
    RelicCOH.exe, is retired like any other file the source no longer has; other root files are not."""

    def test_the_former_executable_is_retired(self):
        former = self.game / 'HedgefireCOH.exe'
        self.write(former, 'the separate executable')
        manifest = json.loads((self.kit / 'reports/deployment.json').read_text(encoding='utf-8'))
        manifest['files'].append({'path': 'HedgefireCOH.exe', 'sha256': manage.sha256(former)})
        (self.kit / 'reports/deployment.json').write_text(json.dumps(manifest), encoding='utf-8')
        manage.deploy()
        self.assertFalse(former.exists())

    def test_another_root_file_is_still_refused(self):
        other = self.game / 'Other.exe'
        self.write(other, 'not a Hedgefire file')
        manifest = json.loads((self.kit / 'reports/deployment.json').read_text(encoding='utf-8'))
        manifest['files'].append({'path': 'Other.exe', 'sha256': manage.sha256(other)})
        (self.kit / 'reports/deployment.json').write_text(json.dumps(manifest), encoding='utf-8')
        with self.assertRaises(RuntimeError):
            manage.deploy()
        self.assertTrue(other.exists())


class OriginalExecutableTests(unittest.TestCase):
    """Hedgefire's executable patch goes into the game's own RelicCOH.exe (owner, 2026-12-07); deploy
    replaces it only while the untouched original is kept beside it as RelicCOH.exe.original."""

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='manage-original-test-')
        self.game = Path(self.temporary.name)
        self.stock = b'stock executable'
        self.baseline = [{'path': 'RelicCOH.exe', 'sha256': hashlib.sha256(self.stock).hexdigest()}]
        self.target = self.game / 'RelicCOH.exe'
        self.kept = self.game / 'RelicCOH.exe.original'

    def tearDown(self):
        self.temporary.cleanup()

    def test_a_kept_stock_original_lets_deploy_replace_the_executable(self):
        self.target.write_bytes(b'patched by an earlier tool')
        self.kept.write_bytes(self.stock)
        manage.keep_original_executable(self.game, self.baseline)
        self.assertEqual(self.kept.read_bytes(), self.stock)

    def test_a_stock_executable_is_kept_before_it_is_replaced(self):
        self.target.write_bytes(self.stock)
        manage.keep_original_executable(self.game, self.baseline)
        self.assertEqual(self.kept.read_bytes(), self.stock)

    def test_a_kept_file_that_is_not_the_stock_one_is_refused(self):
        self.target.write_bytes(self.stock)
        self.kept.write_bytes(b'something else')
        with self.assertRaises(RuntimeError):
            manage.keep_original_executable(self.game, self.baseline)
        self.assertEqual(self.kept.read_bytes(), b'something else')

    def test_no_untouched_original_anywhere_is_refused(self):
        self.target.write_bytes(b'patched by an earlier tool')
        with self.assertRaises(RuntimeError):
            manage.keep_original_executable(self.game, self.baseline)
        self.assertFalse(self.kept.exists())

    def test_the_executable_deploy_writes_is_the_games_own(self):
        self.assertEqual(manage.EXECUTABLE, 'RelicCOH.exe')
        self.assertIn('RelicCOH.exe', manage.ROOT_FILES)


class EngineModuleBaselineTests(unittest.TestCase):
    """Hedgefire runs on its own copy of the engine module (docs/base-reinforcement.md); the stock
    WW2Mod.dll it is built from must stay untouched, so manage.py check guards it."""

    def test_baseline_guards_the_stock_engine_module(self):
        baseline = json.loads((manage.KIT / 'reports' / 'original-baseline.json').read_text(encoding='utf-8'))
        stock = json.loads((manage.KIT / 'config' / 'engine-patch.json').read_text(encoding='utf-8'))['stock']
        entries = [item for item in baseline if item['path'] == stock['file']]
        self.assertEqual([item['sha256'] for item in entries], [stock['sha256']])


if __name__ == '__main__':
    unittest.main()
