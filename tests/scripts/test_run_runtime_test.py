"""Headless checks for run-runtime-test.py: the per-run files and the log parsing. The game is never started."""
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from kit import SCRIPTS
from branding import GAME_EXECUTABLES
import window_capture
import window_input

spec = importlib.util.spec_from_file_location('run_runtime_test', SCRIPTS.joinpath('run-runtime-test.py'))
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)

FIELDS = {'MAP': '2p_argentan_crossroads', 'RACE': 'allies', 'ENEMY_RACE': 'axis', 'ALLY_RACE': '', 'GAME_OPTIONS': '',
          'WIN_CONDITION': '', 'PLAYBACK': '', 'OPERATION': 'false', 'ALLIES': '0',
          'RUN_ID': 'T120000'}


class TestFilesTests(unittest.TestCase):
    """The bootstrap, the launcher and the SCAR files exist for one run only and never replace a foreign file."""

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='runtime-runner-test-')
        root = Path(self.temporary.name)
        self.game = root / 'game'
        self.game.mkdir()
        self.profile = root / 'My Games' / 'Company of Heroes'
        self.profile.mkdir(parents=True)
        self.case = runner.CASES / 'smoke.scar'
        self.patches = [patch.object(runner, 'BOOTSTRAP', self.game / 'localexec.lua'),
                        patch.object(runner, 'LAUNCHER', self.game / 'hedgefire_launch.lua'),
                        patch.object(runner, 'profile', return_value=self.profile)]
        for item in self.patches:
            item.start()

    def tearDown(self):
        for item in self.patches:
            item.stop()
        self.temporary.cleanup()

    def test_files_exist_only_during_the_run(self):
        scar = self.profile / 'Hedgefire' / 'Data' / 'scar' / 'hedgefire_runtime'
        with runner.TestFiles(self.case, FIELDS):
            self.assertTrue((self.game / 'localexec.lua').read_text(encoding='utf-8').startswith(runner.BOOTSTRAP_HEADER))
            launcher = (self.game / 'hedgefire_launch.lua').read_text(encoding='utf-8')
            self.assertIn('"2p_argentan_crossroads"', launcher)
            self.assertNotRegex(launcher, r'%[A-Z_]+%')
            self.assertEqual((scar / 'case.scar').read_bytes(), self.case.read_bytes())
            self.assertTrue((scar / 'harness.scar').is_file())
        self.assertEqual(sorted(path.name for path in self.game.iterdir()), [])
        self.assertFalse((self.profile / 'Hedgefire').exists(), 'folders the run created are removed')
        self.assertTrue(self.profile.is_dir(), 'the existing profile folder is kept')

    def test_a_foreign_bootstrap_is_refused_and_kept(self):
        foreign = self.game / 'localexec.lua'
        foreign.write_text('-- the player\'s own console script\n', encoding='utf-8')
        with self.assertRaises(RuntimeError):
            with runner.TestFiles(self.case, FIELDS):
                self.fail('the run must not start')
        self.assertEqual(foreign.read_text(encoding='utf-8'), '-- the player\'s own console script\n')

    def test_files_are_removed_when_the_run_fails(self):
        with self.assertRaises(ValueError):
            with runner.TestFiles(self.case, FIELDS):
                raise ValueError('the game could not start')
        self.assertFalse((self.game / 'localexec.lua').exists())
        self.assertFalse((self.profile / 'Hedgefire').exists())

    def test_an_unfilled_launcher_field_is_refused_and_nothing_is_left(self):
        with self.assertRaises(RuntimeError):
            with runner.TestFiles(self.case, {key: value for key, value in FIELDS.items() if key != 'RACE'}):
                self.fail('the run must not start')
        self.assertEqual(sorted(path.name for path in self.game.iterdir()), [])
        self.assertFalse((self.profile / 'Hedgefire').exists())


class BootFilesTests(unittest.TestCase):
    """The start-up check's front end exists for the check only and never replaces a foreign file."""

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='runtime-runner-test-')
        self.launcher = Path(self.temporary.name) / 'hedgefire_launch.lua'
        self.patch = patch.object(runner, 'LAUNCHER', self.launcher)
        self.patch.start()

    def tearDown(self):
        self.patch.stop()
        self.temporary.cleanup()

    def test_the_front_end_quits_and_is_removed(self):
        with runner.BootFiles():
            text = self.launcher.read_text(encoding='utf-8')
            self.assertTrue(text.startswith(runner.LAUNCHER_HEADER))
            self.assertIn('return false', text)
        self.assertFalse(self.launcher.exists())

    def test_a_foreign_launcher_is_refused_and_kept(self):
        self.launcher.write_text('-- someone else\n', encoding='utf-8')
        with self.assertRaises(RuntimeError):
            with runner.BootFiles():
                self.fail('the check must not start')
        self.assertEqual(self.launcher.read_text(encoding='utf-8'), '-- someone else\n')


class FakeGame:
    """A game process that runs until it is killed, on a clock that only time.sleep advances."""

    def __init__(self, clock):
        self.clock, self.pid, self.killed, self.returncode = clock, 4242, False, None

    def poll(self):
        return -9 if self.killed else None

    def kill(self):
        self.killed, self.returncode = True, -9

    def wait(self, timeout=None):
        return -9


class DeploymentCheckTests(unittest.TestCase):
    """The source and the deployment are compared byte by byte once, and again only when a file of either changed."""

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='runtime-runner-test-')
        root = Path(self.temporary.name)
        self.folders = [root / 'workspace', root / 'Hedgefire']
        for folder in self.folders:
            (folder / 'Data').mkdir(parents=True)
            (folder / 'Data' / 'one.rgd').write_bytes(b'1234')
        self.single = root / 'Hedgefire.module'
        self.single.write_text('module')
        self.report = {'ok': True, 'problems': []}
        self.checks = []

        def run(command, **options):
            self.checks.append(command)
            return SimpleNamespace(stdout=json.dumps(self.report), stderr='')

        self.patches = [patch.object(runner, 'CHECKED', root / 'runs' / 'deployment-checked.json'),
                        patch.object(runner, 'checked_files', side_effect=lambda: (list(self.folders), [self.single])),
                        patch.object(runner.subprocess, 'run', side_effect=run)]
        for item in self.patches:
            item.start()

    def tearDown(self):
        for item in self.patches:
            item.stop()
        self.temporary.cleanup()

    def test_an_unchanged_deployment_is_compared_once(self):
        runner.deployment_ok()
        runner.deployment_ok()
        self.assertEqual(len(self.checks), 1)

    def test_any_changed_file_is_compared_again(self):
        one = self.folders[1] / 'Data' / 'one.rgd'
        changes = [lambda: (one.write_bytes(b'4321'), os.utime(one, ns=(1, 1))),
                   lambda: (self.folders[0] / 'Data' / 'two.rgd').write_bytes(b'1'),
                   one.unlink,
                   lambda: (self.single.write_text('other!'), os.utime(self.single, ns=(1, 1))),
                   self.single.unlink]
        runner.deployment_ok()
        for number, change in enumerate(changes, 2):
            change()
            runner.deployment_ok()
            self.assertEqual(len(self.checks), number)

    def test_a_failed_comparison_is_not_remembered(self):
        self.report = {'ok': False, 'problems': ['Deployment mismatch: one.rgd']}
        with self.assertRaises(RuntimeError):
            runner.deployment_ok()
        self.report = {'ok': True, 'problems': []}
        runner.deployment_ok()
        self.assertEqual(len(self.checks), 2)


