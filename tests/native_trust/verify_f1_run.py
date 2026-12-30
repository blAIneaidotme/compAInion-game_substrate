"""Replay the immutable R001/R002 files and the measured prefix of live R003."""
import hashlib
import json
import math
from pathlib import Path
import sys
import unittest

from tools.native_trust.check_governed import report
from tools.native_trust.review import review

TRACES = Path(sys.argv[1]) if __name__ == '__main__' else None


class RuntimeEvidence(unittest.TestCase):
    def test_native(self):
        for filename, n, digest in [
            ('f1-20261230T042135Z.jsonl', 215, '5a7cd59a6af797d98274709e3c206f9c3328fd870df4b5e931e40649e7a01f7f'),
            ('f1-20261230T210905Z.jsonl', 519, '8de3c09ca3075dd1f8d906c8fd5ed6ccf3a885153abd19851818dde9a2ca91c9'),
        ]:
            raw = (TRACES / filename).read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(), digest)
            lines = raw.splitlines()
            self.assertEqual(len(lines), n + 1)
            with self.assertRaises(json.JSONDecodeError):
                json.loads(lines[-1])
            self.assertTrue(all(e['relationship'] == 'match' for e in review(lines[:n])))
        for seq in (258, 444):
            r = json.loads(lines[seq-1])
            self.assertLess(r['distance'], 1.5)
            self.assertEqual(r['action'], 'separate')
            self.assertAlmostEqual(math.dist(r['after'], r['target']), 3.5, delta=.01)

    def test_governed(self):
        with (TRACES / 'cgs-f1-governed-02-20261230T212103Z.jsonl').open('rb') as f:
            lines = [next(f) for _ in range(483)]
        self.assertEqual(hashlib.sha256(b''.join(lines)).hexdigest(),
                         '8dc84701e4d917a9d311125b2262cb19a76416d90d5b73729f9901a8710a6606')
        results = list(report(lines))
        self.assertEqual([r['code'] for r in results],
                         [0, 0, 24, 13, 63, 42, 33, 55, 25, 0, 24, 24, 24, 55, 42, 55])
        for r in results:
            if r['code']:
                self.assertGreaterEqual(r['ticks']['settled'], 2)
                self.assertLess(r['last_error'], .001)
        rows = [None, *map(json.loads, lines)]
        self.assertEqual([rows[i]['rotation'] for i in (231, 235, 257)], [126, 60, 123])
        self.assertEqual(rows[231]['master_xyz'], rows[235]['master_xyz'])
        for seq in (237, 249, 261, 412):
            for r in rows[seq:seq+2]:
                self.assertEqual(r['action'], 'follow')
                self.assertLess(math.dist(r['goal'][::2], r['after'][::2]), .001)
        for seq in (289, 290):
            self.assertIsNone(rows[seq]['path_before'])
        self.assertEqual([len(rows[i]['order']) for i in (328, 329, 360)], [2, 1, 2])
        self.assertNotEqual(rows[328]['order'][0], rows[360]['order'][1])
        self.assertTrue(all(r['action'] == 'protected' for r in rows[392:412]))
        self.assertEqual(results[2]['actions']['endpoint'], 11)


if __name__ == '__main__':
    unittest.main(argv=sys.argv[:1])
