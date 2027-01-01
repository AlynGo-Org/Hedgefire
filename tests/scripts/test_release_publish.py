"""Public release checks use temporary inputs and a fake GitHub runner."""
from pathlib import Path
import hashlib
import tempfile
import unittest
import zipfile
from unittest.mock import Mock, patch

import kit
import release_ci
import release_publish as publishing
from release_flow import read, write


class PublishTests(unittest.TestCase):
    def test_support_resource_must_match_private_input_before_publication(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = root / 'address.txt'
            dll = root / 'Hedgefire.dll'
            publishing.verify_support_resource(root, source)  # optional
            address = '0x' + '1a' * 20
            source.write_text(address + '\n', encoding='ascii')
            dll.write_bytes(b'wrong')
            with self.assertRaisesRegex(ValueError, 'support'):
                publishing.verify_support_resource(root, source)
            dll.write_bytes(b'resource' + address.encode() + b'\0')
            publishing.verify_support_resource(root, source)

    def test_hosted_input_is_transient_and_validated(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'support/address.txt'
            for value in ('0x' + '0' * 40, 'malformed', '0x' + 'a' * 64):
                with self.assertRaisesRegex(ValueError, 'support'), release_ci.support_input(path, value):
                    self.fail('invalid input')
            self.assertFalse(path.exists())
            with release_ci.support_input(path, ''):
                self.assertFalse(path.exists())
            approved = '0x' + '1a' * 20
            with self.assertRaises(InterruptedError), release_ci.support_input(path, approved):
                self.assertEqual(path.read_text(), approved)
                raise InterruptedError()
            self.assertFalse(path.exists())
            path.write_bytes(b'keep')
            with self.assertRaises(FileExistsError), release_ci.support_input(path, approved):
                self.fail('must not replace another build input')
            self.assertEqual(path.read_bytes(), b'keep')

    def test_wait_for_a_running_service_not_registration_alone(self):
        client = Mock()
        client.is_file.return_value = True
        pending = Mock(returncode=0, stdout=b'STATE : 2 START_PENDING')
        running = Mock(returncode=0, stdout=b' STATE              : 4  RUNNING \r\n')
        with patch.object(release_ci.time, 'sleep'), patch.object(release_ci.subprocess, 'run') as query:
            query.return_value = pending
            with self.assertRaises(ValueError):
                release_ci.wait_installed(client)
            query.reset_mock()
            query.side_effect = [running, pending] + [running] * 16
            release_ci.wait_installed(client)
            self.assertEqual(query.call_count, 18)

    def test_transient_service_absence_cannot_pass_removal(self):
        client = Mock()
        client.exists.return_value = False
        with patch.object(release_ci.time, 'sleep'), patch.object(release_ci.subprocess, 'run') as query:
            query.side_effect = [Mock(returncode=1060)] * 5 + [Mock(returncode=0)] * 25
            with self.assertRaises(ValueError):
                release_ci.verify_removal(client, 1)

    def test_self_terminating_uninstaller_requires_confirmed_removal(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(release_ci.time, 'sleep'), \
                patch.object(release_ci.subprocess, 'run') as check_service:
            path = Path(temp) / 'RustDesk.exe'
            check_service.return_value.returncode = 1060
            for code in (0, 1):
                release_ci.verify_removal(path, code)
            with self.assertRaises(ValueError):
                release_ci.verify_removal(path, 2)
            path.write_bytes(b'present')
            with self.assertRaises(ValueError):
                release_ci.verify_removal(path, 1)
            path.unlink()
            for status in (0, 5):
                check_service.return_value.returncode = status
                with self.assertRaises(ValueError):
                    release_ci.verify_removal(path, 0)

    def test_draft_recheck_verifies_the_remote_hashes_without_downloading_again(self):
        names = [publishing.SETUP, 'releases.win.json', 'test-1.1.0-full.nupkg']
        data = {'tagName': 'v1.1.0', 'isDraft': True, 'assets': [
            {'name': name, 'digest': 'sha256:' + 'b' * 64} for name in names]}
        with patch.object(publishing, 'gh_json', return_value=data), patch.object(publishing, 'command') as cmd:
            expected = publishing.draft_hashes('v1.1.0')
            self.assertEqual(expected, {name: 'b' * 64 for name in names})
            data['assets'][1]['digest'] = 'sha256:' + 'a' * 64
            self.assertNotEqual(expected, publishing.draft_hashes('v1.1.0'))
            with self.assertRaises(ValueError):
                publishing.draft_hashes('v1.1.1')
            data['assets'][1]['digest'] = None
            with self.assertRaises(ValueError):
                publishing.draft_hashes('v1.1.0')
            cmd.assert_not_called()

    def test_feed_must_match_the_actual_package_contents(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            item = {'FileName': 'test-full.nupkg', 'Type': 'Full', 'Version': '1.1.0', 'SHA256': 'A' * 64}
            write(folder / 'releases.win.json', {'Assets': [item]})
            with patch.object(publishing, 'draft_hashes', return_value={item['FileName']: 'b' * 64}), \
                    patch.object(publishing, 'command'), patch.object(publishing, 'compare'):
                with self.assertRaisesRegex(ValueError, 'feed'):
                    publishing.draft_files('v1.1.0', folder)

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
            full = path / items[1]['FileName']
            with zipfile.ZipFile(full, 'w') as archive:
                archive.writestr('lib/app/test', b'test')
            items[1].update(Size=full.stat().st_size, SHA256=hashlib.sha256(full.read_bytes()).hexdigest())
            write(path / 'releases.win.json', {'Assets': items})
            release_ci.select_assets(path, '1.1.0', path / 'out')
            self.assertEqual(read(path / 'out/releases.win.json')['Assets'], items[1:])
            self.assertEqual({f.name for f in (path / 'out').iterdir()},
                             {publishing.SETUP, 'releases.win.json', 'current-full.nupkg', 'current-delta.nupkg',
                              'current-full.nupkg.parts.json'})

    def test_hosted_setup_never_runs_on_the_development_pc(self):
        with patch.dict('os.environ', {'GITHUB_ACTIONS': 'true', 'RUNNER_ENVIRONMENT': 'self-hosted'}), \
                patch('subprocess.run') as run:
            with self.assertRaises(ValueError):
                release_ci.main()
            with self.assertRaisesRegex(ValueError, 'hosted Windows runner'):
                release_ci.check_prerequisite(Path('payload'))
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
