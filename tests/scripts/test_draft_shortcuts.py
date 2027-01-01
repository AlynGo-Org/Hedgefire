"""Use only temporary link paths. No installer is built or started."""
import os
import subprocess
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

import kit  # noqa: F401
import draft_shortcuts as links
import release_publish


class DraftTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.install = self.root / 'draft-install'
        self.draft = self.install / 'current/Hedgefire.exe'
        self.title = 'Company of Heroes - Hedgefire'
        self.paths = [self.root / folder / (self.title + '.lnk') for folder in ('Desktop', 'Programs')]
        for path in self.paths:
            path.parent.mkdir()
        self.paths[0].write_bytes(b'owner')
        self.enterContext(patch.object(links, 'launcher_links', return_value=self.paths))
        self.enterContext(patch.object(release_publish.draft_registration, 'read', return_value=None))
        self.enterContext(patch.object(links, 'points_to', side_effect=lambda path, target:
                                      target == self.draft and path.read_bytes() == b'draft'))

    def test_existing_link_returns_and_only_new_draft_link_is_removed(self):
        with links.preserve(self.install, self.title, 'Hedgefire.exe'):
            for path in self.paths:
                path.write_bytes(b'draft')
        self.assertEqual(self.paths[0].read_bytes(), b'owner')
        self.assertFalse(self.paths[1].exists())

    def test_interrupted_setup_restores_both_originals_before_smoke(self):
        self.paths[1].write_bytes(b'other original')

        def interrupted(*args, **kwargs):
            for path in self.paths:
                path.write_bytes(b'draft')
            raise KeyboardInterrupt

        with patch.object(release_publish.subprocess, 'run', side_effect=interrupted), self.assertRaises(KeyboardInterrupt):
            release_publish.prove_setup(self.root, '1.2.0', 'test')
        self.assertEqual([path.read_bytes() for path in self.paths], [b'owner', b'other original'])

    def test_unrelated_edit_is_preserved_and_does_not_stop_restoration_of_other_link(self):
        with self.assertRaisesRegex(RuntimeError, 'unrelated'):
            with links.preserve(self.install, self.title, 'Hedgefire.exe'):
                self.paths[0].write_bytes(b'unrelated')
                self.paths[1].write_bytes(b'draft')
        self.assertEqual(self.paths[0].read_bytes(), b'unrelated')
        self.assertFalse(self.paths[1].exists())

    def test_only_real_title_and_resolved_shell_folders_are_used(self):
        for title in ('../unexpected', r'bad\child', 'D:bad'):
            with self.assertRaises(ValueError):
                links.validate_name(title)

    def test_no_draft_means_no_rewrite(self):
        before = self.paths[0].stat().st_mtime_ns
        with links.preserve(self.install, self.title, 'Hedgefire.exe'):
            pass
        self.assertEqual(self.paths[0].stat().st_mtime_ns, before)
        self.assertFalse(self.paths[1].exists())

    def test_setup_error_after_one_link_change(self):
        with self.assertRaises(subprocess.TimeoutExpired):
            with links.preserve(self.install, self.title, 'Hedgefire.exe'):
                self.paths[0].write_bytes(b'draft')
                raise subprocess.TimeoutExpired('setup', 600)
        self.assertEqual(self.paths[0].read_bytes(), b'owner')
        self.assertFalse((self.root / 'draft-link-backup').exists())

    def test_existing_backup_blocks_a_new_install(self):
        backup = self.root / 'draft-link-backup'
        backup.mkdir()
        with self.assertRaisesRegex(RuntimeError, 'previous'):
            with links.preserve(self.install, self.title, 'Hedgefire.exe'):
                self.fail('setup should not start')
        self.assertTrue(backup.exists())


@unittest.skipUnless(os.name == 'nt', 'Windows shortcuts')
class RealLinkTests(unittest.TestCase):
    def test_real_links_in_a_temporary_directory(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            existing, added = root / 'Existing.lnk', root / 'Added.lnk'
            install = root / 'draft-install'
            player, draft = root / 'Player.exe', install / 'current' / 'Hedgefire.exe'
            draft.parent.mkdir(parents=True)
            for path in (player, draft):
                path.touch()

            def create(link, target):
                subprocess.run(['powershell.exe', '-NoProfile', '-NonInteractive', '-Command',
                                "$ErrorActionPreference='Stop'; $s=New-Object -ComObject WScript.Shell; "
                                "$l=$s.CreateShortcut($env:HF_LINK); $l.TargetPath=$env:HF_TARGET; $l.Save()"],
                               env={**os.environ, 'HF_LINK': str(link), 'HF_TARGET': str(target)},
                               check=True, timeout=30, creationflags=subprocess.CREATE_NO_WINDOW)

            create(existing, player)
            before = existing.read_bytes()
            with patch.object(links, 'launcher_links', return_value=[existing, added]):
                with links.preserve(install, 'Hedgefire', draft.name):
                    for link in (existing, added):
                        create(link, draft)
            self.assertEqual(existing.read_bytes(), before)
            self.assertTrue(links.points_to(existing, player))
            self.assertFalse(added.exists())
