"""Offline-only actor reviews and baseline comparisons. No sockets or live actors."""
import contextlib
import io
import json
import struct
import unittest
from dataclasses import replace
from unittest.mock import patch

from compainion_control.ffxi import FFXIAdapter
from compainion_control.journal import EventJournal
from compainion_control.protocol import ProtocolError, Request as ControlRequest, parse_request
from tests.control.test_companion_gameplay import battle, position
from tests.control.test_control_interface import (FakePacketSendBoundary, new_broker, new_controls,
                                                  request_frame)
from tests.test_formation import PLAYER, plan, roster, sample
from tests.test_native_trust_review import row
from tools.formation import Actor, Layout, Player, PRESETS
from tools.formation_replay import CAPABILITIES, Owner, Replay
from tools.native_trust.review import review


class OwnershipTests(unittest.TestCase):
    def setUp(self):
        self.actors = roster(2)
        self.requests = plan(Layout('file'), self.actors)

    def test_only_advisory_operations_and_actor_specific_evidence(self):
        self.assertEqual(CAPABILITIES['trust'].observations, {'predecessor', 'path_result'})
        self.assertEqual(CAPABILITIES['pc'].observations, {'follow', 'selected_payload'})
        for actor, req in self.requests.items():
            s = sample(req)
            for source in ('move_to', 'warp', 'clear_path',
                           'native_path' if actor.kind == 'pc' else 'simulated_route'):
                with self.subTest(actor=actor, source=source):
                    invalid = replace(s, route=replace(s.route, source=source))
                    self.assertEqual(Replay(actor, 1).review(req, invalid, 10), 'unsupported')

    def test_reconfiguration_while_mixed_group_members_are_protected(self):
        group = roster(5)
        current = plan(PRESETS['Arc'], group)
        reviews = {a: Replay(a, 1) for a in group}
        for a, req in current.items():
            self.assertEqual(reviews[a].review(req, sample(req), 10), 'selected')
        moved = replace(PLAYER, xyz=(22, 3, 1), heading=.2, observed_at=11)
        new = plan(replace(PRESETS['Arc'], gap=4, radius=30), group, player=moved,
                   previous=current, revision=2, now=11)
        for a, owner in zip(group, (Owner.COMBAT, Owner.CAST, Owner.SCRIPT, Owner.RECOVERY, None)):
            r, req = reviews[a], new[a]
            self.assertNotEqual(current[a].goal, req.goal)
            s = sample(req, 11)
            if owner:
                self.assertEqual(r.review(req, replace(s, owner=owner), 11), 'protected')
                self.assertIsNone(r.selected)
            else:
                self.assertEqual(r.review(req, s, 11), 'selected')
            self.assertEqual(r.review(current[a], sample(current[a]), 11), 'retired')

    def test_interruptions_retire_and_require_a_new_plan(self):
        resumed = plan(Layout('columns'), self.actors, revision=2, now=11)
        for actor, req in self.requests.items():
            s = sample(req)
            for owner in Owner:
                if owner is s.owner:
                    continue
                with self.subTest(actor=actor, owner=owner):
                    r = Replay(actor, 1)
                    self.assertEqual(r.review(req, s, 10), 'selected')
                    self.assertEqual(r.review(req, replace(s, owner=owner), 10.1), 'protected')
                    self.assertIsNone(r.selected)
                    self.assertEqual(r.review(req, s, 10.2), 'retired')
                    new = resumed[actor]
                    self.assertEqual(r.review(new, sample(new, 11), 11), 'selected')

    def test_disconnect_zoning_and_invalid_observations(self):
        for actor, req in self.requests.items():
            s = sample(req)
            for edit in (dict(actor=None), dict(actor=replace(actor, zone=101)),
                         dict(actor=replace(actor, session='another')), dict(connected=False),
                         dict(player=None), dict(player=replace(PLAYER, observed_at=8)),
                         dict(player=replace(PLAYER, heading=None)), dict(player=replace(PLAYER, zone=101)),
                         dict(player=replace(PLAYER, xyz=(1, 1, 1))), dict(revision=2),
                         dict(xyz=None), dict(xyz=(0, float('nan'), 0)),
                         dict(observed_at=8), dict(observed_at=11), dict(route=None),
                         dict(route=replace(s.route, at=8)), dict(route=replace(s.route, at=12)),
                         dict(pose_source='transmitted'), dict(pose_source='predicted')):
                with self.subTest(actor=actor, edit=edit):
                    r = Replay(actor, 1)
                    r.review(req, s, 10)
                    r.review(req, replace(s, **edit), 10.2)
                    self.assertIsNone(r.selected)
                    self.assertEqual(r.review(req, s, 10.3), 'retired')
            self.assertEqual(Replay(actor, 1).review(req, None, 10), 'disconnected')

    def test_cancel_before_selection_and_at_final_check(self):
        for actor, req in self.requests.items():
            for selected in (False, True):
                with self.subTest(actor=actor, selected=selected):
                    r = Replay(actor, 1)
                    if selected:
                        self.assertEqual(r.review(req, sample(req), 10), 'selected')
                    r.cancel(req.revision)
                    self.assertEqual(r.review(req, sample(req), 10.1), 'retired')
                    self.assertIsNone(r.selected)

    def test_native_switch_and_expiration_at_boundary(self):
        for actor in self.actors:
            req = plan(Layout('arc'), self.actors, ttl=.5)[actor]
            for native in (True, False):
                r = Replay(actor, 1)
                self.assertEqual(r.review(req, sample(req), 10), 'selected')
                next_req = plan(PRESETS['Native'], self.actors).get(actor) if native else req
                self.assertEqual(r.review(next_req, sample(req), 10.5), 'baseline' if native else 'expired')
                self.assertIsNone(r.selected)
                self.assertEqual(r.review(req, sample(req), 10.6), 'retired')

    def test_supersession_cooldown_and_reversed_clock(self):
        for actor, req in self.requests.items():
            r = Replay(actor, 1)
            r.review(req, sample(req), 10)
            new = plan(Layout('columns'), self.actors, revision=2, now=10.1)[actor]
            self.assertEqual(r.review(new, sample(new, 10.1), 10.1), 'cooldown')
            self.assertIsNone(r.selected)
            self.assertEqual(r.review(req, sample(req), 10.2), 'retired')
            self.assertEqual(r.review(new, sample(new, 10.5), 10.5), 'selected')
            r.cancel(1)
            self.assertEqual(r.selected, new)
            self.assertEqual(r.review(new, sample(new, 10.4), 10.4), 'invalid time')
            self.assertIsNone(r.selected)

    def test_hysteresis_and_observed_arrival(self):
        for actor, req in self.requests.items():
            r = Replay(actor, 1)
            def offset(dx, stamp):
                x, y, z = req.goal
                return replace(sample(req, stamp), xyz=(x+dx, y, z))
            self.assertEqual(r.review(req, offset(.5, 10), 10), 'hold')
            self.assertEqual(r.review(req, offset(.6, 10.1), 10.1), 'selected')
            self.assertEqual(r.review(req, offset(0, 10.1), 10.15), 'awaiting observation')
            self.assertEqual(r.review(req, offset(.3, 10.2), 10.2), 'continue')
            self.assertEqual(r.review(req, offset(.05, 10.4), 10.4), 'arrived')
            self.assertIsNone(r.selected)

    def test_stale_evidence_cannot_confirm_arrival(self):
        for actor, req in self.requests.items():
            s = sample(req)
            r = Replay(actor, 1)
            r.review(req, s, 10)
            r.review(req, sample(req, 10.5), 10.5)
            older = replace(sample(req, 10.2), xyz=req.goal)
            self.assertEqual(r.review(req, older, 10.6), 'reversed evidence')
            self.assertIsNone(r.selected)
            fresh = sample(req, 11.1)
            self.assertEqual(Replay(actor, 1).review(req, fresh, 11.1), 'reference changed or stale')
            current = replace(fresh, player=replace(PLAYER, observed_at=11.1), route=s.route)
            self.assertEqual(Replay(actor, 1).review(req, current, 11.1), 'missing or stale route')

    def test_same_revision_conflict_and_cross_actor_route(self):
        first, second = self.requests.values()
        r = Replay(first.actor, 1)
        r.review(first, sample(first), 10)
        changed = replace(first, goal=second.goal)
        self.assertEqual(r.review(changed, sample(changed), 10.2), 'conflict')
        self.assertIsNone(r.selected)
        self.assertEqual(r.review(first, sample(first), 10.2), 'retired')
        mismatched = replace(sample(second), route=sample(first).route)
        self.assertEqual(Replay(second.actor, 1).review(second, mismatched, 10), 'missing or stale route')

    def test_route_failure_partial_completion_and_redirect(self):
        for policy in ('hold', 'replan'):
            requests = plan(Layout('arc', obstruction=policy), self.actors)
            for actor, req in requests.items():
                s = sample(req)
                for edit in (dict(status='failed'), dict(status='partial'), dict(status='stalled'),
                             dict(endpoint=None), dict(endpoint=(5, 0, 0))):
                    with self.subTest(actor=actor, edit=edit, policy=policy):
                        r = Replay(actor, 1)
                        r.review(req, s, 10)
                        event = replace(s, xyz=req.goal, observed_at=10.1, route=replace(s.route, **edit))
                        self.assertEqual(r.review(req, event, 10.1), policy)
                        self.assertIsNone(r.selected)