class FrontendScreensTests(unittest.TestCase):
    """The front-end check starts the real front end, captures at the given seconds and closes the game it started."""

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='runtime-runner-test-')
        self.now = [0.0]
        self.commands, self.captures, self.logs = [], [], []
        self.game = FakeGame(self.now)

        def popen(command, cwd):
            self.commands.append(command)
            return self.game

        def capture(pid, file, *, window_only=False):
            self.window_only = window_only
            self.captures.append((self.now[0], Path(file).name))
            return 'printwindow'

        self.patches = [patch.object(runner, 'RUNS', Path(self.temporary.name)),
                        patch.object(runner, 'game_running', return_value=False),
                        patch.object(runner, 'deployment_ok'),
                        patch.object(runner.subprocess, 'Popen', side_effect=popen),
                        patch.object(runner, 'session_logs', side_effect=lambda _prefix, _since: self.logs),
                        patch.object(runner, 'capture', side_effect=capture),
                        patch.object(runner.time, 'monotonic', side_effect=lambda: self.now[0]),
                        patch.object(runner.time, 'sleep', side_effect=lambda s: self.now.__setitem__(0, self.now[0] + s))]
        for item in self.patches:
            item.start()

    def tearDown(self):
        for item in self.patches:
            item.stop()
        self.temporary.cleanup()

    def test_captures_the_real_front_end_at_each_second_then_closes_it(self):
        result = runner.frontend([5, 2], movies=False)
        command = self.commands[0]
        self.assertNotIn('-init', command)
        self.assertIn('-nomovies', command)
        self.assertEqual(command[1:3], ['-mod', 'Hedgefire'])
        self.assertEqual([round(second) for second, _ in self.captures], [2, 5])
        self.assertTrue(self.game.killed, 'the game the check started is closed')
        self.assertTrue(result['passed'])
        self.assertEqual([screen['second'] for screen in result['screens']], [2, 5])

    def start(self, **arguments):
        """One start in a folder of its own: two of a test fall into the same second, which names the run."""
        with patch.object(runner, 'RUNS', Path(self.temporary.name) / str(len(self.commands))):
            return runner.frontend([1], movies=False, **arguments)

    def test_another_mod_or_the_stock_game_starts_from_the_same_executable(self):
        self.start(mod='Blitzkrieg')
        self.start(mod='stock')
        self.assertEqual(self.commands[0][1:3], ['-mod', 'Blitzkrieg'])
        self.assertNotIn('-mod', self.commands[1])
        self.assertEqual({command[0] for command in self.commands}, {str(runner.EXECUTABLE)})

    def test_the_link_layers_lines_are_in_the_result(self):
        log = Path(self.temporary.name) / 'warnings.2026-12-25.19-30-00.txt'
        log.write_text('19:30:09.10   WinTransport - started\n19:30:09.12   Hedgefire link - waiting for a tunnel on port 6112\n', encoding='utf-8')
        self.assertEqual(self.start()['links'], [])
        self.logs.append(log)
        self.assertEqual(self.start()['links'], ['19:30:09.12   Hedgefire link - waiting for a tunnel on port 6112'])

    def test_a_mod_is_one_that_is_installed(self):
        self.assertEqual(runner.parse_args(['--frontend-screens', '40', '--mod', 'stock']).mod, 'stock')
        self.assertEqual(runner.parse_args(['--frontend-screens', '40']).mod, 'Hedgefire')
        for wrong in (['--frontend-screens', '40', '--mod', 'NoSuchMod'], ['--frontend-screens', '40', '--mod', '../x'], ['smoke', '--mod', 'stock']):
            with self.subTest(wrong), patch('sys.stderr'), self.assertRaises(SystemExit):
                runner.parse_args(wrong)

    def test_movies_keep_the_intro_movies(self):
        runner.frontend([1], movies=True)
        self.assertNotIn('-nomovies', self.commands[0])
        self.assertTrue(self.window_only)

    def test_auto_movie_waits_for_the_window_and_the_title(self):
        self.assertEqual(runner.parse_args(['--frontend-screens', 'auto', '--movies']).frontend_screens, 'auto')
        for args in ([], ['--movies', '--mod', 'stock']):
            with self.assertRaises(SystemExit), patch('sys.stderr'):
                runner.parse_args(['--frontend-screens', 'auto', *args])
        def match(path):
            elapsed = self.now[0] - 192
            return elapsed - 16 if 16 <= elapsed <= 30.9 else None
        with patch.object(runner, 'main_window', side_effect=lambda pid: self.now[0] >= 192), \
                patch.object(runner, 'movie_matcher', return_value=match):
            result = runner.frontend('auto', movies=True)
        self.assertTrue(result['passed'])
        self.assertTrue(self.window_only)
        self.assertGreaterEqual(self.captures[0][0], 192)
        self.assertTrue(224 <= self.now[0] < 228)
        self.assertTrue(self.game.killed)
        self.assertLess(result['screens'][0]['second'], 0.3)
        self.assertGreaterEqual(result['screens'][0]['before'], 192)

    def test_auto_movie_fails_clearly_if_no_window_appears(self):
        with patch.object(runner, 'main_window', return_value=None), patch.object(runner, 'movie_matcher'):
            result = runner.frontend('auto', movies=True, timeout=7)
        self.assertFalse(result['passed'])
        self.assertIn('window', result['error'])
        self.assertTrue(self.game.killed)
        self.assertFalse(self.captures)
        self.assertLess(self.now[0], 7.5)

    def test_auto_movie_from_an_immediate_window(self):
        def match(path):
            return self.now[0] if self.now[0] < 15 else None
        with patch.object(runner, 'main_window', return_value=123), patch.object(runner, 'movie_matcher', return_value=match):
            result = runner.frontend('auto', movies=True)
        self.assertTrue(result['passed'])
        self.assertEqual(result['window_after'], 0)
        self.assertEqual(self.now[0], 17)

    def test_auto_movie_does_not_run_if_the_owner_started_while_indexing(self):
        with patch.object(runner, 'game_running', side_effect=[False, True]), patch.object(runner, 'movie_matcher'), \
                self.assertRaises(RuntimeError):
            runner.frontend('auto', movies=True)
        self.assertEqual(self.commands, [])

    def test_auto_movie_rejects_a_missing_title_and_closes(self):
        with patch.object(runner, 'main_window', return_value=123), \
                patch.object(runner, 'movie_matcher', return_value=lambda path: 2):
            result = runner.frontend('auto', movies=True)
        self.assertFalse(result['passed'])
        self.assertIn('title', result['error'])
        self.assertTrue(self.game.killed)
        self.assertLess(self.now[0], 100)

    def test_a_game_already_running_is_never_touched(self):
        with patch.object(runner, 'game_running', return_value=True), self.assertRaises(RuntimeError):
            runner.frontend([1], movies=False)
        self.assertEqual(self.commands, [])


class ArgumentTests(unittest.TestCase):
    """A run is exactly one of: a case, the start-up check, a prepared scene, the front-end check."""

    def test_a_case_and_boots_together_are_refused(self):
        for argv in (['run-runtime-test.py'], ['run-runtime-test.py', 'smoke', '--boots', '3'], ['run-runtime-test.py', '--boots', '0'],
                     ['run-runtime-test.py', 'smoke', '--frontend-screens', '2,4'], ['run-runtime-test.py', '--frontend-screens', 'two']):
            with patch('sys.argv', argv), patch('sys.stderr'), self.assertRaises(SystemExit) as raised:
                runner.main()
            self.assertEqual(raised.exception.code, 2)


