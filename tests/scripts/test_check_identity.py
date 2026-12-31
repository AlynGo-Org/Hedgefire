"""Tests for check-identity.py. Every term in this file is made up."""
import importlib.util
import io
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zlib

from kit import SCRIPTS

SPEC = importlib.util.spec_from_file_location('check_identity', SCRIPTS.joinpath('check-identity.py'))
check_identity = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = check_identity  # dataclasses resolve annotations through sys.modules
SPEC.loader.exec_module(check_identity)

TERMS = ['Zorblax', 'quentin-vole']


def chunk(kind: bytes, data: bytes) -> bytes:
    return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))


def png_with_text(keyword: str, text: str) -> bytes:
    header = struct.pack('>IIBBBBB', 1, 1, 8, 0, 0, 0, 0)
    pixels = zlib.compress(b'\x00\x00')
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', header) + chunk(b'tEXt', keyword.encode() + b'\x00' + text.encode())
            + chunk(b'IDAT', pixels) + chunk(b'IEND', b''))


class IdentityCheckTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='identity-test-')
        self.root = Path(self.temporary.name)
        self.patterns = check_identity.patterns(TERMS)

    def tearDown(self):
        self.temporary.cleanup()

    def write(self, relative: str, data: bytes) -> Path:
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def scan(self, *paths: Path):
        return check_identity.scan_files(self.root, paths, self.patterns)

    def test_finds_term_case_insensitively(self):
        file = self.write('notes.md', b'Made by ZORBLAX in a hurry.')
        self.assertEqual(self.scan(file), [check_identity.Finding('content', 'notes.md', 1)])

    def test_finds_term_in_utf16le_text(self):
        file = self.write('Locale/English/strings.ucs', '﻿1\tQuentin-Vole was here\r\n'.encode('utf-16-le'))
        self.assertEqual(self.scan(file), [check_identity.Finding('content', 'Locale/English/strings.ucs', 2)])

    def test_finds_term_in_png_text_chunk(self):
        file = self.write('art/master.png', png_with_text('caller', 'cli@zorblax-laptop'))
        self.assertEqual(self.scan(file), [check_identity.Finding('content', 'art/master.png', 1)])

    def test_finds_term_in_file_name(self):
        file = self.write('abilities/zorblax_repair.rgd', b'\x00\x01')
        self.assertEqual(self.scan(file), [check_identity.Finding('path', 'abilities/zorblax_repair.rgd', 1)])

    def test_a_cleared_content_is_searched_again_once_it_or_a_term_changes(self):
        store = self.root / 'cleared.json'
        file = self.write('readme.md', b'Hedgefire by AlynGame.')

        def check(terms):
            patterns = check_identity.patterns(terms)
            cleared = check_identity.Cleared(store, patterns)
            digests = {file: check_identity.hashlib.sha256(file.read_bytes()).hexdigest()}
            with patch.object(check_identity, 'scan_bytes', wraps=check_identity.scan_bytes) as searched:
                found = check_identity.scan_files(self.root, [file], patterns, cleared, digests)
            cleared.save()
            return found, any(call.args[0] == file.read_bytes() for call in searched.call_args_list)

        self.assertEqual(check(TERMS), ([], True))
        self.assertEqual(check(TERMS), ([], False))
        self.assertEqual(check([*TERMS, 'alyngame']), ([check_identity.Finding('content', 'readme.md', 3)], True))
        self.assertEqual(check([*TERMS, 'alyngame'])[1], True)  # what holds a term is never cleared
        self.assertEqual(check(TERMS)[1], True)
        file.write_bytes(b'Hedgefire by Zorblax.')
        self.assertEqual(check(TERMS), ([check_identity.Finding('content', 'readme.md', 1)], True))

    def test_clean_file_has_no_findings(self):
        file = self.write('readme.md', b'Hedgefire by AlynGame.')
        self.assertEqual(self.scan(file), [])

    def test_finds_term_in_commit_author_and_message(self):
        repo = self.root / 'repo'
        repo.mkdir()
        git = ['git', '-C', str(repo)]
        subprocess.run(git + ['init', '-q', '-b', 'main'], check=True)
        (repo / 'a.txt').write_text('clean')
        subprocess.run(git + ['add', 'a.txt'], check=True)
        subprocess.run(git + ['-c', 'user.name=Zorblax', '-c', 'user.email=x@example.invalid', 'commit', '-q', '-m', 'first'], check=True)
        (repo / 'b.txt').write_text('clean')
        subprocess.run(git + ['add', 'b.txt'], check=True)
        subprocess.run(git + ['-c', 'user.name=Someone', '-c', 'user.email=y@example.invalid', 'commit', '-q', '-m', 'thanks quentin-vole'], check=True)
        findings = check_identity.scan_git(repo, self.patterns)
        self.assertEqual(sorted((f.where, f.term) for f in findings), [('git', 1), ('git', 2)])

    def test_push_catches_a_removed_file_and_private_address_without_printing_them(self):
        repo = self.root
        git = ['git', '-C', str(repo), '-c', 'user.name=Tester', '-c', 'user.email=x@example.invalid']
        subprocess.run(git + ['init', '-q', '-b', 'main'], check=True)
        name = self.write('notes.txt', b'Zorblax host ' + b'192.' + b'168.6.10')
        subprocess.run(git + ['add', 'notes.txt'], check=True)
        subprocess.run(git + ['commit', '-qm', 'first'], check=True)
        name.write_text('clean')
        subprocess.run(git + ['commit', '-qam', 'next'], check=True)
        found = check_identity.scan_push(repo, self.patterns, ['HEAD'])
        self.assertEqual({f.term for f in found}, {0, 1})
        self.assertNotIn('Zorblax', repr(found))

    def test_friend_names_and_ids_are_read_only_as_terms(self):
        path = self.write('settings.json', b'{"friends":[{"name":"Zorblax","rustDeskId":"123 456 789","port":2400}]}')
        self.assertCountEqual(check_identity.friend_terms(path), ['Zorblax', '123456789', '123 456 789'])
        self.assertFalse(check_identity.friend_terms(self.root / 'absent'))

    def test_a_friends_name_counts_where_it_is_a_word_of_its_own(self):
        names = check_identity.name_patterns(['Stan', '\u0632\u0648\u0631'], 5)
        for text in ('Stan', 'thanks, stan.', 'by STAN', 'stan_notes.txt', 'Stan7', 'C:/Users/stan/x', 'StanPC', 'isStan', 'constants of Stan'):
            for encoding in ('utf-8', 'utf-16-le'):
                self.assertEqual(check_identity.scan_names(text.encode(encoding), names), {5}, (text, encoding))
        for text in ('constant', 'Instances', 'INSTANCE', 'isConstant', 'standard', 'sta n'):
            for encoding in ('utf-8', 'utf-16-le'):
                self.assertEqual(check_identity.scan_names(text.encode(encoding), names), set(), (text, encoding))
        self.assertEqual(check_identity.scan_names('\u0628\u0632\u0648\u0631'.encode(), names), {6})  # no word edges known there

    def test_a_push_looks_for_friends_names_as_words_and_for_their_ids_everywhere(self):
        git = ['git', '-C', str(self.root), '-c', 'user.name=Tester', '-c', 'user.email=x@example.invalid']
        subprocess.run(git + ['init', '-q', '-b', 'main'], check=True)
        settings = self.write('home/AlynGame/Hedgefire/settings.json', b'{"friends":[{"name":"Stan","rustDeskId":"123 456 789"}]}')
        terms = self.write('home/terms.txt', b'Zorblax\n')

        def push(text: str) -> tuple[int, str]:
            self.write('notes.txt', text.encode())
            subprocess.run(git + ['add', 'notes.txt'], check=True)
            subprocess.run(git + ['commit', '-qm', 'next'], check=True)
            oid = subprocess.run(git + ['rev-parse', 'HEAD:notes.txt'], check=True, capture_output=True, text=True).stdout.strip()
            output = io.StringIO()
            with (patch('sys.stdout', output), patch.object(check_identity, 'KIT', self.root), patch('sys.stdin', io.StringIO(f'refs/heads/main {oid} refs/heads/main 0\n')),
                  patch.dict('os.environ', APPDATA=str(settings.parents[2]))):
                return check_identity.main(['--terms', str(terms), '--push', '--stdin-refs']), output.getvalue()

        self.assertEqual(push('a constant'), (0, 'clean\n'))
        for text in ('a constant of Stan', 'x123456789x', 'xzorblaxx'):
            code, told = push(text)
            self.assertEqual(code, 1, text)
            self.assertNotIn('stan', told.lower())

    def test_ip_check_ignores_truecolor_pixels_but_checks_headers_footers_and_wide_text(self):
        address = b'192.' + b'168.6.10'
        header = struct.pack('<BBB9xHHBB', 0, 0, 2, 4, 1, 24, 0)
        footer = b'\0' * 8 + b'TRUEVISION-XFILE.\0'
        self.assertFalse(check_identity.private_address(header + address + footer))
        self.assertTrue(check_identity.private_address(header + address + address + footer))
        self.assertTrue(check_identity.private_address(address.decode().encode('utf-16-le')))
        self.assertFalse(check_identity.private_address(b'192.' + b'0.2.10'))

    def test_output_never_contains_the_term(self):
        terms_file = self.write('terms.txt', '# comment\nZorblax\nquentin-vole\n'.encode())
        self.write('scan/notes.md', b'zorblax and Quentin-Vole')
        output = io.StringIO()
        with patch('sys.stdout', output):
            code = check_identity.main(['--terms', str(terms_file), '--dir', str(self.root / 'scan')])
        self.assertEqual(code, 1)
        text = output.getvalue().lower()
        self.assertIn('term#1', text)
        self.assertIn('term#2', text)
        self.assertNotIn('zorblax', text)
        self.assertNotIn('quentin', text)

    def test_missing_terms_file_is_an_error(self):
        with self.assertRaises(FileNotFoundError):
            check_identity.load_terms(self.root / 'absent.txt')

    def test_terms_file_without_terms_is_an_error(self):
        terms_file = self.write('terms.txt', b'# only a comment\n\n')
        with self.assertRaises(ValueError):
            check_identity.load_terms(terms_file)


if __name__ == '__main__':
    unittest.main()
