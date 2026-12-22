"""Hawtsforyou Cure lifecycle tests. No credentials, game service or live socket."""
import contextlib
import io
import json
from pathlib import Path
import queue
import stat
import struct
import tempfile
import unittest
from unittest.mock import Mock, patch

import psms_ffxi_control_v1 as game
from compainion_capabilities.ffxi import shadow
from compainion_capabilities.ffxi.diagnostics import example
from compainion_capabilities.ffxi.live import CureCapture
from tests.capabilities.test_white_mage import synthetic
from tests.control.test_companion_gameplay import battle, member, message, position


class LiveCaptureTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / 'capture.jsonl'
        self.catalog = self.path.with_suffix('.catalog')
        self.profile = self.path.with_suffix('.profile')
        self.catalog.write_text(json.dumps(synthetic().export()))
        # A profile must not feed synthetic runtime permissions or statuses into observations.
        self.profile.write_text(json.dumps(example()))
        self.writer = CureCapture(self.path, self.profile, self.catalog)
        self.c = self.controller(self.writer)
        self.output = io.StringIO()
        redirect = contextlib.redirect_stdout(self.output)
        redirect.__enter__()
        self.addCleanup(redirect.__exit__, None, None, None)

    @staticmethod
    def controller(writer):
        c = game.Controls(1, spell_cast_times={1: ('Cure', 2)}, shadow=writer)
        c.dead = False
        c.pos, c.target = (0, 0, 0), 2
        c.party, c.party_observed_at = {1: 10, 2: 10}, 98
        c.names[2], c.indices[2] = b'exotaru', 4
        c.visible[2] = (4, 0, 0), 99
        c.vitals[1], c.vitals[2] = ((30, 26, 100, 100), 99), ((50, 0, 50, 0), 99)
        c.autoheal = c.follow = True
        return c

    def frame(self, payload, now, full=True):
        self.c.mark_cast_packet_sent(now)
        self.c._shadow('frame', now, packet=payload[0] if payload else None, full=full)

    def begin(self, full=True):
        self.frame(self.c.tick(1, 100), 100.25)
        self.frame(self.c.tick(2, 100.25), 100.5, full)

    def report(self):
        self.assertFalse(self.writer.failed)
        lines = self.path.read_text().splitlines()
        self.assertEqual(len(lines), self.writer.count)
        return shadow.summary(self.writer.bundle, map(json.loads, lines))

    def test_follow_release_and_transmitted_movement_are_separate(self):
        with self.writer:
            self.begin()
            self.c.receive(0x28, battle(target=3), 100.8)
            self.c.receive(0x28, battle(), 101)
            self.c.receive(0xdd, member(1, 30, 18, 70), 101.1)
            self.c.receive(0xdd, member(2, 95, 0, 0), 101.1)
            self.c.receive(13, position(2), 102.3)
            self.frame(self.c.tick(3, 102.5), 102.75)
            self.c.receive(13, position(4), 102.8)
            self.frame(self.c.tick(4, 103), 103.25)
        t = self.report()['trials'][0]
        self.assertEqual([e['stage'] for e in t['timeline']],
                         ['decision', 'movement_suspended', 'preparing', 'settle_sent', 'prepared', 'sent',
                          'server', 'casting_complete', 'hold_expired', 'follow_released',
                          'movement_resumed'])
        self.assertEqual(t['outcome'], 'confirmed')
        self.assertFalse(t['discrepancies'])
        self.assertEqual(t['timeline'][5]['state']['hold_remaining'], 2)
        self.assertEqual(t['timeline'][-1]['state']['elapsed'], 3.25)
        self.assertEqual(t['timeline'][4]['state']['position_age'], 1.25)
        self.assertNotIn('statuses', t['snapshot']['runtime']['facts'])
        self.assertEqual(t['snapshot']['runtime']['permissions'], {})
        self.assertIsNone(t['prediction']['executable'])
        self.assertTrue(t['snapshot']['character']['learned']['spell.cure'])
        self.assertEqual(stat.S_IMODE(self.path.stat().st_mode), 0o600)

    def test_timeout_does_not_invent_completion_or_resume(self):
        with self.writer:
            self.begin()
            self.c.tick(3, 108)
        t = self.report()['trials'][0]
        self.assertEqual(t['outcome'], 'unobserved')
        self.assertEqual([e['stage'] for e in t['timeline']][-2:], ['hold_expired', 'timeout'])

    def test_detects_early_transmitted_movement_without_requiring_release(self):
        with self.writer:
            self.begin()
            # Feed hypothetical movement evidence to the observer only.
            self.c._shadow('step', 101)
            self.c._shadow('frame', 101.25, packet=0x15, full=True)
        t = self.report()['trials'][0]
        self.assertEqual([d['code'] for d in t['discrepancies']], ['early_movement'])

    def test_late_server_result_after_hold_expiry(self):
        # A1 scoring control. Replay the same attempt before and after its result.
        with self.writer:
            self.begin()
            self.c.tick(3, 102.6)
            self.c.receive(0x28, battle(target=3), 102.8)
            self.c.receive(0x28, battle(), 103)

        events = [json.loads(line) for line in self.path.read_text().splitlines()]
        cut = next(i for i, event in enumerate(events) if event['stage'] == 'server')
        cropped = shadow.summary(self.writer.bundle, events[:cut])['trials'][0]
        complete = self.report()['trials'][0]
        self.assertEqual(cropped['timeline'][-1]['stage'], 'hold_expired')
        self.assertEqual(cropped['outcome'], 'unobserved')
        self.assertEqual(cropped['server'], [])
        self.assertEqual(cropped['sent_at'], complete['sent_at'])
        self.assertEqual(cropped['prediction'], complete['prediction'])
        self.assertIsNone(complete['prediction']['executable'])
        self.assertFalse(complete['discrepancies'])
        self.assertEqual([e['stage'] for e in complete['timeline']][-4:],
                         ['hold_expired', 'server', 'casting_complete', 'follow_released'])
        self.assertEqual(complete['outcome'], 'confirmed')
        self.assertEqual([e['message'] for e in complete['server']], [7])

    def test_rejected_cast_and_retry_have_independent_ids(self):
        with self.writer:
            self.begin()
            self.c.receive(0x29, message(34), 101)
            self.c.tick(3, 103)
            self.c.receive(0xdd, member(1, 30, 18, 70), 106)
            self.c.receive(0xdd, member(2, 40, 0, 0), 106)
            self.c.receive(13, position(), 106)
            self.frame(self.c.tick(4, 106), 106.25)
            self.frame(self.c.tick(5, 106.25), 106.5)
            self.c.receive(0x28, battle(), 107)
        sent = [t for t in self.report()['trials'] if t['sent_at']]
        self.assertEqual([t['outcome'] for t in sent], ['rejected', 'confirmed'])
        self.assertNotEqual(sent[0]['attempt_id'], sent[1]['attempt_id'])

    def test_partial_send_never_confirms(self):
        with self.writer:
            self.begin(False)
            self.c.receive(0x28, battle(), 101)
        report = self.report()
        self.assertEqual(report['sends'], 0)
        self.assertEqual(report['trials'][0]['timeline'][-1]['stage'], 'send_failed')

    def test_decline_during_cast_preserves_server_correlation(self):
        with self.writer:
            self.begin()
            self.c.request_cure(7, 100.6)
            self.c.receive(0x29, message(16), 101)
            self.c.receive(0x29, message(34), 101.1)
        t, declined = self.report()['trials']
        self.assertEqual(t['outcome'], 'rejected')
        self.assertEqual(len(t['server']), 2)
        self.assertFalse(declined['selected'])
        self.assertIsNone(declined['sent_at'])

    def test_stale_automatic_preparation_cancels(self):
        with self.writer:
            self.frame(self.c.tick(1, 101.9), 102.1)
            self.c.tick(2, 102.2)
        t = self.report()['trials'][0]
        self.assertIsNone(t['sent_at'])
        self.assertEqual(t['timeline'][-1]['stage'], 'cancelled')
        self.assertGreater(t['timeline'][-1]['state']['position_age'], 3)

    def test_manual_no_follow_and_sanitized_rejection(self):
        self.c.follow = self.c.autoheal = False
        self.c.pos = (12000, 0, 0)
        self.c.visible[2] = (12004, 0, 0), 99
        with self.writer:
            self.frame(self.c.tick(1, 100, '/cure Exotaru'), 100.25)
            self.frame(self.c.tick(2, 100.25), 100.5)
            self.c.receive(0x29, message(71) + b'PRIVATE', 101)
            self.c.tick(3, 103)
        t = self.report()['trials'][0]
        self.assertEqual(t['reason'], 'manual')
        self.assertEqual(t['outcome'], 'rejected')
        self.assertFalse(any(e['stage'].startswith('movement') for e in t['timeline']))
        self.assertEqual(t['timeline'][0]['state']['distance'], 4)
        self.assertEqual(t['snapshot']['runtime']['facts']['position'], [0, 0, 0])
        for word in ('PRIVATE', '/cure', 'Hawtsforyou'):
            self.assertNotIn(word, self.path.read_text())

    def test_command_capture_records_recognition_and_autorest_without_input(self):
        self.c.receive(0xdf, struct.pack("<III4xHBB16x", 1, 100, 2, 3, 100, 7), 100)
        command = "/autorest on\n"
        with self.writer:
            self.c.tick(1, 100, command)
        report = self.report()
        self.assertEqual(len(report['commands']), 1)
        event = report['commands'][0]
        self.assertTrue(event['recognized'])
        self.assertTrue(event['state']['autorest'])
        self.assertTrue(event['state']['recovering'])
        self.assertNotIn(command.strip(), self.path.read_text())

    def test_unknown_command_capture_is_redacted_and_does_not_enable_autorest(self):
        command = "/unknown-command PRIVATE-CREDENTIAL-LIKE-TEXT\n"
        with self.writer:
            self.c.tick(1, 100, command)
        report = self.report()
        self.assertEqual(len(report['commands']), 1)
        event = report['commands'][0]
        self.assertFalse(event['recognized'])
        self.assertFalse(event['state']['autorest'])
        self.assertNotIn('PRIVATE-CREDENTIAL-LIKE-TEXT', self.path.read_text())
        self.assertNotIn('PRIVATE-CREDENTIAL-LIKE-TEXT', self.output.getvalue())

    def test_position_diagnostics_capture_sanitized_request_update_and_gate_timing(self):
        self.c.visible[2] = ((4.0, 0.0, 0.0), 96.0)
        self.c.position_refresh_at = 98.0
        with self.writer:
            self.assertEqual(self.c.refresh_observations(1, 100.0)[0], 0x16)
            self.c.receive(13, position(5), 100.1)
            self.c._position_gate('follow', 100.1)
        report = self.report()
        by_stage = {event['stage']: event for event in report['diagnostics']}
        self.assertIn('position_request', by_stage)
        self.assertEqual(by_stage['position_request']['diagnostic']['age'], 4.0)
        self.assertTrue(by_stage['position_update']['diagnostic']['accepted'])
        self.assertGreaterEqual(by_stage['position_update']['diagnostic']['processing_ms'], 0)
        self.assertEqual(by_stage['position_gate']['diagnostic'],
                         {'context': 'follow', 'reason': 'usable', 'age': 0.0})
        for event in report['diagnostics']:
            self.assertEqual(set(event['diagnostic']) & {'coordinates', 'uid', 'raw'}, set())

    def test_vitals_capture_times_snapshot_and_immediate_mp_threshold_recognition(self):
        self.c.autorest = True
        self.c.vitals[1] = (self.c.vitals[1][0], 89.0)
        self.c.vitals[2] = (self.c.vitals[2][0], 89.0)
        self.c.party_refresh_at = 94.0
        with self.writer:
            self.assertEqual(self.c.refresh_observations(1, 100.0)[0], 0x76)
            self.c.casting = (2, 99.0)
            self.c.receive(0xdf, struct.pack('<III4xHBB16x', 1, 100, 7, 3, 100, 27), 100.1)
            self.c.tick(2, 100.1)
        diagnostics = self.report()['diagnostics']
        by_stage = {event['stage']: event['diagnostic'] for event in diagnostics}
        self.assertEqual(by_stage['vitals_request']['reason'], 'party_or_vitals_refresh_due')
        self.assertEqual(by_stage['vitals_request']['own_age'], 11.0)
        self.assertEqual(by_stage['vitals_update']['source_kind'], 0xdf)
        self.assertTrue(by_stage['vitals_update']['own'])
        self.assertEqual(by_stage['vitals_update']['mp'], 7)
        self.assertEqual(by_stage['mp_threshold']['mp'], 7)
        self.assertLess(by_stage['mp_threshold']['vitals_age'], 0.01)
        self.assertTrue(self.c.casting)  # recognition does not bypass the cast hold

    def test_version_one_capture_remains_replayable(self):
        legacy = next(shadow.example_events())
        legacy['version'] = 1
        legacy['snapshot']['runtime']['facts'].pop('statuses', None)
        self.assertEqual(shadow.summary(self.writer.bundle, [legacy])['trials'][0]['key'],
                         'spell.cure')

    def test_overflow_does_not_change_gameplay(self):
        baseline = self.controller(None)
        with self.writer, patch.object(self.writer.events, 'put_nowait', side_effect=queue.Full), \
                patch.object(game.time, 'time', return_value=100):
            for seq, now in ((1, 100), (2, 100.25)):
                self.assertEqual(self.c.tick(seq, now), baseline.tick(seq, now))
        self.assertTrue(self.writer.failed)
        self.assertEqual(self.c.casting, baseline.casting)
        self.assertEqual(self.c.follow, baseline.follow)

    def test_missing_timing_or_ko_cannot_resume_follow(self):
        self.c.spell_cast_times = {}
        with self.writer:
            self.begin()
            self.c.receive(0x28, battle(), 101)
            self.c.tick(3, 105)
            self.c.death_state(True, 106)
        t = self.report()['trials'][0]
        self.assertTrue(t['timeline'][5]['state']['timing_missing'])
        self.assertFalse(any(e['stage'] == 'follow_released' for e in t['timeline']))

    def test_launch_options_and_exclusive_creation(self):
        args = ['controller', '--enter', 'Hawtsforyou', '--party', '--shadow-capture',
                str(self.path), '--shadow-profile', str(self.profile)]
        with patch.object(game.sys, 'argv', args), patch.object(game, '_run') as run, \
                patch('compainion_capabilities.ffxi.live.load', return_value=self.writer.bundle):
            game.main()
            self.assertTrue(run.call_args.args[0].party)
            self.assertIsInstance(run.call_args.args[1], CureCapture)
            with self.assertRaises(game.Failure):
                game.main()
            run.assert_called_once()

    def test_actual_visit_send_boundary_and_identical_payloads(self):
        def visit(writer):
            c = self.controller(writer)
            payloads = []
            udp = Mock()
            udp.send.side_effect = lambda request: payloads.append(request) or len(request)
            udp.recv.side_effect = [struct.pack('<HH', i, i) + bytes(50) for i in range(1, 6)]
            packets = [[(10, struct.pack('<I', 1) + bytes(16))], [(8, b'')], [],
                       [(0x28, battle())], [(11, bytes([1]))]]
            with contextlib.ExitStack() as stack:
                for name, value in dict(Controls=Mock(return_value=c), UnixControlServer=Mock(),
                                        default_socket_path=Mock(), messages=Mock(side_effect=packets),
                                        frame=lambda seq, ack, payload, codec: payload,
                                        unpack_map=Mock(), zone_login=Mock(return_value=b'login'),
                                        time=Mock(monotonic=Mock(return_value=100),
                                                  time=Mock(return_value=100))).items():
                    stack.enter_context(patch.object(game, name, value))
                stack.enter_context(patch.object(game.sys.stdin, 'isatty', return_value=False))
                sock = stack.enter_context(patch.object(game.socket, 'socket'))
                sock.return_value.__enter__.return_value = udp
                game.visit(1234, 1, 'Hawtsforyou', Mock(), {}, 0, shadow=writer)
            return payloads
        baseline = visit(None)
        with self.writer, patch.object(shadow, 'resolve', side_effect=AssertionError):
            self.assertEqual(visit(self.writer), baseline)
        self.assertEqual(baseline[3][0], 0x1a)
        report = self.report()
        self.assertEqual(report['trials'][0]['outcome'], 'confirmed')
        self.assertGreaterEqual(sum(e['stage'] == 'map_send' for e in report['diagnostics']), 1)
        self.assertGreaterEqual(sum(e['stage'] == 'map_reply' for e in report['diagnostics']), 1)