class ReleaseGameTests(unittest.TestCase):
    """--game: every start is one in a release's own game folder, and the deployed mod is not asked about."""

    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='runner-game-test-')
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name).resolve()
        for name in ('GAME', 'BOOTSTRAP', 'LAUNCHER', 'EXECUTABLE', 'STOCK_EXECUTABLE', 'DOCUMENTS', 'GAME_ARGS', 'FRONTEND_ARGS'):  # what use_game and apart set, put back afterwards
            patcher = patch.object(runner, name, getattr(runner, name))
            patcher.start()
            self.addCleanup(patcher.stop)
        for patcher in (patch.object(runner.lan_match, 'GAME', runner.lan_match.GAME), patch.dict(os.environ)):
            patcher.start()
            self.addCleanup(patcher.stop)

    def test_a_run_apart_has_documents_ports_and_an_executable_of_its_own(self):
        game, mine, temporary = self.folder / 'game', self.folder / 'mine', self.folder / 'temp'
        for path in (mine / 'My Games' / 'Company of Heroes' / 'configuration.lua', game / 'RelicCOH.exe'):
            path.parent.mkdir(parents=True)
            path.write_text('text', encoding='utf-8')
        runner.use_game(game)
        with patch.object(runner, 'documents', side_effect=lambda: runner.DOCUMENTS or mine), patch.object(runner.tempfile, 'gettempdir', return_value=str(temporary)), \
             patch.object(runner.lan_match, 'make_test_copy', side_effect=lambda source, target: target.write_bytes(source.read_bytes())):
            with runner.apart(2):
                self.assertEqual(runner.profile(), temporary / 'hf-apart' / '2' / 'My Games' / 'Company of Heroes')
                self.assertTrue((runner.profile() / 'configuration.lua').is_file())
                self.assertEqual(runner.EXECUTABLE, game / runner.APART_EXECUTABLE)
                self.assertTrue(runner.EXECUTABLE.is_file())
                self.assertIn('-multiple_instances', runner.case_command('T1', 8, runner.EXECUTABLE))
                self.assertEqual((os.environ['HF_LAN_UDP'], os.environ['HF_LAN_PC']), ('22201', '2'))
            self.assertFalse((temporary / 'hf-apart' / '2').exists())
            with patch.object(runner.shutil, 'rmtree'):  # a killed game holds its files for a while
                (temporary / 'hf-apart' / '2').mkdir(parents=True)
                self.assertEqual(runner.own_documents(2).name, '2-2')
        self.assertNotIn(runner.APART_EXECUTABLE, GAME_EXECUTABLES, 'neither a deployment nor another run waits for these')

    def test_apart_goes_with_a_game_folder_and_a_case(self):
        for arguments in (['smoke', '--apart', '1'], ['--lan', 'plain', '--apart', '1', '--game', str(self.folder)]):
            with self.subTest(arguments), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                runner.parse_args(arguments)

    def test_a_folder_that_is_none_is_refused(self):
        with patch('sys.argv', ['run-runtime-test.py', 'smoke', '--game', str(self.folder)]), patch('sys.stderr'), self.assertRaises(SystemExit):
            runner.main()

    def test_the_run_is_in_that_folder(self):
        (self.folder / runner.release_game.MARKER).write_text('{}', encoding='utf-8')
        with patch('sys.argv', ['run-runtime-test.py', 'smoke', '--game', str(self.folder)]), patch('builtins.print'), \
                patch.object(runner, 'game_running', return_value=True), patch.object(runner, 'run', return_value={'passed': True}) as run:
            self.assertEqual(runner.main(), 0)
        self.assertEqual(run.call_args.kwargs['executable'], self.folder / 'RelicCOH.exe')
        self.assertFalse(run.call_args.args[5])  # check_deployment
        self.assertEqual({runner.GAME, runner.lan_match.GAME, runner.BOOTSTRAP.parent, runner.LAUNCHER.parent}, {self.folder})


class EndedGameTests(unittest.TestCase):
    """A game that was killed and stands behind a box of its crash handler holds its files and the next start."""

    def test_its_box_is_answered_and_a_game_without_one_is_left_alone(self):
        with patch.object(runner, 'ended_games', return_value=[7, 8]), patch.object(runner, 'main_window', side_effect=lambda process: 99 if process == 7 else None), \
                patch.object(runner, 'post_key') as pressed, patch.object(runner.time, 'sleep'):
            self.assertEqual(runner.free_ended_games(), 1)
        pressed.assert_called_once_with(7, runner.VK_RETURN)


class CameraKeyTests(unittest.TestCase):
    def setUp(self):
        self.api = Mock()
        self.api.MapVirtualKeyW.return_value = 0x20
        self.api.PostMessageW.return_value = True
        self.messages = self.api.PostMessageW.call_args_list
        self.enterContext(patch.object(window_input, 'user32', self.api))
        self.enterContext(patch.object(window_input, 'main_window', return_value=123))

    def test_arrow_is_extended_but_F1_keeps_the_ordinary_message(self):
        window_input.post_key(42, 0x26)
        window_input.post_key(42, 0x70)
        self.assertEqual([msg.args[3] & 0xFFFFFFFF for msg in self.messages],
                         [0x01200001, 0xC1200001, 0x00200001, 0xC0200001])

    def test_the_letter_and_alt_are_released_even_on_interruption(self):
        with patch.object(window_input.time, 'sleep', side_effect=InterruptedError), self.assertRaises(InterruptedError):
            window_input.post_key(42, ord('D'), alt=True, hold=0.65)
        self.assertEqual([msg.args[:3] for msg in self.messages],
                         [(123, 0x104, 0x12), (123, 0x104, 68), (123, 0x105, 68), (123, 0x101, 0x12)])
        self.assertEqual([bool(msg.args[3] & (1 << 29)) for msg in self.messages], [True, True, True, False])

    def test_only_the_named_camera_keys_are_accepted(self):
        watcher = runner.SessionWatcher('T120000', Path('.'))
        watcher.timeline = []
        with patch.object(runner, 'post_key') as pressed:
            for name in ('Alt+D', 'Alt+F4', 'Ctrl+Z'):
                watcher.case_line('Hedgefire-TEST|T120000|camera-key|' + name, 5, 42)
            pressed.assert_called_once_with(42, 68, alt=True, hold=0.65)
        self.assertEqual(sum(event.startswith('fail|') for _, event in watcher.timeline), 2)


class WindowTests(unittest.TestCase):
    """The game never takes the whole screen, and with it the mouse (owner, 2026-12-16)."""

    def test_every_way_of_starting_the_game_is_windowed(self):
        for arguments in (runner.GAME_ARGS, runner.PLAY_ARGS, runner.FRONTEND_ARGS):
            self.assertIn('-window', arguments)


class ExecutableTests(unittest.TestCase):
    """Every run starts Hedgefire's own executable; --stock-executable starts the stock one, for comparisons."""

    def started_with(self, argv, command):
        with patch('sys.argv', ['run-runtime-test.py', *argv]), patch('builtins.print'), \
                patch.object(runner, command, return_value={'passed': True}) as called:
            runner.main()
        return called.call_args.kwargs['executable'].name

    def test_runs_start_hedgefires_executable(self):
        self.assertEqual(runner.EXECUTABLE, runner.GAME / 'RelicCOH.exe')
        self.assertEqual(self.started_with(['smoke'], 'run'), 'RelicCOH.exe')
        self.assertEqual(self.started_with(['--boots', '3'], 'boot_check'), 'RelicCOH.exe')
        self.assertEqual(self.started_with(['--play', 'smoke'], 'play'), 'RelicCOH.exe')
        self.assertEqual(self.started_with(['--frontend-screens', '5'], 'frontend'), 'RelicCOH.exe')
        self.assertEqual(runner.case_command('T1', 8)[0], str(runner.EXECUTABLE))

    def test_the_lobby_check_starts_hedgefires_executable(self):
        self.assertEqual(self.started_with(['--lobby'], 'lobby'), 'RelicCOH.exe')

    def test_the_stock_executable_for_comparisons(self):
        self.assertEqual(self.started_with(['--boots', '3', '--stock-executable'], 'boot_check'), 'RelicCOH.exe.original')
        self.assertEqual(self.started_with(['smoke', '--stock-executable'], 'run'), 'RelicCOH.exe.original')
        self.assertEqual(runner.case_command('T1', 8, runner.STOCK_EXECUTABLE)[0], str(runner.GAME / 'RelicCOH.exe.original'))


