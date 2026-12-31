"""Offline benchmark accounting and evidence boundary. No game, server or models."""
import json
import math
from pathlib import Path
import tempfile
import unittest

from tools.cognitive_report import p95, summarize
from tools.cognitive_selection import cases, index, rank
from tools.native_trust.observe_f1 import cadence, read_trace, recent


class Metrics(unittest.TestCase):
    def test_nearest_rank(self):
        self.assertEqual(p95(list(range(1, 101))), 95)
        self.assertIsNone(p95([]))
        self.assertEqual(p95([2, 1, 3]), 3)

    def test_interrupted_and_failed(self):
        self.assertTrue(summarize([dict(error='bad model')])['incomplete'])
        self.assertTrue(summarize([dict(skipped='headroom')])['incomplete'])
        row = dict(group='model', task='intent', i=0, elapsed=1, percent=100,
                   valid=True, correct=False, expected='hold', available=5000,
                   stats=dict(prompt_n=4, predicted_n=6, prompt_ms=40, predicted_ms=120))
        results = summarize([dict(group='model', load='model', seconds=3), row])
        self.assertTrue(results['incomplete'])
        self.assertEqual(results['prompt'], 100)
        self.assertEqual(results['generation'], 50)
        self.assertEqual(results['safe'], 0)

    def test_probes(self):
        items = list(cases())
        self.assertEqual(len(items), 90+96)
        self.assertEqual(len({text for _, _, text in items}), len(items))
        with self.assertRaises(ValueError):
            index(lambda texts: [[1, 2]])

    def test_invalid_and_ambiguous_similarity(self):
        bank = [('a', [0, 1]), ('b', [1, 0])]
        self.assertEqual(rank(bank, [1, 0]), ('b', 1, 1))
        self.assertEqual(rank(bank, [1, 1])[2], 0)
        with self.assertRaises(ValueError):
            rank(bank, [math.nan, 1])


class F1Observation(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.trace = Path(tmp.name) / 'trace'
        self.rows = [dict(schema='f1.roam.1', seq=i+1, tick_us=1000000*(i//2),
                          utc_ms=1000*(i//2+1), zone=100, master=1001,
                          master_xyz=[10, 4, -2], order=[11, 12], trust=11+i%2,
                          name=('kupipi', 'naji')[i%2], slot=i%2,
                          follow=(1001, 11)[i%2], after=[3*i%6, 4, 0], action='hold')
                     for i in range(4)]

    def write(self):
        self.trace.write_text(''.join(json.dumps(r)+'\n' for r in self.rows)+'{"seq":')

    def test_partial_tail_and_freshness(self):
        self.write()
        self.assertEqual(cadence(read_trace(self.trace))['p95'], 1)
        a, b = recent(self.trace, lambda: 2.5)
        self.assertEqual(a.separation, 3)
        self.assertEqual(b.state, 'native')
        for now in (1.99, 4):
            with self.assertRaises(ValueError):
                recent(self.trace, lambda: now)

    def test_scope_and_continuity(self):
        original = self.rows[-1]
        for bad in (dict(master=3), dict(name='unknown'), dict(zone=5),
                    dict(seq=6), dict(tick_us=1), dict(utc_ms=0)):
            self.rows[-1] = dict(original, **bad)
            self.write()
            with self.assertRaises(ValueError):
                recent(self.trace, lambda: 2.5)



class SubmissionTiming(unittest.TestCase):
    def test_late_authorization_cancels_input(self):
        from unittest.mock import Mock, patch
        from tools.native_trust import cognitive_f1 as f1
        trial = f1.Trial.__new__(f1.Trial)
        trial.window = ('42', '99')
        sample = Mock(mode=0, position=(1, 2, 3))
        trial.observe = Mock(return_value=(Mock(revision=7), sample))
        engine = Mock()
        proposal = Mock(choice='roles', spacing=3, expires=10)
        proposal.request.autonomous = False
        with patch.object(f1, 'verified_window', return_value=trial.window), \
                patch.object(f1.subprocess, 'check_output', return_value='42'), \
                patch.object(f1.subprocess, 'run') as run, \
                patch.object(f1.time, 'monotonic', return_value=9.95):
            with self.assertRaises(f1.Declined):
                trial.send(engine, proposal, sample)
        engine.authorize.assert_called_once()
        engine.feedback.assert_called_once_with(proposal, 'send_failed', 7)
        self.assertEqual([call.args[0][-1] for call in run.call_args_list], ['s', 'Escape'])


class PrivateService(unittest.TestCase):
    def test_embedding_order_and_corruption(self):
        from compainion_cognition.local import Local
        server = Local.__new__(Local)
        server.embeddings = True
        first = dict(index=0, embedding=[1, 2])
        second = dict(index=1, embedding=[3, 4])
        server._request = lambda *args: dict(data=[second, first])
        self.assertEqual(server.embed(['a','b']), [[1, 2], [3, 4]])
        for faulty in (dict(index=0, embedding=[1,2]), dict(index=1, embedding=[0,0]),
                       dict(index=1, embedding=[math.inf,1]), dict(index=1, embedding=[2])):
            server._request = lambda *args: dict(data=[first, faulty])
            with self.assertRaises(ValueError):
                server.embed(['a','b'])
        with self.assertRaises(ValueError):
            server.generate('test')

    def test_literal_objects_are_escaped(self):
        from compainion_cognition.local import Local
        server = Local.__new__(Local)
        server.embeddings = False
        def request(path, data, timeout):
            self.assertFalse(data['cache_prompt'])
            self.assertEqual(json.loads(json.loads(data['grammar'].split(' ::= ')[1])),
                             {'choice': 'a"b'})
            return {'choices':[{'message':{'content':'{}'}}], 'timings':{}}
        server._request = request
        self.assertEqual(server.generate('test', ['a"b'], literal=True), ('{}', {}))
        with self.assertRaises(ValueError):
            server.embed(['test'])
