"""Tests for release_tests.py: which runs a release needs, what is remembered of them, and that they go on where they stopped. The game is never started.

    python tests/scripts/run.py release_tests
"""
import json
from pathlib import Path
import shlex
import tempfile
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from kit import SCRIPTS, load
import release_tests
from release_tests import Results, Run

RUNS = [Run('smoke', 60), Run('ai_usage --map 4p_bedum', 900, community_maps=True), Run('--lan plain', 90, alone=True), Run('map_loads --map 2p_one', 130)]
MANIFEST = {'version': '1.1.0', 'files': [{'path': 'Hedgefire/a.sga', 'sha256': 'aa', 'size': 1}, {'path': 'b.module', 'sha256': 'bb', 'size': 1}], 'extras': [{'path': 'patches/c.json', 'sha256': 'cc', 'size': 1}]}


class DigestTests(unittest.TestCase):
    def test_it_is_of_the_files_and_not_of_the_version_or_the_order(self):
        other = {'version': '1.1.1', 'files': MANIFEST['files'][::-1], 'extras': MANIFEST['extras']}
        self.assertEqual(release_tests.digest(MANIFEST), release_tests.digest(other))
        for changed in ({'path': 'b.module', 'sha256': 'bc'}, {'path': 'c.module', 'sha256': 'bb'}):
            self.assertNotEqual(release_tests.digest(MANIFEST), release_tests.digest({**MANIFEST, 'files': [MANIFEST['files'][0], changed]}))
        self.assertNotEqual(release_tests.digest(MANIFEST), release_tests.digest({**MANIFEST, 'extras': []}))


class GoTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='release-tests-test-')
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.file = self.root / 'tests.json'
        self.played, self.said, self.beside, self.most = [], [], 0, 0
        self.lock = threading.Lock()

    def play(self, failing=(), once_failing=()):
        def one(run, folder, slot):
            with self.lock:
                self.beside += 1
                self.most = max(self.most, self.beside)
                tries = sum(1 for line, *_ in self.played if line == run.line)
                self.played.append((run.line, folder, slot, self.beside))
            passed = run.line not in failing and not (run.line in once_failing and tries == 0)
            with self.lock:
                self.beside -= 1
            return {'passed': passed, 'run_id': f'{run.line}-{tries}', 'seconds': 1, 'failures': [] if passed else ['a check']}
        return one

    def go(self, results, **options):
        return release_tests.go(RUNS, results, lambda slot, maps: self.root / f'{slot}{"-maps" if maps else ""}', slots=2, busy=lambda: 0, say=self.said.append, **options)

    def test_everything_runs_once_the_longest_first_and_the_ones_that_want_to_be_alone_last(self):
        failed = self.go(Results(self.file, 'one'), play=self.play())
        self.assertEqual(failed, [])
        self.assertCountEqual([line for line, *_ in self.played], [run.line for run in RUNS])
        self.assertEqual(self.played[0][0], 'ai_usage --map 4p_bedum')
        self.assertTrue(self.played[0][1].name.endswith('-maps'), 'it has the community maps')
        self.assertEqual((self.played[-1][0], self.played[-1][2], self.played[-1][3]), ('--lan plain', None, 1))
        self.assertEqual(len(self.said), len(RUNS))

    def test_it_goes_on_where_it_stopped_and_starts_anew_for_another_payload(self):
        self.go(Results(self.file, 'one'), play=self.play())
        self.played.clear()
        self.go(Results(self.file, 'one'), play=self.play())
        self.assertEqual(self.played, [])
        self.go(Results(self.file, 'two'), play=self.play())
        self.assertEqual(len(self.played), len(RUNS))

    def test_what_fails_gets_a_second_try_and_both_are_kept(self):
        results = Results(self.file, 'one')
        failed = self.go(results, play=self.play(failing=('smoke',), once_failing=('--lan plain',)))
        self.assertEqual([run.line for run in failed], ['smoke'])
        self.assertEqual(results.runs['smoke']['first_try']['run_id'], 'smoke-0')
        self.assertTrue(results.runs['--lan plain']['passed'])
        self.assertIn('second try', ' '.join(self.said))
        self.assertIn('FAILED', ' '.join(self.said))

    def test_repeat_only_failed_and_never_automatically_recount_crashed_boots(self):
        results = Results(self.file, 'one')
        self.go(results, play=self.play(failing=('smoke',)))
        self.played.clear()
        self.assertEqual(self.go(results, play=self.play(), retry_failed=True), [])
        self.assertEqual([line for line, *_ in self.played], ['smoke'])
        self.played.clear()
        boots = Run('--boots 20', 600)
        failed = release_tests.go([boots], results, lambda slot, maps: self.root, slots=1,
                                  play=self.play(once_failing=(boots.line,)), say=self.said.append)
        self.assertEqual(failed, [boots])
        self.assertEqual(len(self.played), 1)

    def test_an_error_of_the_tool_itself_stops_it_and_is_raised(self):
        def broken(run, folder, slot):
            raise OSError('no room')
        with self.assertRaisesRegex(OSError, 'no room'):
            self.go(Results(self.file, 'one'), play=broken)

    def test_a_busy_computer_holds_back_all_but_the_first(self):
        shares = iter([0.9, 0.9])
        with patch.object(release_tests.time, 'sleep'):
            release_tests.go(RUNS, Results(self.file, 'one'), lambda slot, maps: self.root, slots=2, play=self.play(), busy=lambda: next(shares, 0), say=self.said.append)
        self.assertEqual(len(self.played), len(RUNS))

    def test_results_of_an_earlier_payload_are_kept_with_a_reason(self):
        self.go(Results(self.file, 'one'), play=self.play(failing=('smoke',)))
        results = Results(self.file, 'two')
        self.assertEqual(results.keep(lambda line: 'map_loads' not in line, 'only a map changed'), 2)
        self.assertEqual(json.loads(self.file.read_text(encoding='utf-8'))['runs']['--lan plain']['kept_because'], 'only a map changed')
        self.played.clear()
        self.go(results, play=self.play())
        self.assertCountEqual({line for line, *_ in self.played}, {'smoke', 'map_loads --map 2p_one'})