class LobbyTests(unittest.TestCase):
    """The lobby check drives the real front end to the skirmish lobby by posted clicks, captures it,
    opens each dropdown of the lobby layout with a capture of the open list, then chooses one of its
    items that is not the default and checks in the captures that the row's value changed."""

    LAYOUT = {'dropdowns': [{'widget': 'cboWinCondition', 'arrow': [0.83, 0.51]}, {'widget': 'cboOption2', 'arrow': [0.83, 0.55]},
                            {'widget': 'cboOption7', 'arrow': [0.83, 0.79]}]}

    def test_steps_reach_the_lobby_then_open_each_dropdown_and_choose(self):
        actions = [(action, argument) for _, action, argument in runner.lobby_steps(self.LAYOUT)]
        self.assertEqual(actions[:3], [('click', runner.FRONTEND_PATH['continue']), ('click', runner.FRONTEND_PATH['skirmish']),
                                       ('capture', 'lobby')])
        # The win condition is opened and closed only.
        self.assertEqual(actions[3:6], [('click', (0.83, 0.51)), ('capture', 'open-cboWinCondition'), ('click', (0.83, 0.51))])
        # The ticker chooses its third item (its second is the default); the other rows their second.
        self.assertEqual(actions[6:10], [('click', (0.83, 0.55)), ('capture', 'open-cboOption2'),
                                         ('click', runner.choose_point((0.83, 0.55), 3)), ('capture', 'chose-cboOption2')])
        self.assertEqual(actions[10:14], [('click', (0.83, 0.79)), ('capture', 'open-cboOption7'),
                                          ('click', runner.choose_point((0.83, 0.79), 2)), ('capture', 'chose-cboOption7')])
        self.assertEqual(actions[-1], ('capture', 'lobby-after'))

    def test_a_list_item_lies_under_its_dropdown_left_of_the_arrow(self):
        x, y = runner.choose_point((0.83, 0.79), 2)
        self.assertAlmostEqual(x, 0.83 - 205 / 2560, places=4)
        self.assertAlmostEqual(y, 0.79 + 54 / 1421, places=4)
        self.assertGreater(runner.choose_point((0.83, 0.79), 3)[1], y)

    def test_a_row_whose_value_box_changed_counts_as_chosen(self):
        with tempfile.TemporaryDirectory() as folder:
            width, height = 400, 200
            plain = bytes([40, 40, 40, 255]) * (width * height)
            changed = bytearray(plain)
            for y in range(100, 105):  # light text, 30 x 5 pixels, inside the value box of the arrow (0.9, 0.5)
                for x in range(316, 346):
                    changed[(y * width + x) * 4:(y * width + x) * 4 + 3] = b'\xe0\xe0\xe0'
            files = {name: Path(folder) / f'{name}.png' for name in ('lobby', 'chose-cboOption7', 'chose-cboOption3')}
            window_capture.write_png(files['lobby'], width, height, plain)
            window_capture.write_png(files['chose-cboOption7'], width, height, bytes(changed))
            window_capture.write_png(files['chose-cboOption3'], width, height, plain)
            layout = {'dropdowns': [{'widget': 'cboOption7', 'arrow': [0.9, 0.5]}, {'widget': 'cboOption3', 'arrow': [0.9, 0.5]},
                                    {'widget': 'cboOption4', 'arrow': [0.9, 0.5]}]}
            choices = {choice['widget']: choice for choice in runner.lobby_choices(layout, files)}
        self.assertTrue(choices['cboOption7']['changed'])
        self.assertFalse(choices['cboOption3']['changed'])
        self.assertEqual(choices['cboOption3']['changed_pixels'], 0)
        self.assertEqual(choices['cboOption7']['changed_pixels'], 150)
        self.assertFalse(choices['cboOption4']['changed'])  # its capture is missing

    def test_the_first_click_gives_the_menu_a_moment(self):
        self.assertGreaterEqual(runner.lobby_steps(self.LAYOUT)[0][0], 10)

    def test_the_first_click_waits_for_the_games_own_line(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(runner, 'profile', return_value=Path(folder)), patch.object(runner.time, 'sleep') as slept:
            logs = Path(folder) / 'LogFiles'
            logs.mkdir()
            day = runner.datetime.now().strftime('%Y-%m-%d')
            (logs / f'warnings.{day}.08-00-00.txt').write_text('OnConnect: connect failure')  # a game before this one
            earlier = runner.recent_logs()
            own = logs / f'warnings.{day}.09-00-00.txt'
            slept.side_effect = lambda _seconds: own.write_text('10:00:01 OnConnect: connect failure') if slept.call_count == 3 else None
            runner.wait_for_menu(Mock(poll=Mock(return_value=None)), earlier)
            self.assertEqual(slept.call_count, 3)

    def test_lobby_is_a_mode_of_its_own(self):
        self.assertTrue(runner.parse_args(['--lobby']).lobby)
        with patch('sys.stderr'), self.assertRaises(SystemExit):
            runner.parse_args(['smoke', '--lobby'])

    def test_client_points_stay_inside_the_window(self):
        self.assertEqual(window_input.client_point(2560, 1421, 0.25, 0.5), (640, 710))
        self.assertEqual(window_input.client_point(2560, 1421, 1.0, 1.0), (2559, 1420))
        with self.assertRaises(ValueError):
            window_input.client_point(2560, 1421, 1.2, 0.5)


class LanTests(unittest.TestCase):
    """The LAN match is a mode of its own and never starts beside a running game."""

    def test_lan_is_a_mode_of_its_own(self):
        self.assertEqual(runner.parse_args(['--lan', 'plain']).lan, 'plain')
        for wrong in (['--lan', 'tunnel', 'smoke'], ['--lan'], ['--lan', 'wifi']):
            with self.subTest(wrong), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                runner.parse_args(wrong)

    def test_a_game_already_running_is_never_touched(self):
        with patch.object(runner, 'game_running', return_value=True), patch.object(runner.lan_match, 'MatchFiles') as files, \
             self.assertRaises(RuntimeError):
            runner.lan('tunnel')
        files.assert_not_called()


class SpeedTests(unittest.TestCase):
    """A case runs faster than real time by default; --speed 1 is real time; a scene for a person never speeds up."""

    def test_the_case_command_carries_the_speed(self):
        command = runner.case_command('T120000', 8)
        self.assertEqual(command[command.index('-hedgefire_speed') + 1], '8')
        self.assertEqual(command[command.index('-hedgefire_test') + 1], 'T120000')
        self.assertEqual(runner.case_command('T120000', 1)[-2:], ['-hedgefire_speed', '1'])

    def test_the_default_speed_is_the_measured_one_and_bad_values_are_refused(self):
        with patch('sys.argv', ['run-runtime-test.py', 'smoke']), patch.object(runner, 'run', return_value={'passed': True}) as run, \
                patch('builtins.print'):
            runner.main()
        self.assertEqual(run.call_args.kwargs['speed'], runner.DEFAULT_SPEED)
        for value in ('0', '-2', 'fast', '1.5', '17'):
            with patch('sys.argv', ['run-runtime-test.py', 'smoke', '--speed', value]), patch('sys.stderr'), self.assertRaises(SystemExit):
                runner.main()


class SoundTests(unittest.TestCase):
    """A case runs silent (-nosound) unless --sound asks for the game's sound, which a case needs to see
    a sound file the engine could not open (the sound log's "Failed to open")."""

    def test_a_case_is_silent_by_default_and_sound_drops_nosound(self):
        self.assertIn('-nosound', runner.case_command('T1', 8))
        self.assertNotIn('-nosound', runner.case_command('T1', 8, sound=True))
        with patch('sys.argv', ['run-runtime-test.py', 'smoke', '--sound']), patch.object(runner, 'run', return_value={'passed': True}) as run, \
                patch('builtins.print'):
            runner.main()
        self.assertTrue(run.call_args.kwargs['sound'])


class TimelineTests(unittest.TestCase):
    """The runner notes when it first saw each of this run's lines in the live scarlog (seconds after the start)."""

    def test_each_line_of_this_run_is_timed_when_first_seen(self):
        with tempfile.TemporaryDirectory(prefix='runtime-runner-test-') as folder:
            profile = Path(folder) / 'My Games' / 'Company of Heroes'
            (profile / 'LogFiles').mkdir(parents=True)
            log = profile / 'LogFiles' / 'scarlog.2026-12-02.10-00-00.txt'
            log.write_text('Hedgefire-TEST|T120000|info|harness loaded\nHedgefire-TEST|T110000|info|other run\n', encoding='utf-8')
            clock = [100.0]
            with patch.object(runner, 'profile', return_value=profile), \
                    patch.object(runner.time, 'monotonic', side_effect=lambda: clock[0]):
                watcher = runner.SessionWatcher('T120000', Path(folder) / 'run')
                watcher.start(runner.datetime(2000, 1, 1, tzinfo=runner.timezone.utc))
                watcher.poll(4242)
                clock[0] = 112.5
                with log.open('a', encoding='utf-8') as stream:
                    stream.write('Hedgefire-TEST|T120000|pass|delivered|after 0 s\nHedgefire-TEST|T120000|info|still being wri')
                watcher.poll(4242)
        self.assertEqual(watcher.timeline, [[0.0, 'info|harness loaded'], [12.5, 'pass|delivered|after 0 s']])


# The game's own lines, from the runs that met them (docs/runtime-testing.md, "Fatal errors").
SCAR_ERROR = '*FATAL SCAR ERROR: No Squad state Active, all entities have been despawned or destroyed'
SCAR_PAUSED = 'FATAL Scar Error while running rules - Execution has been paused.'
AI_ERROR = 'ERROR - Player 1001 AITactic AIPickUpTactic failed to call filter TacticFilter_TrivialReject'
AI_NOTE = 'Player 1000 is not an AI player'
AI_HEADER = '-- Log file for all error messages related to the AI --\n\n'


class FatalErrorWatchTests(unittest.TestCase):
    """While the game runs, the watcher finds the first fatal SCAR or AI error of the session's own logs."""

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='runtime-runner-test-')
        self.profile = Path(self.temporary.name) / 'My Games' / 'Company of Heroes'
        self.logs = self.profile / 'LogFiles'
        self.logs.mkdir(parents=True)
        self.clock = [100.0]
        self.patches = [patch.object(runner, 'profile', return_value=self.profile),
                        patch.object(runner.time, 'monotonic', side_effect=lambda: self.clock[0])]
        for item in self.patches:
            item.start()
        self.watcher = runner.SessionWatcher('T120000', Path(self.temporary.name) / 'run')
        self.watcher.start(runner.datetime(2000, 1, 1, tzinfo=runner.timezone.utc))

    def tearDown(self):
        for item in self.patches:
            item.stop()
        self.temporary.cleanup()

    def write(self, name, text):
        with (self.logs / name).open('a', encoding='utf-8') as stream:
            stream.write(text)

    def test_a_scar_error_in_the_scarlog_is_found_with_its_second(self):
        self.write('scarlog.2026-12-10.00-40-54.txt', 'Starting SCAR...\nHedgefire-TEST|T120000|info|harness loaded\n')
        self.watcher.poll(4242)
        self.assertIsNone(self.watcher.fatal)
        self.clock[0] = 171.9
        self.write('scarlog.2026-12-10.00-40-54.txt', f'\n{SCAR_ERROR}\n  Lua  hedgefire_smart_retreat.scar  Ln  469 ((null))\n{SCAR_PAUSED}\n')
        self.watcher.poll(4242)
        self.assertEqual(self.watcher.fatal, {'log': 'scarlog.2026-12-10.00-40-54.txt', 'second': 71.9, 'line': SCAR_ERROR})
        self.assertEqual(self.watcher.timeline, [[0.0, 'info|harness loaded']], 'the case lines are still followed')

    def test_a_map_that_does_not_load_ends_the_run(self):
        self.write('scarlog.2026-12-10.00-40-54.txt', 'Starting SCAR...\n')
        self.write('warnings.2026-12-10.00-40-54.txt', '03:44:20.10   GAME -- Load failed.\n')
        self.watcher.poll(4242)
        self.assertEqual(self.watcher.fatal['log'], 'warnings.2026-12-10.00-40-54.txt')

    def test_an_ai_error_in_the_sessions_ai_log_is_found_when_the_log_appears(self):
        self.write('ailog.2026-12-09.10-00-00.txt', AI_HEADER + AI_ERROR + '\n')  # another session's
        self.write('scarlog.2026-12-10.00-40-54.txt', 'Hedgefire-TEST|T120000|info|harness loaded\n')
        self.watcher.poll(4242)
        self.assertIsNone(self.watcher.fatal, 'the AI log of another session is not read')
        self.write('ailog.2026-12-10.00-40-54.txt', AI_HEADER + AI_NOTE + '\n')
        self.watcher.poll(4242)
        self.assertIsNone(self.watcher.fatal, 'a note that is no error does not stop the run')
        self.clock[0] = 130.0
        self.write('ailog.2026-12-10.00-40-54.txt', AI_ERROR + '\n')
        self.watcher.poll(4242)
        self.assertEqual(self.watcher.fatal, {'log': 'ailog.2026-12-10.00-40-54.txt', 'second': 30.0, 'line': AI_ERROR})

    def test_a_click_a_case_asks_for_is_posted_once_into_the_test_games_window(self):
        with patch.object(runner, 'post_click') as click:
            self.write('scarlog.2026-12-10.00-40-54.txt', 'Hedgefire-TEST|T120000|click|0.5,0.25\nHedgefire-TEST|T110000|click|0.1,0.1\n')
            self.watcher.poll(4242)
            self.watcher.poll(4242)
        click.assert_called_once_with(4242, 0.5, 0.25)
        self.assertEqual(self.watcher.screens, [])

    def test_shop_actions_press_only_the_requested_buttons_in_order(self):
        lines = ['info|ACTION ui: click cell 3 (2230,1197), then click cell 1 (2026,1197), then click cell 1 (2026,1197)',
                 'info|ACTION|click|1392,1400|the second in the queue, cancelled',
                 'info|ACTION 2: hover cell 1 (2026,1197) for 2 s and capture the window, then click cell 1 (2026,1197)',
                 'info|ACTION ui: click cell 9 (0,0)', 'info|click cell 1 (2026,1197)']
        with patch.object(runner, 'post_click') as click, patch.object(runner.time, 'sleep'):
            for line in lines:
                self.watcher.case_line('Hedgefire-TEST|T120000|' + line, 15, 4242)
        expected = [(4242, x / 2560, y / 1421) for x, y in [(2230, 1197), (2026, 1197), (2026, 1197), (1392, 1400), (2026, 1197)]]
        self.assertEqual([call.args for call in click.call_args_list], expected)

    def test_spotter_inspects_and_presses_only_the_documented_package(self):
        with patch.object(runner, 'post_click') as click, patch.object(runner.time, 'sleep'), \
                patch.object(self.watcher, 'take_picture') as capture:
            for action in ('hover|1929,1279', 'hover-then-click|1929,1279', 'hover|100,100', 'other|1929,1279'):
                self.watcher.case_line('Hedgefire-TEST|T120000|info|ACTION|' + action + '|the Spotter in the purchase box, test', 15, 4242)
        point = (4242, 1921 / 2560, 1248 / 1421)
        self.assertEqual([(call.args, call.kwargs) for call in click.call_args_list], [(point, {'hover': True}), (point, {})] * 2)
        self.assertEqual(capture.call_count, 2)

    def test_the_text_inside_a_case_line_is_no_error(self):
        self.write('scarlog.2026-12-10.00-40-54.txt', 'Hedgefire-TEST|T120000|info|FATAL SCAR ERROR quoted by a case\n')
        self.watcher.poll(4242)
        self.assertIsNone(self.watcher.fatal)