class TrustReplayTests(unittest.TestCase):
    def test_native_predecessor_restored_after_path_replacement(self):
        # Reuse the F1 schema and reader. Path ownership comes from the fixture separately.
        lines = [row(), row(2, action='approach', path_result=True, target=[5, 0, 0],
                            distance=5, path_after=[5, 0, 0]),
                 row(3, action='clear'), row(4, order=[12], slot=0, follow=7,
                                           target=[0, 2, 0], master_xyz=[0, 2, 0], distance=2)]
        baseline = list(review(lines))
        first, second = map(json.loads, lines[:2])
        actor = Actor(str(first['trust']), 'trust', 'spawn-1', first['zone'])
        player = Player(str(first['master']), first['zone'], tuple(first['master_xyz']), 0, 10)
        req = plan(Layout('file'), (actor,), player)[actor]
        self.assertEqual(req.goal, (-3, 3, 4))
        self.assertNotEqual(req.goal, tuple(first['target']))
        s = replace(sample(req), xyz=tuple(first['before']))
        r = Replay(actor, 1)
        self.assertEqual(r.review(req, s, 10), 'selected')
        replacement = replace(s.route, endpoint=tuple(second['path_after']))
        self.assertEqual(r.review(req, replace(s, route=replacement), 10.1), 'hold')
        self.assertIsNone(r.selected)
        self.assertEqual(r.review(None, s, 10.2), 'baseline')
        restored = list(review(lines))
        self.assertEqual(restored, baseline)
        self.assertEqual([e['expected_follow'] for e in restored], [11, 11, 11, 7])
        self.assertTrue(all(e['relationship'] == 'match' for e in restored))
        self.assertTrue(restored[1]['path_requested'])
        self.assertFalse(restored[1]['moved'])


