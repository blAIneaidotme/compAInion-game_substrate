"""Synthetic F1 observations. No server, PC capture or game files required."""
import json
import unittest

from tools.native_trust.review import review


def row(seq=1, **changes):
    return json.dumps(dict({
        'schema': 'f1.roam.1', 'seq': seq, 'utc_ms': 400 * seq, 'tick_us': 400000 * seq,
        'zone': 100, 'master': 7, 'order': [10, 11, 12], 'slot': 2, 'trust': 12,
        'follow': 11, 'before': [0, 0, 0], 'after': [0, 0, 0], 'target': [0, 3, 0],
        'distance': 3, 'master_xyz': [0, 3, 4], 'action': 'hold', 'path_result': None,
    }, **changes))


class ReviewTest(unittest.TestCase):
    def test_relations_and_vertical_distance(self):
        rows = list(review([row(), row(2, order=[10, 12], slot=1, follow=10),
                            row(3, order=[12], slot=0, follow=7),
                            row(4, follow=7), row(5, order=[], slot=0, follow=7)]))
        self.assertEqual([r['expected_follow'] for r in rows], [11, 10, 7, 11, None])
        self.assertEqual([r['relationship'] for r in rows],
                         ['match', 'match', 'match', 'conflict', 'absent'])
        self.assertEqual(rows[3]['follow'], 7)
        self.assertEqual(rows[0]['xyz_gap'], 3)
        self.assertEqual(rows[0]['master_gap'], 5)

    def test_steps_and_replans_independent_of_motion(self):
        p = [0, 0, 1]
        rows = list(review([row(), row(2, action='step', path_result=False, after=p),
                            row(3, before=p, after=p, action='approach', path_result=True),
                            row(4, action='warp', after=p), row(5, zone=101, before=p, after=p)]))
        self.assertEqual([r['displacement_change'] for r in rows], [None, 'start', 'stop', None, None])
        self.assertEqual([r['path_requested'] for r in rows], [False, True, True, False, False])

    def test_bad_input(self):
        for trace in ([], ['{'], [row(2)], [row(target=None)], [row(order=[10, 10])],
                      [row(), row(2, tick_us=400000)]):
            with self.subTest(trace=trace), self.assertRaises(ValueError):
                list(review(trace))