class StubWatcher:
    """A watcher that sees a fatal error from a given second of the fake clock on (None: never)."""

    def __init__(self, clock, fatal_at):
        self.clock, self.fatal_at, self.fatal, self.close_at = clock, fatal_at, None, None

    def start(self, started):
        pass

    def poll(self, pid):
        if self.fatal_at is not None and self.clock[0] >= self.fatal_at:
            self.fatal = {'log': 'ailog.2026-12-10.00-40-54.txt', 'second': self.clock[0], 'line': AI_ERROR}


class CloseLineTests(unittest.TestCase):
    def test_the_line_sets_the_moment(self):
        watcher = runner.SessionWatcher('T120000', Path('unused'))
        watcher.timeline = []
        with patch.object(runner.time, 'monotonic', return_value=100.0):
            watcher.case_line('Hedgefire-TEST|T120000|close|8', 90.0, 4711)
        self.assertEqual(watcher.close_at, 108.0)


class FatalErrorLaunchTests(unittest.TestCase):
    """A fatal error pauses the game's scripts without ending the game: the runner closes it at once instead of
    waiting for the timeout (blitzkrieg_vehicles, run 20261209T224054Z, waited 687 s after its last line)."""

    def setUp(self):
        self.now = [0.0]
        self.game = FakeGame(self.now)
        self.patches = [patch.object(runner.subprocess, 'Popen', return_value=self.game),
                        patch.object(runner.time, 'monotonic', side_effect=lambda: self.now[0]),
                        patch.object(runner.time, 'sleep', side_effect=lambda s: self.now.__setitem__(0, self.now[0] + s))]
        for item in self.patches:
            item.start()

    def tearDown(self):
        for item in self.patches:
            item.stop()

    def test_a_fatal_error_closes_the_game_after_a_short_grace(self):
        status, exit_code, attempts = runner.launch(['RelicCOH.exe'], 600, StubWatcher(self.now, 50))
        self.assertEqual(status, 'fatal_error')
        self.assertTrue(self.game.killed, 'the game the run started is closed')
        self.assertGreaterEqual(self.now[0], 50 + runner.FATAL_GRACE, 'the lines written with the error reach the log first')
        self.assertLess(self.now[0], 50 + runner.FATAL_GRACE + 1)
        self.assertEqual(len(attempts), 1, 'a fatal error is not a start-up crash and is not retried')

    def test_a_case_whose_game_stops_by_itself_is_closed_when_it_asked_and_counts_as_exited(self):
        watcher = StubWatcher(self.now, None)
        watcher.close_at, watcher.pictures = 20, []
        watcher.take_picture = lambda name, _pid: watcher.pictures.append((name, self.game.killed))
        status, _, attempts = runner.launch(['RelicCOH.exe'], 600, watcher)
        self.assertEqual(status, 'exited')
        self.assertTrue(attempts[0]['closed_by_case'])
        self.assertTrue(self.game.killed)
        self.assertLess(self.now[0], 22)
        self.assertEqual(watcher.pictures, [('at the close', False)], 'the last picture comes before the close')

    def test_without_one_the_run_waits_for_its_timeout(self):
        status, _, _ = runner.launch(['RelicCOH.exe'], 600, StubWatcher(self.now, None))
        self.assertEqual(status, 'timeout')
        self.assertGreaterEqual(self.now[0], 600)


