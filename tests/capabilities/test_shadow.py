import contextlib
import io
import json
import unittest
from unittest.mock import patch

from compainion_capabilities.ffxi import shadow
from compainion_capabilities.ffxi.diagnostics import snapshot
from compainion_capabilities.ffxi.extract import DEFAULT_ROOT, build
from compainion_capabilities.ffxi.observations import cure_evidence, sanitize
from compainion_capabilities.ffxi.resolve import resolve
from tests.control.test_companion_gameplay import battle, message


@unittest.skipUnless((DEFAULT_ROOT / 'data/spells.yaml').exists(), 'Local pinned FFXI source required')
class ShadowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = build()

    def setUp(self):
        self.idle, self.d, self.sent, self.reject = shadow.example_events()
        self.runtime = self.d['snapshot']['runtime']
        self.success = dict(self.reject, **cure_evidence(0x28, battle(), 1, 2))

    def trial(self, *events):
        return shadow.compare(self.b, [self.d, *events])[0]

    @staticmethod
    def codes(t):
        return [issue['code'] for issue in t['discrepancies']]

    def test_tactics_and_incomplete_capture(self):
        trial = shadow.compare(self.b, [self.idle])[0]
        self.assertTrue(trial['prediction']['executable'])
        self.assertFalse(trial['selected'])
        self.assertEqual(trial['discrepancies'], [])
        for t in (self.trial(), self.trial(self.sent)):
            self.assertEqual(t['outcome'], 'unobserved')
            self.assertFalse(t['discrepancies'])

    def test_confirmation_requires_server_evidence(self):
        self.sent['result'] = 'confirmed'
        self.assertEqual(self.trial(self.sent)['outcome'], 'unobserved')
        self.assertEqual(self.trial(self.sent, self.success)['outcome'], 'confirmed')
        unknown = dict(self.success, message=42, result='confirmed')
        self.assertEqual(self.trial(self.sent, unknown)['outcome'], 'unknown')
        with self.assertRaises(ValueError):
            self.trial(self.sent, dict(self.reject, evidence='client_log'))

    def test_outcome_comparison_and_timestamps(self):
        t = self.trial(self.sent, self.reject)
        self.assertEqual(self.codes(t), ['unexpected_rejection'])
        self.assertEqual(t['discrepancies'][0]['at'], t['server'][0]['at'])
        self.runtime['facts']['mp'] = 7
        t = self.trial(self.sent, self.success)
        self.assertEqual(self.codes(t), ['gate_disagreement', 'unexpected_send', 'unexpected_success'])
        self.assertEqual(t['snapshot']['runtime']['facts']['mp'], 7)
        self.assertIn('MP requires 8', t['prediction']['blockers'][0])

    def test_controller_restrictions_are_separate_from_server_mechanics(self):
        self.runtime['target']['position_age'] = 3.01
        self.d.update(gate=False, selected=False)
        t = self.trial(self.sent, self.success)
        self.assertTrue(t['prediction']['available'])
        self.assertFalse(t['prediction']['executable'])
        self.assertEqual(self.codes(t), ['send_after_decline', 'unexpected_send'])

    def test_unknown_evidence_does_not_prove_disagreement(self):
        del self.runtime['facts']['mp']
        t = self.trial(self.sent, self.reject)
        self.assertIsNone(t['prediction']['executable'])
        self.assertIsNone(t['prediction']['available'])
        self.assertFalse(t['discrepancies'])

    def test_correlated_interruption_and_conflict(self):
        interrupt = battle(category=8, action=0x68777073, target=1, amount=1)
        interrupted = dict(self.reject, **cure_evidence(0x28, interrupt, 1, 2))
        self.assertEqual(self.trial(self.sent, interrupted)['outcome'], 'interrupted')
        self.assertFalse(self.trial(self.sent, interrupted)['discrepancies'])
        self.assertEqual(self.codes(self.trial(self.sent, interrupted, self.reject)), ['unexpected_rejection'])
        self.assertEqual(self.codes(self.trial(self.sent, self.success, self.reject)), ['conflicting_results'])

    def test_packet_filters_reject_unrelated_outcomes(self):
        for body in (battle(action=2), battle(target=3), battle(category=8), b''):
            self.assertIsNone(cure_evidence(0x28, body, 1, 2))
        for body in (message(34, actor=2), message(34, target=3), message(71, target=1),
                     message(34, param=2), message(500), b''):
            self.assertIsNone(cure_evidence(0x29, body, 1, 2))
        self.assertEqual(cure_evidence(0x29, message(34), 1, 2),
                         dict(evidence='battle_message', message=34))

    def test_invalid_order_duplicates_and_revision(self):
        for events in ([self.sent], [self.d, self.d], [self.d, self.success],
                       [self.d, self.sent, self.sent], [self.d, dict(self.sent, attempt_id=3)],
                       [self.d, dict(self.sent, key='spell.dia')],
                       [self.d, self.sent, dict(self.reject, at=self.idle['at'])],
                       [dict(self.d, at='today')], [dict(self.d, revision='wrong')],
                       [dict(self.d, gate='yes')], [dict(self.d, version=True)]):
            with self.assertRaises(ValueError):
                shadow.compare(self.b, events)

    def test_sanitization_is_idempotent_and_preserves_prediction(self):
        self.d.update(reason='PRIVATE', extra='PRIVATE')
        self.d['snapshot']['character'].update(source='PRIVATE', name='PRIVATE')
        self.runtime.update(source='PRIVATE')
        self.runtime['facts'].update(extra='PRIVATE', position=[1000, 12, 10],
                                     supported_methods=['PRIVATE', 'Controls.request_cure'])
        self.runtime['target'].update(position=[1004, 12, 10], extra='PRIVATE')
        cleaned = sanitize(self.b, self.d)
        self.assertNotIn('PRIVATE', json.dumps(cleaned))
        self.assertEqual(sanitize(self.b, cleaned), cleaned)
        self.assertEqual(cleaned['snapshot']['runtime']['target']['position'], [4, 0, 0])
        self.assertEqual(resolve(self.b, *snapshot(self.d['snapshot']), 'spell.cure'),
                         resolve(self.b, *snapshot(cleaned['snapshot']), 'spell.cure'))
        self.runtime['facts']['statuses'] = ['PRIVATE']
        trial = self.trial()
        self.assertNotIn('PRIVATE', json.dumps(trial))
        self.assertIsNone(trial['prediction']['available'])

    def test_sanitized_snapshots_retain_all_active_whm_decisions(self):
        for k, entry in self.b.catalog.entries.items():
            if entry.action:
                event = dict(self.d, key=k)
                cleaned = sanitize(self.b, event)
                self.assertEqual(resolve(self.b, *snapshot(event['snapshot']), k),
                                 resolve(self.b, *snapshot(cleaned['snapshot']), k), k)

    def test_controller_gate_replay_uses_independent_observations(self):
        from psms_ffxi_control_v1 import Controls
        c = Controls(1, spell_cast_times={1: ('Cure', 2)})
        c.dead, c.target, c.pos = False, 2, (0, 0, 0)
        c.party, c.party_observed_at = {1: 10, 2: 10}, 98
        c.names[2], c.indices[2] = b'exotaru', 4
        c.vitals[1], c.vitals[2] = ((30, 26, 100, 100), 99), ((50, 0, 50, 0), 99)
        for age, hold, recast, moving in ((3, 0, 0, False), (3.001, 0, 0, False),
                                          (1, 1, 0, False), (1, 0, .01, False),
                                          (1, 0, 0, True)):
            c.visible[2] = (4, 0, 0), 100 - age
            c.cast_wait_until, c.cure_ready = 100 + hold, 100 + recast
            self.runtime['target']['position_age'] = age
            self.runtime['facts'].update(controller_ready=not hold, moving=moving)
            self.runtime['cooldowns']['spell.cure'] = recast
            self.d['gate'] = c.cure_blocker(100) is None
            self.d['selected'] = None
            self.assertEqual(self.codes(self.trial()), ['gate_disagreement'] if moving else [])

    def test_cli_pipeline_is_detached_and_deterministic(self):
        def run(args, data=''):
            with patch.object(shadow, 'build', return_value=self.b), patch('sys.stdin', io.StringIO(data)), \
                    contextlib.redirect_stdout(io.StringIO()) as out:
                shadow.main(args)
                return out.getvalue()
        with patch('socket.socket', side_effect=AssertionError('Unexpected socket')), \
                patch('builtins.open', side_effect=AssertionError('Unexpected file access')):
            trace = run(['example'])
            self.assertEqual(run(['capture'], trace), trace)
            report = json.loads(run(['replay', '--json'], trace))
            self.assertEqual(report['discrepancies'], 1)
            self.assertEqual(report['sends'], 1)
            self.assertIn('unexpected_rejection', run(['replay'], trace))
        with contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit):
            run(['capture'], 'PRIVATE')
        self.assertNotIn('PRIVATE', err.getvalue())
