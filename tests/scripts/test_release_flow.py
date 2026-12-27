"""Release gates without a game, a published repository or a network connection."""
from datetime import date
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import kit
import changelog
import release_flow as flow
from release_tests import Results, Run, digest


class ReleaseFlowTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.log = self.root / 'CHANGELOG.md'
        self.log.write_text('# Changes\n\n## Unreleased\n\n### Highlights\n\n- Here\n\n### Fixed\n\n- Fix\n\n## 1.0.1 - 2026-11-21\n\nOld\n')

    def test_patch_minor_and_close(self):
        self.assertEqual(changelog.next_version(self.log), '1.0.2')
        self.log.write_text(self.log.read_text().replace('### Fixed', '### Added'))
        self.assertEqual(changelog.next_version(self.log), '1.1.0')
        changelog.close('1.1.0', date(2026, 12, 27), self.log)
        self.assertIsNone(changelog.next_version(self.log))
        self.assertEqual(changelog.highlights('1.1.0', self.log), ['Here'])
        self.assertIn('## 1.1.0 - 2026-12-27', self.log.read_text())
        self.assertNotIn('Old', changelog.section('1.1.0', self.log))

    def test_cannot_close_under_a_different_number_or_with_too_many_highlights(self):
        with self.assertRaises(ValueError):
            changelog.close('1.0.1', date.today(), self.log)
        self.log.write_text(self.log.read_text().replace('- Here', '- More\n' * 9))
        with self.assertRaises(ValueError):
            changelog.highlights('Unreleased', self.log)

    def test_a_missing_failed_or_obsolete_result_never_allows_publication(self):
        suite = [Run('smoke', 2), Run('map_loads --map test', 3)]
        results = Results(self.root / 'tests.json', 'one')
        def check():
            return flow.require_tests(suite, results, self.root)
        def record(run, success):
            results.add(run, {'passed':success, 'run_id':'r1', 'failures':[] if success else ['exited']})
        with self.assertRaisesRegex(ValueError, 'missing'):
            check()
        record(suite[0], True)
        record(suite[1], False)
        with self.assertRaisesRegex(ValueError, 'map_loads'):
            check()
        record(suite[1], True)
        with self.assertRaisesRegex(ValueError, 'campaign'):
            check()
        (self.root / 'campaign.json').write_text(json.dumps({'passed':True, 'payload_digest':'one', 'run_id':'campaign-1'}))
        check()
        with self.assertRaisesRegex(ValueError, 'missing'):
            flow.require_tests(suite, Results(results.path, 'two'), self.root)

    def test_edited_package_and_manual_approval_of_unrun_tests_are_refused(self):
        payload = self.root / 'payload'
        payload.mkdir()
        (payload / 'a').write_text('changed')
        entry = {'path':'a', 'sha256':'0' * 64, 'size':7}
        (payload / 'payload-manifest.json').write_text(json.dumps({'files':[entry], 'extras':[], 'version':'1.1.0'}))
        with self.assertRaisesRegex(ValueError, 'changed'):
            flow.verify_payload(payload, '1.1.0')

    def test_main_and_only_the_corresponding_hotfix_branch(self):
        self.assertTrue(flow.allowed_branch('main', '1.1.0'))
        self.assertTrue(flow.allowed_branch('hotfix/1.0.2', '1.0.2'))
        self.assertFalse(flow.allowed_branch('hotfix/1.0.3', '1.0.2'))
        self.assertFalse(flow.allowed_branch('feature/1.0.2', '1.0.2'))

    def test_only_documented_nonfatal_map_findings_can_be_listed_for_release(self):
        run = Run('map_loads --map test', 3)
        outcome = {'run_id': '20261227T123456Z-map_loads', 'passed': False, 'failures': ['no model or picture missing|windmill']}
        detail = {**outcome, 'case': 'map_loads', 'map': 'test', 'status': 'exited', 'exit_code': 0, 'fatal_error': None,
                  'startup_crashes': 0, 'lines': ['pass|every place has a base and a squad|ok', 'pass|there are points to take|ok',
                                                 'pass|no fatal SCAR or AI error|none', 'pass|every computer sends a squad out|ok']}
        issue = {'run_id': outcome['run_id'], 'card': 'TASK-13', 'note': 'A windmill can be missing on test.'}
        self.assertTrue(flow.nonfatal_map(run, outcome, detail, issue))
        for edit in ({'exit_code': 1}, {'status': 'timeout'}, {'fatal_error': 'error'}, {'map': 'different'},
                     {'startup_crashes': 1}, {'lines': []}, {'failures': ['exited']}):
            self.assertFalse(flow.nonfatal_map(run, outcome, {**detail, **edit}, issue))
        self.assertFalse(flow.nonfatal_map(run, outcome, detail, {**issue, 'run_id': 'previous'}))
        self.assertFalse(flow.nonfatal_map(run, outcome, detail, {}))
        self.assertFalse(flow.nonfatal_map(Run('--lan plain', 3), outcome, detail, issue))

    def test_a_retried_crash_is_not_a_clean_pass(self):
        results = Results(self.root / 'tests.json', 'one')
        run = Run('smoke', 2)
        results.add(run, {'passed': True, 'run_id': 'clean', 'failures': [], 'first_try': {'startup_crashes': 1}})
        with self.assertRaisesRegex(ValueError, 'smoke'):
            flow.require_tests([run], results, self.root)

    def test_publish_refuses_an_incomplete_release_without_starting_external_commands(self):
        with patch.object(flow, 'RELEASES', self.root), patch('subprocess.run') as command:
            with self.assertRaisesRegex(ValueError, 'prepare'):
                flow.publish('1.1.0')
            command.assert_not_called()

    def test_requires_an_end_to_end_update_and_uninstall_report(self):
        with patch.object(flow, 'RELEASES', self.root):
            folder = self.root / 'e2e-20261227T151045Z'
            folder.mkdir()
            report = {'run': folder.name, 'passed': True, 'checks': []}
            flow.write(folder / 'result.json', report)
            with self.assertRaises(ValueError):
                flow.require_installer()
            report['checks'] = [{'check': name, 'passed': True} for name in flow.INSTALLER_CHECKS]
            flow.write(folder / 'result.json', report)
            flow.require_installer()
            report['checks'][0]['passed'] = False
            flow.write(folder / 'result.json', report)
            with self.assertRaises(ValueError):
                flow.require_installer()