class MissingArtCheckTests(unittest.TestCase):
    """Every case run has the runner's check that the engine drew no default for a model or an interface picture."""

    def test_scenery_boxes_and_missing_ground_are_reported_even_with_working_models(self):
        with tempfile.TemporaryDirectory() as temp:
            design = Path(temp) / 'designmessages.1.txt'
            art = Path(temp) / 'artmessages.1.txt'
            design.write_text('WARNING: Creating empty PropertyBagGroup(ebps\\props\\tree). Generating defaults.\n'
                              'WARNING: Creating empty PropertyBagGroup(hit_material\\empty_hit_material). Generating defaults.')
            art.write_text(r'Using default terrain texture material for art\scenarios\textures\tiles\snow\snow_base')
            self.assertEqual(runner.missing_art([design, art]), [
                ('runner', 'fail', r'no model or picture missing|art\scenarios\textures\tiles\snow\snow_base; ebps\props\tree')])

    def test_a_missing_model_or_picture_fails_and_the_stock_gaps_pass(self):
        stock = ['05:12:01.10   Using default RenderModel (rgm/rgo) for art\\models\\environment\\fx\\coho_smokebox',
                 'Using default texture for art\\ui\\ingame\\odds\\unit_hero_lv1',
                 'Using default texture for art\\ui\\ingame\\abilities\\ability_he_shell_hover',
                 'Using default texture for art\\models\\races\\axis\\vehicles\\sdkfz234_3\\textures\\sdkfz234_3_nrm']
        with tempfile.TemporaryDirectory(prefix='runtime-runner-test-') as folder:
            log = Path(folder) / 'artmessages.2026-12-17.04-12-45.txt'
            log.write_text('\n'.join(stock), encoding='utf-8')
            self.assertEqual(runner.missing_art([log]), [('runner', 'pass', 'no model or picture missing|none')])
            log.write_text('\n'.join(stock + [
                'Using default RenderModel (rgm/rgo) for Art\\Models\\races\\allies\\soldiers\\paratrooper_engineer',
                'Using default texture for art\\ui\\ingame\\symbols\\unit_allied_devils_brigade_symbol',
                'Using default texture for art\\ui\\stonewall\\level_24']), encoding='utf-8')
            self.assertEqual(runner.missing_art([log]), [('runner', 'fail', 'no model or picture missing|'
                             'art\\models\\races\\allies\\soldiers\\paratrooper_engineer; art\\ui\\ingame\\symbols\\unit_allied_devils_brigade_symbol; '
                             'art\\ui\\stonewall\\level_24')])


class FatalErrorCheckTests(unittest.TestCase):
    """Every case run has the runner's check that the session's scarlog and AI log hold no fatal error."""

    def test_the_check_fails_with_every_fatal_line_and_passes_without_one(self):
        with tempfile.TemporaryDirectory(prefix='runtime-runner-test-') as folder:
            scarlog = Path(folder) / 'scarlog.2026-12-10.00-40-54.txt'
            scarlog.write_text('\n'.join(['Hedgefire-TEST|T120000|info|FATAL SCAR ERROR quoted by a case', '',
                                          SCAR_ERROR, 'Could not execute rule: Hedgefire_SmartRetreat_Tick', SCAR_PAUSED]),
                               encoding='utf-8')
            ailog = Path(folder) / 'ailog.2026-12-10.00-40-54.txt'
            ailog.write_text(AI_HEADER + AI_NOTE + '\n' + AI_ERROR + '\n', encoding='utf-8')
            warnings = Path(folder) / 'warnings.2026-12-10.00-40-54.txt'
            warnings.write_text('ERROR in a log that is not about scripts\n', encoding='utf-8')
            failed = runner.fatal_errors([scarlog, ailog, warnings])
            scarlog.write_text('Hedgefire-TEST|T120000|done|checks=1|failures=0|time=40\n', encoding='utf-8')
            ailog.write_text(AI_HEADER + AI_NOTE + '\n', encoding='utf-8')
            passed = runner.fatal_errors([scarlog, ailog, warnings])
        self.assertEqual([(source, kind) for source, kind, _ in failed], [('runner', 'fail')])
        name, detail = failed[0][2].split('|', 1)
        self.assertEqual(name, 'no fatal SCAR or AI error')
        self.assertEqual(detail.split('; '), [f'scarlog.2026-12-10.00-40-54.txt: {SCAR_ERROR}',
                                              f'scarlog.2026-12-10.00-40-54.txt: {SCAR_PAUSED}',
                                              f'ailog.2026-12-10.00-40-54.txt: {AI_ERROR}'])
        self.assertEqual(passed, [('runner', 'pass', 'no fatal SCAR or AI error|none')])