class OnceTests(unittest.TestCase):
    """One run through run-runtime-test.py, which is faked: what it prints and how it ends."""

    def once(self, *ends, line='smoke --race axis', slot=2):
        answers = iter(ends)
        with patch.object(release_tests.subprocess, 'run', side_effect=lambda command, **_: (self.commands.append(command), next(answers))[1]), patch.object(release_tests.time, 'sleep') as self.slept:
            return release_tests.once(Run(line, 200), Path('game'), slot)

    def setUp(self):
        self.commands = []

    @staticmethod
    def end(code, result=None, error=''):
        return SimpleNamespace(returncode=code, stdout='  1.0 s  a step\n' + json.dumps(result, indent=2) if result else '', stderr=error)

    def test_a_case_a_match_and_a_check_of_the_front_end(self):
        case = {'run_id': 'r1', 'passed': False, 'seconds': 61.2, 'checks': 4, 'failures': ['one'], 'status': 'exited'}
        self.assertEqual(self.once(self.end(1, case)), {'passed': False, 'run_id': 'r1', 'seconds': 61.2, 'failures': ['one']})
        self.assertEqual(self.commands[0][2:], ['smoke', '--race', 'axis', '--game', 'game', '--apart', '2', '--timeout', '1000'])
        match = {'run_id': 'r2', 'passed': False, 'checks': [{'name': 'in step', 'ok': False}, {'name': 'pace', 'ok': True}]}
        self.assertEqual(self.once(self.end(1, match), line='--lan plain', slot=None)['failures'], ['in step'])
        self.assertNotIn('--apart', self.commands[1])
        self.assertEqual(self.once(self.end(0, {'run_id': 'r3', 'passed': True, 'seconds': None}))['seconds'], 0)
        self.assertEqual(self.once(self.end(1, {'run_id': 'r4', 'passed': False, 'status': 'timeout', 'checks': 0, 'failures': []}))['failures'], ['timeout'])

    def test_it_waits_while_the_player_plays_and_reports_any_other_refusal(self):
        running = self.end(2, error='Runtime test not run: Company of Heroes is running. Close it first.')
        self.assertTrue(self.once(running, running, self.end(0, {'run_id': 'r', 'passed': True}))['passed'])
        self.assertEqual(self.slept.call_count, 2)
        self.assertEqual(self.once(self.end(2, error='Runtime test not run: no such case'))['failures'], ['Runtime test not run: no such case'])


class SetTests(unittest.TestCase):
    def test_every_line_is_one_the_runner_takes_and_every_map_is_loaded(self):
        runner = load('run-runtime-test')
        runs = release_tests.load_set()
        self.assertEqual(len({run.line for run in runs}), len(runs), 'none twice')
        for run in runs:
            with self.subTest(run.line):
                args = runner.parse_args(shlex.split(run.line))
                if args.case:
                    self.assertTrue((runner.CASES / f'{args.case}.scar').is_file())
                self.assertEqual(run.community_maps, runner.map_for(args) == runner.TEAM_MAP)
                self.assertEqual(run.alone, args.lan is not None)
        maps = json.loads((SCRIPTS.parent / 'config' / 'maps.json').read_text(encoding='utf-8'))['maps']
        self.assertEqual({shlex.split(run.line)[-1] for run in runs if run.line.startswith('map_loads')}, set(maps))


if __name__ == '__main__':
    unittest.main()
