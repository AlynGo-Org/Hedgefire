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

    def test_retry_cannot_cover_a_lan_process_loss_or_desync(self):
        run = Run('--lan plain --stonewall leave', 300, alone=True)
        results = Results(self.root / 'tests.json', 'one')
        (self.root / 'campaign.json').write_text(json.dumps({'passed': True, 'payload_digest': 'one', 'run_id': 'campaign-1'}))
        results.add(run, {'passed': True, 'run_id': 'second', 'failures': [],
                          'first_try': {'passed': False, 'run_id': 'first', 'failures': ['not passed']}})
        good = {'mode': 'plain', 'failure': None, 'checks': [{'name': "no sync error in the host's log", 'ok': True}]}
        for bad in ({'failure': "the host's game ended by itself (exit code 0xfffffffd)"},
                    {'checks': [{'name': "no sync error in the guest's log", 'ok': False}]},
                    {'crash_reporters_closed': 1}):
            with self.subTest(bad=bad), patch.object(flow, 'record_of', side_effect=lambda r: {**good, **bad} if r.get('run_id') == 'first' else good):
                with self.assertRaisesRegex(ValueError, '1 failed'):
                    flow.require_tests([run], results, self.root)
        self.assertFalse(flow.unsafe(good))
        self.assertFalse(flow.unsafe({**good, 'checks': [{'name': 'pace', 'ok': False}]}))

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

    def test_only_reviewed_completed_gameplay_assertions_can_go_into_the_notes(self):
        run = Run('ai_orders --enemy-race axis_panzer_elite', 12)
        errors = ['a trap: set|timed out after 150 s']
        previous = {'run_id': 'a', 'failures': errors, 'passed': False}
        outcome = {'run_id': 'b', 'failures': errors, 'passed': False, 'first_try': previous}
        lines = ['fail|' + errors[0], 'done|checks=184|failures=1|time=2550', 'pass|no fatal SCAR or AI error|none',
                 'pass|no model or picture missing|none']
        detail = {'case': 'ai_orders', 'status': 'exited', 'exit_code': 0, 'lines': lines}
        first = {**detail, **previous}
        last = {**detail, **outcome}
        review = {'note': 'The AI can miss a trap.', 'card': 'TASK-16', 'run_id': 'b', 'failures': errors,
                  'first_id': 'a', 'first_failures': errors}
        with patch.object(flow, 'record_of', return_value=first):
            self.assertTrue(flow.nonfatal_gameplay(run, outcome, last, review))
            for change in ({'case': 'smoke'}, {'lines': []}, {'fatal_error': 'error'}, {'exit_code': 1},
                           {'status': 'timeout'}, {'lines': lines[:-1]}, {'startup_crashes': 1},
                           {'lines': ['fail|something else', *lines]}, {'run_id': 'other'}):
                self.assertFalse(flow.nonfatal_gameplay(run, outcome, {**last, **change}, review))
            for change in ({'first_id': 'other'}, {'first_failures': []}, {'note': ''}, {'failures': ['another']}):
                self.assertFalse(flow.nonfatal_gameplay(run, outcome, last, {**review, **change}))
            for name in ('--boots 20', '--lan plain', 'smoke', 'map_loads --map test'):
                self.assertFalse(flow.nonfatal_gameplay(Run(name, 1), outcome, last, review))
        with patch.object(flow, 'record_of', return_value={**first, 'exit_code': 1}):
            self.assertFalse(flow.nonfatal_gameplay(run, outcome, last, review))

    def test_only_reviewed_findings_match_their_cards(self):
        for line, card, failure in (
                ('ai_defences --race axis --enemy-race allies', 'TASK-23', 'allied_armor: the AI puts up heavy_mine|never'),
                ('ai_orders --race axis --enemy-race allies_commonwealth --part officers --win-condition zannihilate',
                 'TASK-24', 'gathering: runs|timed out after 90 s'),
                ('garrison_occupants --game-option SLOC=1', 'TASK-25',
                 "D: aboard a half-track a rifleman's sight stays his ground sight|35.0 m aboard, 55.0 m on the ground"),
                ('veterancy_five_ranks', 'TASK-26', 'Sherman rank 5 sight 52.5|82.5'),
                ('veterancy_five_ranks --race axis', 'TASK-26', 'Panzer IV rank 5 sight 52.5|82.5'),
                ('sniper_spotter --game-option SLOC=1', 'TASK-21', 'H: the bonus gone (sight 70 m)|127.0 m'),
                ('stonewall_allies --map stonewall_urban_battle --ally-race allies --speed 4', 'TASK-22',
                 'back at the posts|timed out after 100 s'),
                ('game_options --race axis_panzer_elite --enemy-race allies_commonwealth --game-option HFCM=1 '
                 '--game-option HFIN=2 --game-option HFIO=1 --game-option HFPC=5 --game-option HFRS=3 '
                 '--game-option SLOC=1 --win-condition zannihilate', 'TASK-20',
                 'the AI makes no infantry beyond what it had queued|3 made, 0 queued'),
                ('company_commanders_ai --enemy-race axis_panzer_elite --part pe_tank_destroyer', 'TASK-18',
                 'the AI calls in what a node opens|0 squads, 0 fires'),
                ('defences --race axis --enemy-race allies', 'TASK-19',
                 'Defensive Doctrine: pak38_gun_nest by halftrack_squad_pzb41, its fire|timed out after 100 s')):
            run = Run(line, 100)
            for why in (failure, 'another check|failed'):
                evidence = {'case': line.split()[0], 'status': 'exited', 'exit_code': 0, 'passed': False, 'failures': [why],
                            'lines': ['fail|' + why, 'done|checks=4|failures=1|time=60', 'pass|no fatal SCAR or AI error|none',
                                      'pass|no model or picture missing|none']}
                first = {**evidence, 'run_id': 'a'}
                last = {**evidence, 'run_id': 'b', 'first_try': first}
                review = {'note': 'On the board.', 'card': card, 'run_id': 'b', 'first_id': 'a',
                          'first_failures': [why], 'failures': [why]}
                with patch.object(flow, 'record_of', return_value=first):
                    self.assertEqual(flow.nonfatal_gameplay(run, last, last, review), why == failure)
                    self.assertFalse(flow.nonfatal_gameplay(run, last, last, {**review, 'card': 'TASK-42'}))
                    self.assertFalse(flow.nonfatal_gameplay(Run(line + ' --speed 1', 100), last, last, review))

    def test_only_the_runner_closing_the_finished_stonewall_game_is_expected(self):
        record = {'case': 'stonewall_end', 'status': 'exited', 'exit_code': 1, 'passed': True,
                  'lines': ['done|checks=3|failures=0|time=11.875', 'close|8'],
                  'attempts': [{'closed_by_case': True, 'exit_code': 1}]}
        self.assertFalse(flow.unsafe(record))
        for edit in ({'case': 'smoke'}, {'status': 'timeout'}, {'fatal_error': 'error'}, {'startup_crashes': 1},
                     {'attempts': []}, {'lines': []}, {'lines': ['close|8']}, {'passed': False}, {'exit_code': 4294967293}):
            self.assertTrue(flow.unsafe({**record, **edit}))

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