class PCReplayTests(unittest.TestCase):
    def setUp(self):
        output = contextlib.redirect_stdout(io.StringIO())
        output.__enter__()
        self.addCleanup(output.__exit__, None, None, None)

    def follower(self):
        mod, c = new_controls(10)
        c.pos = (0., 0., 0.)
        c.position_observed_at = 8
        c.receive(13, position(10), 10)
        c.follow = True
        c.last = 9.75
        return mod, c

    def test_selected_move_survives_external_stop_but_not_terminal_stop(self):
        mod, c = self.follower()
        journal = EventJournal()
        broker = new_broker(journal)
        adapter = FFXIAdapter(c, journal)
        stop = broker.admit(ControlRequest('stop', 'set_follow', {'enabled': False}), 'i1').record
        packet = c.tick(1, 10)
        self.assertEqual(packet[0], 0x15)
        self.assertTrue(mod.process_control_request(broker, adapter, journal, ready=True,
                        leaving=False, controls_quit=False, terminal_line=None, outgoing_payload_busy=True))
        self.assertEqual(stop.execution_view()['outcome'], 'controller_accepted')
        self.assertFalse(c.follow)
        fake = FakePacketSendBoundary()
        mod.send_map_frame(fake.send, packet, broker, journal)
        self.assertEqual(struct.unpack_from('<fff', fake.sent[0], 4), (1.25, 0, 0))
        c.tick(2, 10.25)
        self.assertEqual(c.pos, (1.25, 0, 0))
        _, fresh = self.follower()
        fresh.tick(1, 10, '/stop')
        self.assertEqual(fresh.pos, (0, 0, 0))

    def test_refresh_preempts_selected_position_and_correction_disables_follow(self):
        mod, c = self.follower()
        c.last = 11.75
        packet = c.tick(1, 12)
        self.assertEqual(c.pos, (1.25, 0, 0))
        self.assertEqual(c.position_observed_at, 8)
        fake = FakePacketSendBoundary()
        mod.send_map_frame(fake.send, packet, None, None)
        self.assertEqual([p[0] for p in fake.sent], [0x16])
        c.receive(0x5b, struct.pack('<fffI4x', 0., 0., 0., c.cid), 12.1)
        self.assertEqual(c.pos, (0, 0, 0))
        self.assertEqual(c.position_observed_at, 12.1)
        self.assertFalse(c.follow)

    def test_cast_recovery_and_resumption(self):
        _, c = self.follower()
        actor = roster(2)[1]
        req = plan(Layout('columns'), (actor,))[actor]
        r = Replay(actor, 1)
        self.assertEqual(r.review(req, sample(req), 10), 'selected')
        c.spell_cast_times = {1: ('Cure', .5)}
        c.start_spell_cast(2, 1)
        c.mark_cast_packet_sent(10)
        c.receive(0x28, battle(), 10.1)
        c.tick(1, 10.25)
        self.assertTrue(c.follow_suspended_for_cast(10.25))
        self.assertEqual(r.review(req, replace(sample(req), owner=Owner.CAST), 10.25), 'protected')
        self.assertEqual(c.pos, (0, 0, 0))
        c.recovering = c.autorest = True
        c.vitals[1] = ((100, 4, 100, 4), 10.5)
        c.tick(2, 10.5)
        self.assertTrue(c.recovering)
        self.assertEqual(c.pos, (0, 0, 0))
        c.vitals[1] = ((100, 100, 100, 100), 10.75)
        c.tick(3, 10.75)
        self.assertFalse(c.recovering)
        self.assertGreater(c.pos[0], 0)
        self.assertEqual(r.review(req, sample(req), 10.75), 'retired')

    def test_planner_outputs_have_no_v2_movement_binding(self):
        pc = roster(2)[1]
        goal = plan(Layout('file'), (pc,))[pc].goal
        for op, args in [('move_to', {'goal': goal}), ('set_follow', {'enabled': True, 'offset': goal}),
                         ('set_follow', {'enabled': True, 'session': pc.session})]:
            with self.subTest(op=op, args=args), self.assertRaises(ProtocolError):
                parse_request(request_frame(operation=op, arguments=args))

    def test_session_binding_and_baseline_packet_equivalence(self):
        first, second = roster(4)[1::2]
        requests = plan(Layout('columns'), (first, second))
        self.assertNotEqual(requests[first].goal, requests[second].goal)
        r = Replay(first, 1)
        req = requests[first]
        self.assertEqual(r.review(req, sample(req), 10), 'selected')
        self.assertEqual(r.review(requests[second], sample(requests[second]), 10), 'wrong actor')
        self.assertEqual(r.selected, req)
        _, c = self.follower()
        _, baseline = self.follower()
        with patch('time.time', return_value=100):
            for seq, now in enumerate((10, 10.25, 10.5), 1):
                expected = baseline.tick(seq, now)
                self.assertEqual(r.review(None, None, now), 'baseline')
                self.assertEqual(c.tick(seq, now), expected)
                self.assertEqual(c.pos, baseline.pos)
