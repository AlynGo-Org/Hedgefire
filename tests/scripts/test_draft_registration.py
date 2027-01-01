"""Installers are simulated. Tests operate under a random, temporary HKCU key only."""
from pathlib import Path
import os
import tempfile
import unittest
from unittest.mock import patch
import uuid

import kit  # noqa: F401
if os.name == 'nt':
    import winreg
    import draft_registration as reg


@unittest.skipUnless(os.name == 'nt', 'Windows uninstall entry')
class RegistrationTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.install = self.root / 'test install'
        self.key = 'Software\\HedgefireTest-' + uuid.uuid4().hex
        self.enterContext(patch.object(reg, 'KEY', self.key))
        self.addCleanup(self.cleanup)

    def cleanup(self):
        try:
            winreg.DeleteKey(winreg.HKEY_CURRENT_USER, self.key)
        except FileNotFoundError:
            pass

    def write(self, folder, version='1.2.0', extra=None):
        command = f'"{folder / "Update.exe"}" --uninstall'
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, self.key) as key:
            for name, value in {'InstallLocation': str(folder), 'UninstallString': command, 'QuietUninstallString': command + ' --silent',
                                'DisplayIcon': str(folder / 'current' / 'Hedgefire.exe'), 'DisplayVersion': version, **(extra or {})}.items():
                winreg.SetValueEx(key, name, 0, winreg.REG_SZ if isinstance(value, str) else winreg.REG_DWORD, value)

    def test_existing_entry_keeps_the_original_value_types_on_interruption(self):
        self.write(self.root / 'player', '1.1.0', {'EstimatedSize': 1234})
        before = reg.read()
        with self.assertRaises(KeyboardInterrupt):
            with reg.preserve(self.install):
                self.assertTrue((self.root / reg.BACKUP).is_file())
                self.write(self.install, extra={'EstimatedSize': 4567, 'Language': 1033})
                raise KeyboardInterrupt
        self.assertEqual(reg.read(), before)
        self.assertFalse((self.root / reg.BACKUP).exists())

    def test_only_the_new_test_registration_is_removed(self):
        with reg.preserve(self.install):
            self.write(self.install)
        self.assertIsNone(reg.read())

    def test_release_setup_preserves_a_player_install(self):
        import release_publish
        self.write(self.root / 'player', '1.1.0')
        before = reg.read()

        def installer(*args, **kwargs):
            self.write(self.root / 'draft-install')
            raise TimeoutError

        with patch.object(release_publish.subprocess, 'run', side_effect=installer), \
                patch.object(release_publish.draft_shortcuts, 'launcher_links', return_value=[]), self.assertRaises(TimeoutError):
            release_publish.prove_setup(self.root, '1.2.0', 'digest')
        self.assertEqual(reg.read(), before)

    def test_unrelated_install_or_edit_is_left_alone_with_backup(self):
        for other, extra in [(self.root / 'player', {}), (self.install, {'UninstallString': 'other'}),
                             (self.install, {'UserEdit': 'keep'})]:
            with self.subTest(extra=extra), tempfile.TemporaryDirectory() as folder:
                with self.assertRaisesRegex(RuntimeError, 'unrelated'):
                    with reg.preserve(Path(folder) / self.install.name):
                        self.write(other if other != self.install else Path(folder) / self.install.name, extra=extra)
                        expected = reg.read()
                self.assertEqual(reg.read(), expected)
                self.assertTrue((Path(folder) / reg.BACKUP).is_file())
                self.cleanup()

    def test_leftover_backup_prevents_setup(self):
        (self.root / reg.BACKUP).write_text('previous', encoding='utf-8')
        with self.assertRaisesRegex(RuntimeError, 'previous'):
            with reg.preserve(self.install):
                self.fail('setup should not start')

    def test_no_change_does_not_write(self):
        self.write(self.root / 'player', '1.1.0')
        with patch.object(winreg, 'SetValueEx', side_effect=AssertionError):
            with reg.preserve(self.install):
                pass
