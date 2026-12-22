"""Mixed-roster formation geometry and in-memory configuration checks."""
import math
import unittest
from dataclasses import replace
from itertools import combinations
from unittest.mock import patch

from tools.formation import Actor, Layout, Player, Preference, PRESETS, propose
from tools.formation_replay import CAPABILITIES, Replay, Route, Snapshot


PLAYER = Player('player', 100, (20, 3, 1), 0, 10)


def roster(n):
    return tuple(Actor(f'friend-{i:02}', 'trust' if i % 2 == 0 else 'pc', f'session-{i}', 100)
                 for i in range(n))


def plan(layout, actors, player=PLAYER, **overrides):
    options = dict(revision=1, now=10, ttl=5, max_age=1)
    return propose(layout, actors, player, **{**options, **overrides})


def sample(req, now=10):
    caps = CAPABILITIES[req.actor.kind]
    return Snapshot(req.actor, req.player, req.revision, caps.baseline, (1, 2, 3), now,
                    Route(req, caps.route_source, 'complete', req.goal, now),
                    pose_source='observed')


class LayoutTests(unittest.TestCase):
    def test_mixed_groups_all_presets_and_sizes(self):
        self.assertEqual(set(PRESETS), {'Single File', 'Two Columns', 'Arc', 'Close', 'Spread', 'Native'})
        for name, preset in PRESETS.items():
            for n in (1, 2, 5, 6, 8, 16, 64):
                with self.subTest(name=name, n=n):
                    group = roster(n)
                    config = replace(preset, gap=preset.gap * 1.1, radius=400,
                                     maximum=400, rotation=.3)
                    requests = plan(config, group)
                    if name == 'Native':
                        self.assertEqual(requests, {})
                        continue
                    self.assertEqual(set(requests), set(group))
                    goals = {req.goal for req in requests.values()}
                    self.assertEqual(len(goals), n)
                    self.assertEqual({r.slot for r in requests.values()}, set(range(n)))
                    for a, b in combinations(goals | {PLAYER.xyz}, 2):
                        self.assertGreaterEqual(math.dist(a, b) + 1e-9, config.gap)
                    for actor, req in requests.items():
                        self.assertEqual(req.player, PLAYER)
                        self.assertLessEqual(math.dist(req.goal, PLAYER.xyz), config.radius)
                        self.assertEqual(Replay(actor, 1).review(req, sample(req), 10), 'selected')

    def test_empty_and_custom(self):
        self.assertEqual(plan(Layout('file'), ()), {})
        a, b = roster(2)
        wedge = Layout('custom', slots=((-1, 0, 1), (1, 0, 1)), gap=2)
        requests = plan(wedge, (a, b))
        self.assertEqual([requests[x].goal for x in (a, b)], [(18, 3, -1), (18, 3, 3)])
        self.assertEqual(plan(wedge, (b, a)), requests)

    def test_spacing_distance_offsets_and_heading(self):
        a, b = roster(2)
        config = PRESETS['Single File']
        self.assertEqual(plan(config, (a, b))[b].goal, (14, 3, 1))
        edit = replace(config, gap=4, distance=2, offset=(1, 2, 0))
        result = plan(edit, (a, b), preferences={b.companion_id: Preference(offset=(2, 0, 1))})
        self.assertEqual(result[a].goal, (18, 5, 2))
        self.assertEqual(result[b].goal, (13, 5, 4))
        turned = replace(PLAYER, heading=math.pi / 2, xyz=(22, 3, 2))
        self.assertAlmostEqual(plan(edit, (a,), turned)[a].goal[2], 0)
        self.assertAlmostEqual(plan(edit, (a,), turned)[a].goal[0], 21)

    def test_radius_and_hard_conflicts_reject_whole_batch(self):
        a, b = roster(2)
        c = Layout('file', radius=6)
        self.assertEqual(len(plan(c, (a, b))), 2)
        for config, prefs in [
            (replace(c, radius=5), {}),
            (replace(c, maximum=3), {b.companion_id: Preference(required_slot=1, offset=(1, 0, 0))}),
            (c, {x.companion_id: Preference(required_slot=1) for x in (a, b)}),
            (c, {b.companion_id: Preference(required_slot=1, offset=(0, 0, -3))}),
            (Layout('custom', slots=((0, 0, 1), (0, 0, 1))), {}),
            (Layout('custom', slots=((0, 0, 1),)), {}),
        ]:
            with self.subTest(config=config, prefs=prefs), patch('tools.formation.Request') as request:
                with self.assertRaises(ValueError):
                    plan(config, (a, b), preferences=prefs)
                request.assert_not_called()

    def test_invalid_profiles_and_bindings(self):
        a, b = roster(2)
        for edit in (dict(version=2), dict(shape='unrecognized'), dict(gap=0),
                     dict(radius=math.inf), dict(start=.1), dict(minimum=4),
                     dict(rotation=math.nan), dict(arc_degrees=0), dict(cooldown=-1),
                     dict(role_slots=(('tank', 1), ('tank', 0))), dict(obstruction='force')):
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                plan(replace(Layout('file'), **edit), (a,))
        for group in ((a, a), (None,), (replace(b, zone=22),),
                      (a, replace(a, companion_id='duplicate-spawn')),
                      (b, replace(b, companion_id='duplicate-session'))):
            with self.subTest(group=group), self.assertRaises(ValueError):
                plan(Layout('file'), group)
        for player in (None, replace(PLAYER, heading=None), replace(PLAYER, xyz=None),
                       replace(PLAYER, observed_at=8), replace(PLAYER, observed_at=11)):
            with self.subTest(player=player), self.assertRaises(ValueError):
                plan(Layout('arc'), (a,), player)

    def test_role_weight_and_explicit_player_assignment(self):
        a, b = roster(2)
        layout = Layout('file', role_slots=(('support', 1),), role_weight=2)
        p = Preference(role='support', preferred_slot=0)
        def slot(pref, policy=layout):
            return plan(policy, (a, b), preferences={a.companion_id: pref})[a].slot
        self.assertEqual(slot(p), 1)
        self.assertEqual(slot(replace(p, weight=3)), 0)
        self.assertEqual(slot(replace(p, required_slot=0)), 0)
        self.assertEqual(slot(p, replace(layout, role_slots=(('support', 0),))), 0)
        self.assertEqual(slot(replace(p, role='flex')), 0)

    def test_priority_peer_affinity_and_personal_space(self):
        a, b, c, d = roster(4)
        prefs = {a.companion_id: Preference(preferred_slot=0),
                 b.companion_id: Preference(preferred_slot=0, priority=2),
                 c.companion_id: Preference(peer=b.companion_id, peer_distance=3, priority=1)}
        result = plan(Layout('file'), (a, b, c, d), preferences=prefs)
        self.assertEqual((result[b].slot, result[c].slot, result[a].slot), (0, 1, 2))
        prefs[c.companion_id] = Preference(personal_space=8, priority=1)
        self.assertEqual(plan(Layout('file'), (a, b, c, d), preferences=prefs)[c].slot, 3)
        prefs[c.companion_id] = Preference(player_distance=9, priority=1)
        self.assertEqual(plan(Layout('file'), (a, b, c, d), preferences=prefs)[c].slot, 2)

    def test_join_leave_and_transition(self):
        a, b, c = roster(3)
        first = plan(Layout('file'), (a, b), preferences={b.companion_id: Preference(required_slot=0)})
        joined = plan(Layout('columns'), (a, b, c), revision=2, previous=first)
        self.assertEqual((joined[a].slot, joined[b].slot, joined[c].slot), (1, 0, 2))
        self.assertNotEqual(joined[a].goal, first[a].goal)
        left = plan(Layout('arc'), (b, c), revision=3, previous=joined)
        self.assertEqual(set(left), {b, c})
        self.assertEqual((left[b].slot, left[c].slot), (0, 1))
        self.assertEqual(len({r.goal for r in left.values()}), 2)
