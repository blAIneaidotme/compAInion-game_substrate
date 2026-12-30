"""CGS Trust build inputs and independent checks of controller evidence."""
import json
import math
import unittest

from tools.native_trust.layouts import offsets, layout
from tools.native_trust.check_governed import measure, report


class GovernedTests(unittest.TestCase):
    def test_supported_sizes_and_spacing(self):
        for mode in range(1, 7):
            for count in range(1, 6):
                positions = offsets(mode, count)
                self.assertEqual(len(positions), count)
                for i, p in enumerate(positions):
                    for q in [(0, 0), *positions[:i]]:
                        self.assertGreaterEqual(math.dist(p, q), .999999)
        for args in [(0, 2), (7, 2), (1, 1), (1, 6)]:
            with self.assertRaises(ValueError):
                layout(*args)
        for count in (0, 6):
            with self.assertRaises(ValueError):
                offsets(1, count)

    def group(self):
        # Rotation 64 faces -Z. Naji takes the front slot despite joining last.
        return [dict(schema='cgs.roam.1', seq=i+1, tick_us=20, zone=100, master=7,
                     master_xyz=[10, 4, -2], rotation=64, order=[11, 12], trust=11+i,
                     name=name, code=63, slot=1-i, goal=[10, 4, 4-3*i],
                     before=[10, 4, 0], after=[10, 4.4, 4-3*i], action='follow')
                for i, name in enumerate(('kupipi', 'naji'))]

    def test_verified_and_incomplete(self):
        rows = self.group()
        self.assertEqual(measure(rows)[0], 'settled')
        self.assertEqual(measure(rows[:1])[0], 'incomplete')
        rows[0]['after'][0] += 1
        self.assertEqual(measure(rows)[0], 'moving')
        rows[0].update(action='blocked', after=rows[0]['before'])
        self.assertEqual(measure(rows)[0], 'deferred')

    def test_reject_wrong_slot_goal_and_unowned_motion(self):
        for change in [dict(slot=0), dict(goal=[10, 4, 1]), dict(action='protected'),
                       dict(order=[12, 11]), dict(rotation=63), dict(trust=12)]:
            rows = self.group()
            rows[0].update(change)
            with self.assertRaises(ValueError):
                measure(rows)
        with self.assertRaises(ValueError):
            list(report([json.dumps(self.group()[1])]))
