"""Public release checks use temporary inputs and a fake GitHub runner."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import kit
import release_ci
import release_publish as publishing
from release_flow import read, write


class PublishTests(unittest.TestCase):
    def test_draft_requires_a_clean_exit_even_after_the_last_assertion(self):
        run = {'run_id': '20261228T095556Z-smoke', 'passed': True, 'failures': []}
        detail = {**run, 'case': 'smoke', 'status': 'exited', 'exit_code': 0, 'map': '2p_angoville farms'}
        for edit in ({'exit_code': 1}, {'startup_crashes': 1}, {'fatal_error': 'error'}, {'case': 'other'},
                     {'status': 'timeout'}, {'map': 'other'}, {'run_id': 'older'}, {'failures': ['unexpected']}, {'passed': False}):
            with self.subTest(edit=edit), patch.object(publishing, 'record_of', return_value={**detail, **edit}):
                with self.assertRaises(ValueError):
                    publishing.require_draft_smoke(run)
        with patch.object(publishing, 'record_of', return_value=detail):
            publishing.require_draft_smoke(run)
            for change in ({'passed': False}, {'failures': ['startup']}, {'run_id': None}):
                with self.assertRaises(ValueError):
                    publishing.require_draft_smoke({**run, **change})

    def test_only_the_new_files_and_feed_entries_go_to_the_draft(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            items = [{'FileName': 'earlier.nupkg', 'Version': '1.0.1', 'Type': 'Full'},
                     {'FileName': 'current-full.nupkg', 'Version': '1.1.0', 'Type': 'Full'},
                     {'FileName': 'current-delta.nupkg', 'Version': '1.1.0', 'Type': 'Delta'}]
            for name in [publishing.SETUP, *(item['FileName'] for item in items)]:
                (path / name).write_bytes(b'test')
            write(path / 'releases.win.json', {'Assets': items})
            release_ci.select_assets(path, '1.1.0', path / 'out')
            self.assertEqual(read(path / 'out/releases.win.json')['Assets'], items[1:])
            self.assertEqual({f.name for f in (path / 'out').iterdir()},
                             {publishing.SETUP, 'releases.win.json', 'current-full.nupkg', 'current-delta.nupkg'})

    def test_hosted_setup_never_runs_on_the_development_pc(self):
        with patch.dict('os.environ', {'GITHUB_ACTIONS': 'true', 'RUNNER_ENVIRONMENT': 'self-hosted'}), \
                patch('subprocess.run') as run:
            with self.assertRaises(ValueError):
                release_ci.main()
            run.assert_not_called()

    def test_only_the_expected_repository_is_eligible(self):
        for other in ('AlynGo-Org/Hedgefire-old', 'AlynGo-Org/Hedgefire-Releases', 'user/Hedgefire'):
            with self.assertRaises(ValueError):
                publishing.repository({'nameWithOwner': other, 'visibility': 'PUBLIC'})
        with self.assertRaises(ValueError):
            publishing.repository({'nameWithOwner': publishing.REPO, 'visibility': 'PRIVATE'})
        publishing.repository({'nameWithOwner': publishing.REPO, 'visibility': 'PUBLIC'})

    def test_cannot_push_anything_on_the_first_private_remote(self):
        with patch.object(publishing, 'gh_json', return_value={'visibility': 'PRIVATE', 'nameWithOwner': publishing.REPO}), \
                patch.object(publishing, 'command') as run:
            with self.assertRaisesRegex(ValueError, 'public'):
                publishing.publish_verified('1.1.0', 'a' * 64)
            run.assert_not_called()

    def test_only_tagged_digest_on_version_matches(self):
        config = {'tested': {'version': '1.1.0', 'payload_digest': 'b' * 64}}
        for tag in ('main', 'v1.1.1', 'v1.1.0-beta', '../1.1.0'):
            with self.assertRaises(ValueError):
                publishing.tested(config, tag)
        self.assertEqual(publishing.tested(config, 'v1.1.0'), ('1.1.0', 'b' * 64))
        with self.assertRaises(ValueError):
            publishing.tested({}, 'v1.1.0')

    def test_missing_and_mismatched_downloads(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            (path / 'Hedgefire-Setup.exe').write_bytes(b'test')
            with self.assertRaises(ValueError):
                publishing.compare(path, {'Hedgefire-Setup.exe': 'a' * 64})
            with self.assertRaises(ValueError):
                publishing.compare(path, {'missing.exe': 'b' * 64})
            publishing.compare(path, {'Hedgefire-Setup.exe': publishing.sha(path / 'Hedgefire-Setup.exe')})
