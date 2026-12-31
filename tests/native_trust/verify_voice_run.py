"""Read-only replay of the first reviewed Spread outcome on isolated F1 map 06.

The ledger starts after UI review. Neither speech nor the click is replayed.
"""
import hashlib
from itertools import islice
import json
from pathlib import Path
import sqlite3
import sys
import unittest

from tools.native_trust.check_governed import report
from tools.native_trust.observe_f1 import sample


class VoiceRun(unittest.TestCase):
    def test_reviewed_spread(self):
        root = Path(sys.argv[1]).resolve()
        ledger = root / 'governed-06/evidence/first-confirmation.sqlite'
        trace = root / 'traces/cgs-f1-governed-06-20261231T025305Z.jsonl'
        with trace.open('rb') as stream:
            lines = list(islice(stream, 1758))
        self.assertEqual(hashlib.sha256(b''.join(lines)).hexdigest(),
                         '08344f3fbe06e8aa2b5cb7b02afdc3f64ae7452240e474737338a189e8e6305d')
        self.assertEqual(hashlib.sha256(ledger.read_bytes()).hexdigest(),
                         '7e9f80743a86c0bbf31823ca7d98ed952a164937f92ca7180903fa684a5a33f9')
        self.assertEqual([(s['start'], s['code']) for s in report(lines)],
                         [(1, 0), (27, 0), (1755, 55)])

        db = sqlite3.connect(ledger.as_uri() + '?mode=ro&immutable=1', uri=True)
        self.addCleanup(db.close)
        events = list(db.execute('SELECT operation, owner, state, at, detail FROM event ORDER BY id'))
        self.assertEqual([e[2] for e in events], [
            'received', 'reserved', 'measured', 'validated', 'authorized', 'sent', 'confirmed'])
        self.assertEqual({e[1] for e in events}, {'guard'})
        action, inference = events[0][0], events[1][0]
        self.assertNotEqual(action, inference)
        self.assertEqual([e[0] for e in events], [action, inference, inference] + [action] * 4)
        times = [e[3] for e in events]
        self.assertEqual(times, sorted(times))
        details = {e[2]: json.loads(e[4]) for e in events}
        self.assertEqual(details['received'], dict(revision=1746, autonomous=False))
        self.assertEqual(details['validated'], dict(choice='spread', spacing=5,
                         model='nomic-embed-text-v1.5.Q4_K_M.gguf'))
        self.assertEqual([details[key]['revision'] for key in ('authorized', 'sent', 'confirmed')],
                         [1754, 1754, 1758])

        rows = list(map(json.loads, lines))
        before = sample(rows[1744:1746])
        grant = sample(rows[1752:1754])
        self.assertEqual((before.state, grant.state), ('native', 'native'))
        self.assertLessEqual(before.stamp, times[0])
        self.assertLessEqual(grant.stamp, times[4])
        self.assertLessEqual(times[5] - before.stamp, 2)
        self.assertEqual([r['action'] for r in rows[1754:]], ['follow', 'follow', 'hold', 'hold'])
        for end in (1756, 1758):
            after = sample(rows[end-2:end])
            self.assertEqual((after.state, after.mode), ('settled', 55))
            self.assertLess(times[5], after.stamp)
            self.assertLessEqual(after.stamp, times[6])
            self.assertAlmostEqual(after.separation, 4.915477, delta=.000001)
            self.assertAlmostEqual(after.error, .129133, delta=.000001)
            for previous in (before, grant):
                self.assertEqual(after.roster, previous.roster)
                self.assertEqual(after.position, previous.position)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Pass the private F1 root')
    unittest.main(argv=sys.argv[:1])