class ParseTests(unittest.TestCase):
    """Only this run's result lines count."""

    def test_lines_of_other_runs_are_ignored(self):
        with tempfile.TemporaryDirectory(prefix='runtime-runner-test-') as folder:
            log = Path(folder) / 'scarlog.txt'
            log.write_text('\n'.join([
                'Hedgefire-TEST|T110000|fail|left over from an earlier run|detail',
                'Hedgefire-TEST|T120000|pass|house: repair while on|gained 50 in 10 s',
                'other output',
                'Hedgefire-TEST|T120000|fail|bunker: repair stops|gained 3',
                'Hedgefire-TEST|T120000|done|checks=2|failures=1|time=40',
            ]), encoding='utf-8')
            lines = runner.parse('T120000', [log])
        self.assertEqual([kind for _, kind, _ in lines], ['pass', 'fail', 'done'])
        self.assertEqual(lines[1][2], 'bunker: repair stops|gained 3')


class ForbiddenTests(unittest.TestCase):
    """A text a case forbids in the game's own logs (TZ_ForbidLog) is a check of the run."""

    def test_a_forbidden_text_in_another_log_fails_and_an_absent_one_passes(self):
        with tempfile.TemporaryDirectory(prefix='runtime-runner-test-') as folder:
            scarlog = Path(folder) / 'scarlog.2026-12-07.10-00-00.txt'
            scarlog.write_text('\n'.join([
                'Hedgefire-TEST|T120000|forbid|unable to load action [weapons\\hit_mortar_heavy_',
                'Hedgefire-TEST|T120000|forbid|m1919_a6_ringout',
                'Hedgefire-TEST|T120000|done|checks=0|failures=0|time=40',
            ]), encoding='utf-8')
            art = Path(folder) / 'artmessages.2026-12-07.10-00-00.txt'
            art.write_text('\n'.join([
                'dca::ActionDatabase : unable to load action [trail].',
                'dca::ActionDatabase : Unable to load action [Weapons\\hit_mortar_heavy_dirt].',
                'dca::ActionDatabase : unable to load action [weapons\\hit_mortar_heavy_grass].',
            ]), encoding='utf-8')
            logs = [scarlog, art]
            checks = runner.forbidden(runner.parse('T120000', logs), logs)
        self.assertEqual([kind for _, kind, _ in checks], ['fail', 'pass'])
        self.assertIn('hit_mortar_heavy_dirt', checks[0][2])
        self.assertIn('hit_mortar_heavy_grass', checks[0][2])
        self.assertTrue(checks[1][2].startswith('no log holds m1919_a6_ringout'))

    def test_without_a_forbid_line_there_is_no_check(self):
        with tempfile.TemporaryDirectory(prefix='runtime-runner-test-') as folder:
            art = Path(folder) / 'artmessages.txt'
            art.write_text('dca::ActionDatabase : unable to load action [trail].', encoding='utf-8')
            self.assertEqual(runner.forbidden([], [art]), [])


class TeamsTests(unittest.TestCase):
    """An AI teammate on the tester's team needs a map with four starts (docs/runtime-testing.md)."""

    def test_ally_race_is_parsed_and_needs_four_starts(self):
        args = runner.parse_args(['smart_retreat', '--race', 'allies', '--enemy-race', 'axis', '--ally-race', 'allies_commonwealth'])
        self.assertEqual(args.ally_race, 'allies_commonwealth')
        self.assertEqual(runner.map_for(args), runner.TEAM_MAP)

    def test_no_ally_keeps_the_two_player_map(self):
        args = runner.parse_args(['smoke'])
        self.assertIsNone(args.ally_race)
        self.assertEqual(runner.map_for(args), '2p_argentan_crossroads')

    def test_an_explicit_map_wins(self):
        args = runner.parse_args(['smoke', '--map', '4p_linden', '--ally-race', 'axis'])
        self.assertEqual(runner.map_for(args), '4p_linden')

    def test_fields_carry_the_ally(self):
        fields = runner.launcher_fields('2p_x', 'allies', 'axis', 'T1', ally_race='axis_panzer_elite')
        self.assertEqual(fields['ALLY_RACE'], 'axis_panzer_elite')
        self.assertEqual(runner.launcher_fields('2p_x', 'allies', 'axis', 'T1')['ALLY_RACE'], '')
        self.assertEqual(runner.launcher_fields('2P_X', 'allies', 'axis', 'T1')['MAP'], '2p_x')


class OperationsMapTests(unittest.TestCase):
    """A Stonewall map: its places are filled as its lobby fills them, and the description it waits on is passed with Enter."""

    def test_only_an_operations_map_gets_the_lobbys_places(self):
        self.assertEqual(runner.launcher_fields('stonewall_dawnville', 'allies', 'axis', 'T1')['OPERATION'], 'true')
        self.assertEqual(runner.launcher_fields('2p_x', 'allies', 'axis', 'T1')['OPERATION'], 'false')

    def test_teammates_are_counted_only_with_a_race(self):
        self.assertEqual(runner.launcher_fields('stonewall_x', 'axis', 'allies', 'T1', ally_race='axis', allies=3)['ALLIES'], '3')
        self.assertEqual(runner.launcher_fields('stonewall_x', 'axis', 'allies', 'T1', allies=3)['ALLIES'], '0')
        self.assertEqual(runner.parse_args(['smoke']).allies, 1)


class DescriptionTests(unittest.TestCase):
    """The watcher of an Operations map presses Enter some seconds after the harness has loaded, and again until the case begins."""

    def watch(self, description, seconds):
        clock, pressed = [0.0], []
        with tempfile.TemporaryDirectory(prefix='runtime-runner-test-') as folder, \
                patch.object(runner, 'profile', return_value=Path(folder)), \
                patch.object(runner.time, 'monotonic', side_effect=lambda: clock[0]), \
                patch.object(runner, 'post_key', side_effect=lambda pid, key: pressed.append((clock[0], pid, key))):
            logs = Path(folder) / 'LogFiles'
            logs.mkdir()
            log = logs / 'scarlog.2026-12-26.10-00-00.txt'
            log.write_text('Starting SCAR...\n', encoding='utf-8')
            watcher = runner.SessionWatcher('T120000', Path(folder) / 'run', description)
            watcher.start(runner.datetime(2000, 1, 1, tzinfo=runner.timezone.utc))
            for second, line in seconds:
                clock[0] = float(second)
                if line:
                    with log.open('a', encoding='utf-8') as stream:
                        stream.write(f'Hedgefire-TEST|T120000|{line}\n')
                watcher.poll(4242)
        return pressed

    def test_enter_is_posted_until_the_case_begins(self):
        seconds = [(1, None), (5, 'info|harness loaded'), (10, None), (13.5, None), (20, None), (26, None), (27, 'info|start'), (60, None)]
        self.assertEqual(self.watch(True, seconds), [(13.5, 4242, 0x0D), (26.0, 4242, 0x0D)])

    def test_an_ordinary_map_is_left_alone(self):
        self.assertEqual(self.watch(False, [(5, 'info|harness loaded'), (30, None)]), [])


