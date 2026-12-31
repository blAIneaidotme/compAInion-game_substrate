"""Read-only replay of the private governed-05 cognition run. Pass the F1 root."""
import hashlib
from itertools import islice
import json
from pathlib import Path
import sqlite3
import sys
import unittest

from tools.native_trust.check_governed import report
from tools.native_trust.observe_f1 import sample


class CognitiveRun(unittest.TestCase):
    def test_model_to_observed_outcome(self):
        self.check_trial('05.sqlite', 234,
                         '87eb57de875c80e9e76a732d72fa9fca4ea96674eb495fb284fd59df78877f76',
                         '6d09de61fd8ddb82cc3f145342212c075dcd317ac625cf1653b944e1dc6a92a6',
                         [(1, 0), (27, 0), (205, 63), (231, 55)], strict_send=False)

    def test_submission_margin(self):
        self.check_trial('05-margin.sqlite', 1408,
                         'c7920098feea4b41ff849f389a7faaccf88c169706e103b2a962bc8035ea3a4c',
                         '28fc1220c6394fd53a9bba0910bbf1597293bc9292ba3ed1b555dc7f1ff8f213',
                         [(1, 0), (27, 0), (205, 63), (231, 55), (1381, 63), (1405, 55)],
                         strict_send=True)

    def check_trial(self, name, count, trace_hash, ledger_hash, transitions, *, strict_send):
        root = Path(sys.argv[1]).resolve()
        trace = root / 'traces/cgs-f1-governed-05-20261231T000801Z.jsonl'
        ledger = root / 'governed-05/evidence' / name
        with trace.open('rb') as stream:
            lines = list(islice(stream, count))
        self.assertEqual(hashlib.sha256(b''.join(lines)).hexdigest(), trace_hash)
        self.assertEqual(hashlib.sha256(ledger.read_bytes()).hexdigest(), ledger_hash)
        segments = list(report(lines))
        self.assertEqual([(s['start'], s['code']) for s in segments], transitions)
        rows = list(map(json.loads, lines))
        db = sqlite3.connect(ledger.as_uri() + '?mode=ro&immutable=1', uri=True)
        self.addCleanup(db.close)
        operations = {}
        for op, owner, state, at, details in db.execute(
                'SELECT operation,owner,state,at,detail FROM event ORDER BY id'):
            operations.setdefault(op, {})[state] = (owner, at, json.loads(details))
        requests = [events for events in operations.values() if 'received' in events]
        self.assertEqual(len(requests), 3)
        suggestion, *actions = requests
        self.assertEqual(list(suggestion), ['received', 'suggested'])
        self.assertTrue(suggestion['received'][2]['autonomous'])
        self.assertEqual(suggestion['suggested'][2]['choice'], 'roles')
        for events, choice, code, slots in zip(actions, ('roles', 'spread'), (63, 55),
                                               ([1, 0], [0, 1]), strict=True):
            self.assertEqual(list(events), ['received', 'validated', 'authorized', 'sent', 'confirmed'])
            self.assertEqual({owner for owner, _, _ in events.values()}, {'guard'})
            self.assertFalse(events['received'][2]['autonomous'])
            self.assertEqual(events['validated'][2], dict(choice=choice, spacing=code % 10,
                             model='nomic-embed-text-v1.5.Q4_K_M.gguf'))
            start, grant, sent, end = (events[k][2]['revision'] for k in
                                       ('received', 'authorized', 'sent', 'confirmed'))
            self.assertLessEqual(start, grant)
            self.assertEqual(grant, sent)
            self.assertLess(sent, end - 2)
            before = sample(rows[start-2:start])
            self.assertNotEqual(before.mode, code)
            times = [at for _, at, _ in events.values()]
            self.assertEqual(times, sorted(times))
            self.assertLessEqual(before.stamp, times[0])
            self.assertLessEqual(events['authorized'][1] - before.stamp, 2)
            # Both original authorizations preceded expiry. Both tool returns were late.
            if strict_send:
                self.assertLessEqual(events['sent'][1] - before.stamp, 2)
            else:
                self.assertGreater(events['sent'][1] - before.stamp, 2)
            self.assertTrue(any(r['action'] == 'follow' for r in rows[sent:end]))
            for n in (end-2, end):
                pair = rows[n-2:n]
                outcome = sample(pair)
                self.assertEqual(outcome.roster, before.roster)
                self.assertEqual(outcome.position, before.position)
                self.assertGreater(outcome.stamp, events['sent'][1])
                self.assertLessEqual(outcome.stamp, events['confirmed'][1])
                self.assertEqual((outcome.state, outcome.mode), ('settled', code))
                self.assertEqual([r['slot'] for r in pair], slots)
                self.assertLess(outcome.error, .001)
                self.assertAlmostEqual(outcome.separation, code % 10, delta=.001)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Pass the private F1 root')
    unittest.main(argv=sys.argv[:1])
