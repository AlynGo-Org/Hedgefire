"""Tests for release.py (standard library only; every external command is faked)."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from kit import SCRIPTS

SPEC = importlib.util.spec_from_file_location('release', SCRIPTS.joinpath('release.py'))
release = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = release
SPEC.loader.exec_module(release)


class FakeRunner:
    """Records commands; answers git, the identity check, manage.py check and gh like a healthy kit."""

    def __init__(self, status='', branch='main', identity=0, manage_ok=True):
        self.commands = []
        self.environments = []
        self.answers = {'status': status, 'branch': branch, 'identity': identity, 'manage_ok': manage_ok}

    def __call__(self, command, cwd=None, env=None):
        self.commands.append([str(part) for part in command])
        self.environments.append(env)
        text = ' '.join(self.commands[-1])
        if 'status --porcelain' in text:
            return subprocess.CompletedProcess(command, 0, self.answers['status'], '')
        if 'rev-parse --abbrev-ref HEAD' in text:
            return subprocess.CompletedProcess(command, 0, self.answers['branch'] + '\n', '')
        if 'check-identity.py' in text:
            return subprocess.CompletedProcess(command, self.answers['identity'], 'clean\n' if not self.answers['identity'] else 'content x term#1\n', '')
        if 'manage.py check' in text:
            return subprocess.CompletedProcess(command, 0, json.dumps({'ok': self.answers['manage_ok'], 'problems': []}), '')
        if 'auth token' in text:
            return subprocess.CompletedProcess(command, 0, 'gho_made_up_token\n', '')
        return subprocess.CompletedProcess(command, 0, '', '')

    def ran(self, *words):
        """Commands holding every word as an argument (a script also matches by its file name)."""
        def has(command, word):
            return any(part == word or Path(part).name == word for part in command)
        return [command for command in self.commands if all(has(command, word) for word in words)]


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='release-test-')
        self.root = Path(self.temporary.name).resolve()
        self.workspace = self.root / 'workspace'
        for name in release.MODULES:
            self.write(self.workspace / name, '[global]\n')
        self.write(self.workspace / 'RelicCOH.exe', 'the whole program with our changes')
        patch_file = self.workspace / 'patches' / 'RelicCOH.json'
        self.write(patch_file, json.dumps({'format': 1, 'target': 'RelicCOH.exe', 'base': 'RelicCOH.exe'}))
        self.write(self.workspace / 'patches' / 'HedgefireMod.json', json.dumps({'format': 1, 'target': 'Hedgefire/HedgefireMod.dll', 'base': 'WW2Mod.dll'}))
        self.write(self.workspace / 'Hedgefire' / 'HedgefireMod.dll', 'the whole module with our changes')
        self.write(self.workspace / 'Hedgefire' / 'Data' / 'a.rgd', 'a')
        self.write(self.workspace / 'Hedgefire' / 'Data' / 'scenarios' / 'mp' / '8p_hedgefire_river_crossing.sgb', 'unfinished map')
        catalog = {'version': 1, 'brand': 'Hedgefire', 'surfaces': {
            'loading': {'variants': {}, 'targets': [{'path': 'Data/art/ui/textures/textures_fe/loading.rgt', 'asset': 'wide'}]},
            'menu': {'variants': {}, 'targets': [{'path': 'Data/art/ui/textures/textures_fe/menu.rgt', 'asset': 'wide'}]}}}
        self.write(self.workspace / 'Hedgefire' / 'Branding' / 'catalog.json', json.dumps(catalog))
        self.notes = self.write(self.root / 'notes.md', '- First release\n')
        self.feed = self.root / 'feed'
        self.feed.mkdir()
        # The archives and the licences have their own tests (test_archives.py and test_licences.py).
        packing = patch.object(release.archives, 'pack', return_value={'archives': ['HFData'], 'packed_files': 1})
        licensing = patch.object(release.licences, 'write', return_value=24)
        self.pack, self.licences = packing.start(), licensing.start()
        self.addCleanup(packing.stop)
        self.addCleanup(licensing.stop)
        setup = patch.object(release.prerequisites, 'stage')
        setup.start()
        self.addCleanup(setup.stop)

    def tearDown(self):
        self.temporary.cleanup()

    @staticmethod
    def write(path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')
        return path

    def published(self, *versions):
        assets = [{'PackageId': 'AlynGame.Hedgefire', 'Version': version, 'Type': 'Full', 'FileName': f'x-{version}-full.nupkg'} for version in versions]
        (self.feed / 'releases.win.json').write_text(json.dumps({'Assets': assets}), encoding='utf-8')

    def release(self, runner, version='1.0.0', publish=False, notes=None):
        return release.release(version, notes or self.notes, feed_dir=self.feed, package_id='AlynGame.Hedgefire', publish=publish,
                               run=runner, workspace=self.workspace, work_root=self.root / 'releases')

    def test_payload_equals_deploy_set_minus_exclusions(self):
        payload = self.root / 'payload'

        copied = release.build_payload(payload, self.workspace, ['Hedgefire/Data/scenarios/*8p_hedgefire_river_crossing*'])

        relative = sorted(path.relative_to(payload).as_posix() for path in copied)
        self.assertEqual(relative, sorted([*release.MODULES, 'Hedgefire/Branding/catalog.json', 'Hedgefire/Data/a.rgd', 'patches/HedgefireMod.json', 'patches/RelicCOH.json']))
        self.assertEqual((payload / 'Hedgefire' / 'Data' / 'a.rgd').read_text(encoding='utf-8'), 'a')

    def test_manifest_hashes_and_sizes_match_files(self):
        payload = self.root / 'payload'
        release.build_payload(payload, self.workspace, [])

        manifest = release.build_manifest(payload, '1.0.0', '2.602.0.199')

        self.assertEqual((manifest['version'], manifest['game_version'], manifest['mod_folder']), ('1.0.0', '2.602.0.199', 'Hedgefire'))
        self.assertEqual(manifest['descriptors'], sorted(release.MODULES))
        # The game's two programs go out as patches; the launcher makes them from the player's own files (Core/Payload/GamePatch.cs).
        self.assertEqual(manifest['patched'], [
            {'path': 'Hedgefire/HedgefireMod.dll', 'base': 'WW2Mod.dll', 'kept': None, 'patch': 'patches/HedgefireMod.json'},
            {'path': 'RelicCOH.exe', 'base': 'RelicCOH.exe', 'kept': 'RelicCOH.exe.original', 'patch': 'patches/RelicCOH.json'}])
        self.assertEqual([item['path'] for item in manifest['extras']], ['patches/HedgefireMod.json', 'patches/RelicCOH.json'])
        self.assertFalse([item for item in manifest['files'] if item['path'].endswith(('.exe', '.dll')) or item['path'].startswith('patches/')])
        entry = next(item for item in manifest['files'] if item['path'] == 'Hedgefire/Data/a.rgd')
        self.assertEqual((entry['size'], entry['sha256']), (1, hashlib.sha256(b'a').hexdigest()))
        self.assertNotIn(release.MANIFEST, [item['path'] for item in manifest['files']])

    def test_generated_aliases_listed(self):
        payload = self.root / 'payload'
        release.build_payload(payload, self.workspace, [])

        manifest = release.build_manifest(payload, '1.0.0', '2.602.0.199')

        self.assertEqual(manifest['generated'], ['Hedgefire/Data/art/ui/textures/textures_fe/loading.rgt',
                                                 'Hedgefire/Data/art/ui/textures/textures_fe/menu.rgt'])

    def test_refuses_dirty_tree(self):
        runner = FakeRunner(status=' M scripts/release.py\n')

        with self.assertRaisesRegex(release.ReleaseError, 'uncommitted'):
            self.release(runner)
        self.assertFalse(runner.ran('publish'))

    def test_refuses_a_branch_other_than_main(self):
        with self.assertRaisesRegex(release.ReleaseError, 'main'):
            self.release(FakeRunner(branch='feature/x'))

    def test_refuses_identity_findings(self):
        runner = FakeRunner(identity=1)

        with self.assertRaisesRegex(release.ReleaseError, 'tracked files or history'):
            self.release(runner)
        self.assertFalse(runner.ran('publish'))  # refused before anything is built
        self.assertNotIn('made_up', ' '.join(' '.join(command) for command in runner.commands))

    def test_refuses_failed_manage_check(self):
        with self.assertRaisesRegex(release.ReleaseError, 'manage.py check'):
            self.release(FakeRunner(manage_ok=False))

    def test_requires_notes_file(self):
        with self.assertRaisesRegex(release.ReleaseError, 'notes'):
            self.release(FakeRunner(), notes=self.root / 'missing.md')
        empty = self.write(self.root / 'empty.md', '  \n')
        with self.assertRaisesRegex(release.ReleaseError, 'notes'):
            self.release(FakeRunner(), notes=empty)

    def test_refuses_version_not_greater_than_last(self):
        self.published('0.9.0', '1.0.0')
        for version in ('1.0.0', '0.9.5', '1.0.0-rc1'):
            with self.assertRaisesRegex(release.ReleaseError, 'greater'):
                self.release(FakeRunner(), version=version)
        self.assertTrue(release.is_newer('1.0.1', '1.0.0'))
        self.assertTrue(release.is_newer('1.0.0', '1.0.0-rc1'))
        self.assertTrue(release.is_newer('0.0.2-e2e', '0.0.1-e2e'))

    def test_publish_requires_flag(self):
        packed = FakeRunner()

        summary = self.release(packed)

        self.assertTrue(packed.ran('pack'))
        self.assertFalse(packed.ran('upload'))
        self.assertFalse(summary['published'])

        uploaded = FakeRunner()
        with self.assertRaisesRegex(release.ReleaseError, 'Direct uploads'):
            self.release(uploaded, publish=True)
        self.assertFalse(uploaded.ran('upload') or uploaded.ran('token'))

    def test_asset_size_limit_is_exclusive(self):
        self.write(self.feed / 'setup.exe', '123')
        release.check_sizes(self.feed, limit=4)
        with self.assertRaisesRegex(release.ReleaseError, 'size limit'):
            release.check_sizes(self.feed, limit=3)

    def test_relative_paths_reach_vpk_absolute(self):
        # vpk runs in launcher/, so a path given relative to the caller's folder must be resolved
        # first (the 1.0.0 dry run failed with "releaseNotes file is not found").
        runner = FakeRunner()
        previous = Path.cwd()
        os.chdir(self.root)
        try:
            release.release('1.0.0', Path('notes.md'), feed_dir=Path('feed'), package_id='AlynGame.Hedgefire', run=runner,
                            workspace=self.workspace, work_root=self.root / 'releases')
        finally:
            os.chdir(previous)

        pack = runner.ran('pack')[0]
        self.assertEqual(Path(pack[pack.index('--releaseNotes') + 1]), self.notes.resolve())
        self.assertEqual(Path(pack[pack.index('--outputDir') + 1]), self.feed.resolve())

    def test_release_writes_the_launcher_files(self):
        runner = FakeRunner()

        self.release(runner, version='1.2.0')

        publish = self.root / 'releases' / '1.2.0' / 'publish'
        config = json.loads((publish / 'launcher-config.json').read_text(encoding='utf-8'))
        self.assertEqual(config, {'feed': release.load_config()['feed'], 'skip_movies': False})
        self.assertEqual((publish / 'release-notes.md').read_text(encoding='utf-8'), '- First release\n')
        manifest = json.loads((publish / 'payload' / release.MANIFEST).read_text(encoding='utf-8'))
        self.assertEqual(manifest['version'], '1.2.0')
        pack = runner.ran('pack')[0]
        self.assertEqual(pack[pack.index('--packVersion') + 1], '1.2.0')
        self.assertTrue(runner.ran('check-identity.py', '--dir', str(publish)))

    def test_the_payload_is_looked_through_before_it_is_packed(self):
        # An archive is compressed: a forbidden term inside it would not be found any more.
        runner = FakeRunner()
        seen = []
        self.pack.side_effect = lambda payload, *_rest: seen.append((payload, bool(runner.ran('check-identity.py', '--dir', str(payload))))) or {'archives': [], 'packed_files': 0}

        self.release(runner, version='1.2.0')

        self.assertEqual(seen, [(self.root / 'releases' / '1.2.0' / 'publish' / 'payload', True)])
        self.assertEqual(self.pack.call_args.args[3], ['Hedgefire/Data/art/ui/textures/textures_fe/loading.rgt', 'Hedgefire/Data/art/ui/textures/textures_fe/menu.rgt'])

    def test_a_package_without_a_licence_stops_the_release(self):
        self.licences.side_effect = release.licences.LicenceError('Strange 1.0')
        runner = FakeRunner()
        with self.assertRaisesRegex(release.ReleaseError, 'The licences: Strange 1.0'):
            self.release(runner)
        self.assertFalse(runner.ran('pack'))

    def test_an_archive_that_cannot_be_made_stops_the_release(self):
        self.pack.side_effect = release.archives.ArchiveError('HFData: Archive.exe failed (2)')
        runner = FakeRunner()
        with self.assertRaisesRegex(release.ReleaseError, 'Packing the archives: HFData'):
            self.release(runner)
        self.assertFalse(runner.ran('pack'))

    def test_the_payload_alone_needs_neither_notes_nor_a_clean_tree(self):
        with patch.object(release, 'RELEASES', self.root / 'releases'), patch.object(release, 'WORKSPACE', self.workspace), \
                patch.object(release, 'run', FakeRunner(status=' M x\n')) as runner, patch('builtins.print') as printed:
            self.assertEqual(release.main(['1.2.0', '--payload-only']), 0)
        self.assertEqual(json.loads(printed.call_args.args[0])['payload'], str(self.root / 'releases' / '1.2.0' / 'publish' / 'payload'))
        self.assertTrue((self.root / 'releases' / '1.2.0' / 'publish' / 'payload' / release.MANIFEST).is_file())
        self.assertFalse(runner.ran('pack') + runner.ran('publish'))

    def test_a_release_without_notes_is_refused(self):
        with patch('sys.stderr'), self.assertRaises(SystemExit):
            release.main(['1.2.0'])


if __name__ == '__main__':
    unittest.main()
