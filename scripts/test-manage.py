"""Headless checks for manage.py deployment into a temporary game folder."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import branding
import manage


class IdentityCheckWiringTests(unittest.TestCase):
    """manage.py check reports forbidden identifiers found in tracked files and the deployed mod."""

    def test_findings_become_problems_named_by_term_index(self):
        with tempfile.TemporaryDirectory(prefix='manage-identity-test-') as folder:
            terms = Path(folder) / 'terms.txt'
            terms.write_text('# a word every tracked README has\nHedgefire\n', encoding='utf-8')
            problems = manage.identity_problems(terms)
        self.assertTrue(problems)
        self.assertTrue(all(problem.startswith('Forbidden identifier') and 'term#1' in problem for problem in problems))

    def test_a_missing_terms_file_is_a_problem_not_a_pass(self):
        problems = manage.identity_problems(Path(tempfile.gettempdir()) / 'no-such-identity-terms.txt')
        self.assertEqual(len(problems), 1)
        self.assertIn('Identity check not possible', problems[0])


class DeployRetirementTests(unittest.TestCase):
    """A file that an earlier deployment installed and the source no longer has is moved to the backup."""

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='manage-test-')
        root = Path(self.temporary.name)
        self.kit, self.game = root / 'game' / '_Modding', root / 'game'
        self.source = self.kit / 'workspace'
        for name in manage.MODULES:
            self.write(self.source / name, f'[global]\nname = {name}\n')
        self.write(self.source / manage.NAME / 'DataAttrib/attrib/kept.rgd', 'kept')
        self.write(self.game / manage.NAME / 'DataAttrib/attrib/kept.rgd', 'kept')
        self.retired = self.game / manage.NAME / 'DataAttrib/attrib/retired.rgd'
        self.write(self.retired, 'retired')
        self.foreign = self.game / manage.NAME / 'Data/art/active.rgt'
        self.write(self.foreign, 'written by the launcher, never deployed')
        files = [{'path': f'{manage.NAME}/DataAttrib/attrib/{name}.rgd', 'sha256': manage.sha256(self.game / manage.NAME / f'DataAttrib/attrib/{name}.rgd')}
                 for name in ('kept', 'retired')]
        self.write(self.kit / 'reports/deployment.json', json.dumps({'files': files}))
        self.patches = [patch.object(manage, 'KIT', self.kit), patch.object(manage, 'GAME', self.game),
                        patch.object(manage, 'SOURCE', self.source), patch.object(branding, 'game_running', return_value=False)]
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

    def test_a_changed_retired_file_is_refused(self):
        self.write(self.retired, 'edited in the deployed folder after deployment')
        with self.assertRaisesRegex(RuntimeError, 'changed since it was deployed'):
            manage.deploy()
        self.assertTrue(self.retired.exists())


if __name__ == '__main__':
    unittest.main()