class GameOptionTests(unittest.TestCase):
    """--game-option ID=VALUE sets a lobby option through the front end's SetGameOption, whose id is
    the engine module's four-letter code (SLOC: starting location, 0 random, 1 fixed)."""

    def test_options_are_parsed_in_order(self):
        args = runner.parse_args(['smoke', '--game-option', 'SLOC=1', '--game-option', 'GSPD=2'])
        self.assertEqual(args.game_option, [('SLOC', 1), ('GSPD', 2)])
        self.assertEqual(runner.parse_args(['smoke']).game_option, [])

    def test_an_id_must_be_four_letters_and_a_value_a_whole_number(self):
        for bad in ('START=1', 'SLO=1', 'SL"C=1', 'SLOC=-1', 'SLOC=x', 'SLOC'):
            with self.assertRaises(SystemExit, msg=bad), contextlib.redirect_stderr(io.StringIO()):
                runner.parse_args(['smoke', '--game-option', bad])

    def test_fields_carry_the_options_as_lua_entries(self):
        fields = runner.launcher_fields('2p_x', 'allies', 'axis', 'T1', game_options=[('SLOC', 1), ('GSPD', 2)])
        self.assertEqual(fields['GAME_OPTIONS'], '{"SLOC", 1}, {"GSPD", 2}')
        self.assertEqual(runner.launcher_fields('2p_x', 'allies', 'axis', 'T1')['GAME_OPTIONS'], '')


class OptionsAndPlaybackTests(unittest.TestCase):
    """A case reads the run's lobby options from the command line (-hedgefire_options); a run can keep
    its recording (--record NAME) and play a recording back with the same case (--playback NAME),
    which fails when the game reports a sync error (docs/runtime-testing.md)."""

    def test_the_case_command_carries_the_options_without_spaces(self):
        command = runner.case_command('T1', 8, game_options=[('SLOC', 1), ('HFPC', 5)])
        self.assertEqual(command[command.index('-hedgefire_options') + 1], 'SLOC=1,HFPC=5')
        self.assertNotIn('-hedgefire_options', runner.case_command('T1', 8))

    def test_record_and_playback_names_are_plain_words(self):
        self.assertEqual(runner.parse_args(['smoke', '--record', 'options_1']).record, 'options_1')
        self.assertEqual(runner.parse_args(['smoke', '--playback', 'options_1']).playback, 'options_1')
        for bad in ('a b', 'a.rec', '../x', ''):
            with self.assertRaises(SystemExit, msg=bad), contextlib.redirect_stderr(io.StringIO()):
                runner.parse_args(['smoke', '--playback', bad])

    def test_a_playback_takes_its_options_from_the_recording(self):
        for extra in (['--game-option', 'SLOC=1'], ['--win-condition', 'zannihilate'], ['--record', 'x']):
            with self.assertRaises(SystemExit, msg=extra), contextlib.redirect_stderr(io.StringIO()):
                runner.parse_args(['smoke', '--playback', 'options_1', *extra])

    def test_fields_carry_the_playback(self):
        self.assertEqual(runner.launcher_fields('2p_x', 'allies', 'axis', 'T1', playback='options_1')['PLAYBACK'], 'options_1')
        self.assertEqual(runner.launcher_fields('2p_x', 'allies', 'axis', 'T1')['PLAYBACK'], '')

    def test_the_recording_is_kept_under_its_name(self):
        with tempfile.TemporaryDirectory(prefix='runtime-runner-test-') as folder:
            playback = Path(folder) / 'playback'
            playback.mkdir()
            (playback / 'temp.rec').write_bytes(b'recorded')
            with patch.object(runner, 'profile', return_value=Path(folder)):
                kept = runner.keep_recording('options_1')
            self.assertEqual(kept, playback / 'options_1.rec')
            self.assertEqual(kept.read_bytes(), b'recorded')

    def test_sync_errors_and_the_playback_start_are_found_in_the_logs(self):
        with tempfile.TemporaryDirectory(prefix='runtime-runner-test-') as folder:
            log = Path(folder) / 'warnings.txt'
            log.write_text('GAME -- Beginning playback playback:options_1.rec\n'
                           'REC -- SyncCmd Checksum Error - Frame=120  sync->checksum=0000ABCDm_nextChecksum=00001234\n',
                           encoding='utf-8')
            clean = Path(folder) / 'other.txt'
            clean.write_text('GAME -- Beginning playback playback:options_2.rec\nnothing else\n', encoding='utf-8')
            began, problems = runner.playback_report([log])
            self.assertTrue(began)
            self.assertEqual(len(problems), 1)
            self.assertIn('SyncCmd Checksum Error', problems[0])
            self.assertEqual(runner.playback_report([clean]), (True, []))
            self.assertEqual(runner.playback_report([]), (False, []))


class WinConditionTests(unittest.TestCase):
    """--win-condition NAME loads a win condition as the lobby's victory condition list does, through
    the front end's AddWinCondition, which takes a name; without it the game loads none."""

    def test_the_name_is_parsed_and_none_is_the_default(self):
        self.assertEqual(runner.parse_args(['smoke', '--win-condition', 'zannihilate']).win_condition, 'zannihilate')
        self.assertIsNone(runner.parse_args(['smoke']).win_condition)

    def test_a_name_is_one_plain_word(self):
        for bad in ('a"b', 'two words', '', 'x\\y'):
            with self.assertRaises(SystemExit, msg=bad), contextlib.redirect_stderr(io.StringIO()):
                runner.parse_args(['smoke', '--win-condition', bad])

    def test_fields_carry_the_win_condition(self):
        fields = runner.launcher_fields('2p_x', 'allies', 'axis', 'T1', win_condition='vptickerwin-annihilate')
        self.assertEqual(fields['WIN_CONDITION'], 'vptickerwin-annihilate')
        self.assertEqual(runner.launcher_fields('2p_x', 'allies', 'axis', 'T1')['WIN_CONDITION'], '')


class LanPlaybackTests(unittest.TestCase):
    """The recording of a LAN match goes through the match's own case again, and must tell the same."""

    def played(self, timeline, passed=True):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'profile/playback').mkdir(parents=True)
            (root / 'run').mkdir()
            (root / 'run' / runner.lan_match.RECORDING).write_bytes(b'the match')
            there = []
            def run(case, *_args, playback, part, **_options):
                there.append((case, part, (root / 'profile/playback' / f'{playback}.rec').read_bytes()))
                return {'run_id': 'R1', 'passed': passed, 'failures': [], 'playback': {'sync_errors': [] if passed else ['a sync error']}, 'timeline': [[1.0, line] for line in timeline]}
            match = {'scene': 'options', 'told': ['info|start', 'pass|closed|', 'done|1']}
            with patch.object(runner, 'profile', return_value=root / 'profile'), patch.object(runner, 'run', side_effect=run):
                checks = runner.play_back(match, root / 'run', runner.EXECUTABLE)
            self.assertEqual(there, [('lobby_options_match', 'playback', b'the match')])
            self.assertEqual(list((root / 'profile/playback').iterdir()), [], "nothing stays in the player's folder")
            return [check['ok'] for check in checks]

    def test_the_same_lines_pass(self):
        self.assertEqual(self.played(['info|harness loaded', 'info|start', 'clock|1', 'pass|closed|', 'done|1']), [True, True])

    def test_another_line_fails(self):
        self.assertEqual(self.played(['info|start', 'fail|closed|', 'done|1']), [True, False])

    def test_a_sync_error_fails(self):
        self.assertEqual(self.played(['info|start', 'pass|closed|', 'done|1'], passed=False), [False, True])


if __name__ == '__main__':
    unittest.main()
