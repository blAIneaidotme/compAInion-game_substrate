"""Offline map-event replays for Hawtsforyou. No server or live socket."""
import contextlib
import io
import struct
import unittest
from unittest.mock import patch

from compainion_control.ffxi import FFXIAdapter
from compainion_control.journal import EventJournal
from tests.control.test_control_interface import load_script


def roster(zone=10, index=4):
    return bytes(4) + struct.pack("<IH2xH2xIH2xH2x", 1, 3, 10, 2, index, zone)


def member(uid, hp, mp, mpp, *, index=None):
    name = b"Hawtsforyou" if uid == 1 else b"Exotaru"
    return struct.pack("<III8xH3xBB9x16s", uid, hp, mp, uid + 2 if index is None else index,
                       hp, mpp, name)


def position(x=4, index=4, flags=5, pose=0, *, z=0):
    return struct.pack("<IHBxfff7xB", 2, index, flags, x, 0, z, pose)


def message(number, target=2, param=1, actor=1):
    return struct.pack("<III8xH2x", actor, target, param, number)


def battle(category=4, action=1, target=2, amount=12, result=7, actor=1):
    bits = (actor << 8 | 1 << 40 | category << 50 | action << 54 | target << 118
            | 1 << 150 | amount << 181 | result << 198)
    return bits.to_bytes(26, "little")


class CompanionGameplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load_script("psms_ffxi_control_v1.py", "gameplay_test")

    def setUp(self):
        self.output = io.StringIO()
        output = contextlib.redirect_stdout(self.output)
        output.__enter__()
        self.addCleanup(output.__exit__, None, None, None)
        self.c = self.mod.Controls(1, spell_cast_times={1: ("Cure", 2.0)})
        self.c.pos = (0., 0., 0.)
        self.pose(0, 90)
        self.c.receive(0xc8, roster(), 90)
        self.c.receive(0xdd, member(2, 50, 40, 100), 100)
        self.c.receive(13, position(), 90)
        self.c.receive(13, position(), 100)
        self.own(100, 26, 100)
        self.c.autoheal = self.c.follow = True

    def own(self, now, mp, percent, hp=100):
        self.c.receive(0xdf, struct.pack("<III4xHBB16x", 1, hp, mp, 3, hp, percent), now)

    def pose(self, pose, now):
        self.c.receive(0x37, struct.pack("<32xI8xB", 1, pose), now)

    def cast(self, now=100):
        c = self.c
        self.assertEqual(c.tick(1, now)[0], 0x15)
        self.assertTrue(c.auto_pending)
        self.assertEqual(c.tick(2, now + .25), struct.pack(
            "<BBHIHHI3f", 0x1a, 14, 2, 2, 4, 3, 1, 0, 0, 0))
        c.mark_cast_packet_sent(now + .5)

    def rest(self):
        c = self.c
        c.autorest = True
        self.own(100, 2, 7)
        self.assertIn(b"OOM <scall1>", c.tick(1, 100))
        self.assertEqual(c.tick(2, 100.25), struct.pack("<BBHI", 0xe8, 4, 2, 1))
        self.assertEqual(c.rest, "starting")
        self.assertEqual(c.tick(3, 100.5), b"")
        self.pose(33, 101)
        self.assertEqual(c.rest, "resting")

    def test_only_exotaru_invite_and_same_zone_roster_select_target(self):
        c = self.mod.Controls(1, party_ready=True)
        c.dead = False
        for name, reply in ((b"Other", 0), (b"Exotaru", 1)):
            c.receive(0xdc, struct.pack("<8x16s", name), 1)
            self.assertEqual(c.tick(7, 1), struct.pack("<BBHB3x", 0x74, 4, 7, reply))
        c.receive(0xc8, roster(zone=11), 2)
        c.receive(0xdd, member(2, 70, 40, 100), 2)
        self.assertIsNone(c.target)
        c.receive(0xc8, roster(), 3)
        self.assertEqual(c.target, 2)
        self.assertNotIn(2, c.vitals)

    def test_follow_tracks_leader_trail_around_corner_stop_and_return(self):
        # F1 player comparison. Feed one same-zone leader, one unit per tick.
        c = self.c
        c.autoheal = False
        c.last = 100
        route = ([(x, 0) for x in range(1, 13)] +
                 [(12, z) for z in range(1, 13)])
        positions = []
        for seq, (x, z) in enumerate(route + [(12, 12)] * 40 +
                                     route[-2::-1] + [(0, 0)], 1):
            now = 100 + seq * .25
            c.receive(13, position(x, z=z), now)
            packet = c.tick(seq, now)
            self.assertEqual(packet[0], 0x15)
            px, py, pz = struct.unpack_from("<fff", packet, 4)
            self.assertEqual(py, 0)
            positions.append((px, pz))

        # The gap follows the trail, including across the corner.
        self.assertAlmostEqual(positions[11][0], 9.8, places=5)
        self.assertEqual(positions[13][1], 0)
        self.assertEqual(positions[14][0], 12)
        self.assertAlmostEqual(positions[14][1], .8, places=5)
        self.assertEqual(positions[23][0], 12)
        self.assertAlmostEqual(positions[23][1], 9.8, places=5)
        self.assertEqual(positions[24:64], [positions[23]] * 40)
        self.assertAlmostEqual(positions[-1][0], 2.2, places=5)
        self.assertEqual(positions[-1][1], 0)

    def test_stale_future_and_nonfinite_position_block_all_actions(self):
        c = self.c
        c.autorest = True
        for stamp, x in ((96.99, 4), (101, 4), (100, float("nan"))):
            with self.subTest(stamp=stamp, x=x):
                c.visible[2] = ((x, 0, 0), stamp)
                self.assertFalse(c.needs_cure(100))
                self.assertEqual(c.request_cure(1, 100), b"")
                c.step(100, .4)
                self.assertEqual(c.pos, (0, 0, 0))
                self.own(100, 2, 7)
                c.rest_tick(1, 100)
                self.assertEqual(c.rest, "idle")
                self.own(100, 26, 100)
                c.rest_tick(1, 100)
        c.visible[2] = ((19, 0, 0), 97)
        self.assertTrue(c.needs_cure(100))

    def test_stale_roster_or_vitals_request_refresh_without_faking_observations(self):
        c = self.c
        for field in ("roster", 1, 2):
            for stamp in (89.9, 101):
                with self.subTest(field=field, stamp=stamp):
                    if field == "roster":
                        c.party_observed_at = stamp - 50 if stamp < 100 else stamp
                    else:
                        c.vitals[field] = c.vitals[field][0], stamp
                    self.assertFalse(c.needs_cure(100))
                    self.assertEqual(c.request_cure(1, 100), b"")
                    c.party_refresh_at = 0
                    self.assertEqual(c.refresh_observations(1, 100), struct.pack("<BBHI", 0x76, 4, 1, 0))
                    self.assertIsNone(c.refresh_observations(2, 101))
                    self.assertFalse(c.needs_cure(100))
                    c.party_observed_at = 40
                    if field != "roster":
                        c.vitals[field] = c.vitals[field][0], 90
                    self.assertTrue(c.needs_cure(100))

    def test_preparation_revalidates_and_despawn_index_and_zone_clear_history(self):
        c = self.c
        c.tick(1, 102.99)
        self.assertTrue(c.auto_pending)
        self.assertEqual(c.tick(2, 103.01)[0], 0x16)
        self.assertFalse(c.auto_pending)
        c.receive(13, position(), 104)
        c.tick(3, 104)
        c.receive(13, position(flags=32), 104.1)
        self.assertIsNone(c.preparing)
        self.assertFalse(c.needs_cure(104.2))
        c.receive(13, position(), 104.3)
        self.assertFalse(c.needs_cure(104.4))
        c.receive(0xdd, member(2, 50, 40, 100), 104.5)
        self.assertTrue(c.needs_cure(104.6))
        c.receive(0xc8, roster(index=8), 105)
        self.assertNotIn(2, c.visible)
        self.assertNotIn(2, c.vitals)
        c.receive(0xc8, roster(zone=12), 106)
        self.assertIsNone(c.target)
        self.assertFalse(c.autoheal)
        c.receive(0xc8, bytes(4), 107)
        c.receive(0xc8, roster(), 108)
        self.assertIsNone(c.target)

    def test_position_refresh_uses_one_second_retry_without_weakening_freshness(self):
        c = self.c
        c.visible[2] = ((4.0, 0.0, 0.0), 100.0)
        self.assertEqual(c.target_distance(103.0), 4.0)
        self.assertIsNone(c.position_unusable_reason(103.0))
        self.assertEqual(c.target_distance(103.001), None)
        self.assertEqual(c.position_unusable_reason(103.001), 'target_position_stale')

        c.visible[2] = ((4.0, 0.0, 0.0), 97.0)
        c.position_refresh_at = 100.0
        self.assertIsNone(c.refresh_observations(1, 100.999))
        self.assertEqual(c.refresh_observations(2, 101.0),
                         struct.pack('<BBHH2x', 0x16, 4, 2, 4))

        c.receive(13, position(7), 101.1)
        self.assertEqual(c.target_distance(101.1), 7.0)
        self.assertIsNone(c.refresh_observations(3, 101.2))

    def test_position_prefetch_at_two_seconds_keeps_three_second_gate_and_timestamp(self):
        c = self.c
        c.visible[2] = ((4.0, 0.0, 0.0), 100.0)
        c.position_refresh_at = 100.0

        self.assertEqual(c.target_distance(102.0), 4.0)
        self.assertEqual(c.refresh_observations(1, 101.999), None)
        self.assertEqual(c.refresh_observations(2, 102.0),
                         struct.pack('<BBHH2x', 0x16, 4, 2, 4))
        self.assertEqual(c.visible[2][1], 100.0)  # request does not refresh observation
        self.assertIsNone(c.refresh_observations(3, 102.999))
        self.assertEqual(c.refresh_observations(4, 103.0)[0], 0x16)
        self.assertEqual(c.target_distance(103.0), 4.0)
        self.assertIsNone(c.target_distance(103.001))
        self.assertEqual(c.position_unusable_reason(103.001), 'target_position_stale')
        self.assertEqual(c.cure_blocker(103.001),
                         'Waiting for a fresh Exotaru position and target index.')

        # A valid update received without request correlation refreshes both users
        # of the shared target-position cache immediately.
        c.receive(13, position(7.0), 103.1)
        self.assertEqual(c.visible[2][1], 103.1)
        self.assertEqual(c.target_distance(103.1, context='follow'), 7.0)
        self.assertEqual(c.target_distance(103.1, context='healing'), 7.0)

    def test_vitals_prefetch_at_nine_seconds_keeps_ten_second_gate_and_throttle(self):
        c = self.c
        c.autoheal = True
        c.visible[2] = ((4.0, 0.0, 0.0), 108.999)
        c.vitals[1] = c.vitals[1][0], 100.0
        c.vitals[2] = c.vitals[2][0], 100.0
        c.party_refresh_at = 100.0

        self.assertIsNone(c.refresh_observations(1, 108.999))
        self.assertEqual(c.refresh_observations(2, 109.0),
                         struct.pack('<BBHB3x', 0x76, 4, 2, 0))
        self.assertEqual(c.vitals[1][1], 100.0)
        self.assertEqual(c.vitals[2][1], 100.0)
        self.assertIsNotNone(c.fresh_vitals(1, 110.0))
        self.assertIsNone(c.fresh_vitals(1, 110.001))
        c.receive(13, position(4.0), 113.999)
        self.assertIsNone(c.refresh_observations(3, 113.999))
        self.assertEqual(c.refresh_observations(4, 114.0),
                         struct.pack('<BBHB3x', 0x76, 4, 4, 0))

        # An unsolicited valid packet refreshes the same cache used by the gate.
        c.receive(0xdf, struct.pack('<III4xHBB16x', 1, 100, 26, 3, 100, 100), 114.1)
        self.assertEqual(c.vitals[1][1], 114.1)
        self.assertIsNotNone(c.fresh_vitals(1, 114.1))

    def test_invalid_or_missing_observation_replies_do_not_refresh_cached_timestamps(self):
        c = self.c
        c.visible[2] = ((4.0, 0.0, 0.0), 100.0)
        c.position_refresh_at = 100.0
        self.assertEqual(c.refresh_observations(1, 102.0)[0], 0x16)
        self.assertIsNone(c.refresh_observations(2, 102.5))
        self.assertEqual(c.visible[2][1], 100.0)
        c.receive(13, position(8.0, index=0), 102.6)
        self.assertNotIn(2, c.visible)
        self.assertIsNone(c.target_distance(103.1, context='follow'))
        self.assertIsNone(c.target_distance(103.1, context='healing'))

        c.autoheal = True
        c.vitals[1] = c.vitals[1][0], 100.0
        c.receive(0xdd, member(2, 50, 40, 100), 108.0)
        c.party_refresh_at = 100.0
        self.assertEqual(c.refresh_observations(3, 109.0)[0], 0x76)
        c.receive(0xdf, bytes(20), 109.1)  # malformed short update is ignored
        self.assertEqual(c.vitals[1][1], 100.0)
        self.assertIsNone(c.fresh_vitals(1, 110.001))

    def test_observation_refresh_frames_skip_sleep_and_ordinary_frames_keep_pacing(self):
        with patch.object(self.mod.time, 'sleep') as sleep:
            self.mod.pace_map_frame(struct.pack('<BBHH2x', 0x16, 4, 1, 4))
            sleep.assert_not_called()
            self.mod.pace_map_frame(struct.pack('<BBHB3x', 0x76, 4, 1, 0))
            sleep.assert_not_called()
            self.mod.pace_map_frame(b'')
            sleep.assert_called_once_with(0.25)
            sleep.reset_mock()
            self.mod.pace_map_frame(b'\x1aordinary-action')
            sleep.assert_called_once_with(0.25)

    def test_autorest_recognizes_fresh_low_mp_during_cast_without_interrupting_cast(self):
        c = self.c
        c.autorest = True
        self.cast()
        self.assertIsNotNone(c.casting)

        self.own(100.6, 7, 27)
        payload = c.tick(3, 100.6)

        self.assertTrue(c.recovering)
        self.assertEqual(payload[0], 0xb5)  # OOM chat; current cast remains active.
        self.assertIsNotNone(c.casting)
        self.assertTrue(c.follow_suspended_for_cast(100.6))
        self.assertNotEqual(c.rest, 'resting')

    def test_refresh_preempts_moving_follow_without_advancing_local_position(self):
        c = self.c
        c.receive(13, position(10), 111)
        self.assertEqual(c.tick(5, 111)[0], 0x76)
        self.assertEqual(c.pos, (0, 0, 0))
        self.assertEqual(c.tick(6, 111.25)[0], 0x15)
        self.assertGreater(c.pos[0], 0)
        self.assertIsNone(c.preparing)
        c.receive(0xc8, roster(), 111.5)
        c.receive(0xdd, member(1, 100, 26, 100), 111.5)
        c.receive(0xdd, member(2, 50, 40, 100), 111.5)
        self.cast(111.5)

    def test_manual_refresh_with_modes_off_never_queues_an_automatic_cast(self):
        c = self.c
        c.follow = c.autoheal = False
        self.assertEqual(c.tick(1, 104, "/cure Exotaru")[0], 0x16)
        c.receive(13, position(), 104.25)
        self.assertEqual(c.tick(2, 104.25)[0], 0x15)
        self.assertIsNone(c.preparing)
        self.assertIsNone(c.casting)
        self.assertEqual(c.tick(3, 104.5, "/cure Exotaru")[0], 0x15)
        self.assertEqual(c.tick(4, 104.75)[0], 0x1a)

    def test_control_reads_explain_holds_and_rejected_target(self):
        c = self.c
        adapter = FFXIAdapter(c, EventJournal(), monotonic=lambda: 102.5)
        def follow_reason():
            return next(cap["effectiveness_reason"] for cap in
                        adapter.snapshot("capabilities", {})["capabilities"]
                        if cap["id"] == "movement.follow")
        self.cast()
        self.assertEqual(follow_reason(), "cast_hold")
        c.receive(0x29, message(78), 102.5)
        self.assertEqual(follow_reason(), "target_update_required")
        self.assertEqual(adapter.snapshot("status", {})["cure_failures"], 1)
        c.receive(13, position(), 102.5)
        self.assertEqual(follow_reason(), "target_update_required")
        c.receive(13, position(), 102.6)
        adapter.monotonic = lambda: 102.6
        self.assertEqual(follow_reason(), "follow_controller_prerequisites_met")

    def test_interrupt_then_range_detail_requires_cooldown_and_new_position(self):
        c = self.c
        self.cast()
        c.receive(0x28, battle(8, 0x68777073, 1, 1, 0), 101)
        self.assertIsNone(c.casting)
        c.receive(0x29, message(16, param=0), 101.01)
        c.receive(0x29, message(313), 101.02)
        self.assertEqual(c.cure_failures, 1)
        self.assertTrue(c.autoheal)
        self.assertTrue(c.follow_suspended_for_cast(102))
        self.assertIsNone(c.target_distance(102))
        self.assertEqual(c.tick(9, 102.5), struct.pack("<BBHH2x", 0x16, 4, 9, 4))
        self.assertEqual(c.pos, (0, 0, 0))
        c.receive(13, position(), 105)
        self.assertFalse(c.needs_cure(105.99))
        self.cast(106)

    def test_transient_retries_bounded_and_fatal_errors_disable_autoheal(self):
        c = self.c
        for now, msg in ((100, 18), (106, 94), (112, 16)):
            c.receive(13, position(), now)
            c.receive(0xdd, member(2, 50, 40, 100), now)
            self.own(now, 26, 100)
            self.cast(now)
            c.receive(0x29, message(msg, 1, 0), now + 1)
            self.assertFalse(c.needs_cure(now + 2))
        self.assertFalse(c.autoheal)
        c.command("/autoheal on", 1, 118)
        c.receive(13, position(), 118)
        self.cast(118)
        c.receive(0x29, message(47, 1), 119)
        self.assertFalse(c.autoheal)

    def test_unrelated_and_unsent_results_do_not_release_cast(self):
        c = self.c
        c.request_cure(1, 100, settled=True)
        c.receive(0x29, message(313), 100)
        c.receive(0x28, battle(), 100)
        self.assertTrue(c.cast_packet_pending)
        c.mark_cast_packet_sent(101)
        for packet in (message(313, 3), message(313, param=2), message(34, actor=3)):
            c.receive(0x29, packet, 102)
        c.receive(0x28, battle(action=2), 103)
        c.tick(2, 108)
        self.assertTrue(c.cast_timed_out)
        self.assertFalse(c.autoheal)
        self.assertFalse(c.camp(3, 108, True))
        self.assertTrue(c.follow_suspended_for_cast(108))
        c.receive(0x28, battle(), 109)
        self.assertFalse(c.follow_suspended_for_cast(109))
        self.assertFalse(c.autoheal)

    def test_repeated_cure_requires_post_result_vitals_and_actual_follow_step(self):
        c = self.c
        for now in (100, 106):
            self.cast(now)
            c.receive(0x28, battle(), now + 1)
            before = c.pos
            c.receive(13, position(7), now + 2)
            c.tick(3, now + 2.49)
            self.assertEqual(before, c.pos)
            self.assertEqual(c.tick(4, now + 2.5)[0], 0x15)
            self.assertGreater(c.pos[0], before[0])
            c.receive(13, position(9), now + 6)
            self.assertFalse(c.needs_cure(now + 6))
            self.own(now + 6, 18, 69)
            self.assertFalse(c.needs_cure(now + 6))
            c.receive(0xdd, member(2, 50, 40, 100), now + 6)
            self.assertTrue(c.needs_cure(now + 6))

    def test_cure_readiness_evaluates_fresh_post_result_vitals_on_next_tick(self):
        c = self.c
        self.cast(100)
        c.receive(0x28, battle(), 101)
        self.assertEqual(c.cure_ready, 106)

        # A valid observation arriving after the result is eligible as soon as
        # the recast expires; there is no extra wait for the periodic refresh.
        c.receive(13, position(), 105.8)
        self.own(105.8, 18, 69)
        c.receive(0xdd, member(2, 50, 40, 100), 105.8)
        self.assertTrue(c.fresh_vitals(2, 106))
        self.assertTrue(c.fresh_vitals(1, 106))

        payload = c.tick(5, 106)
        self.assertEqual(payload[0], 0x15)  # existing stationary preparation
        self.assertTrue(c.auto_pending)
        self.assertIsNone(c.casting)
        self.assertEqual(c.tick(6, 106.25)[0], 0x1a)
        self.assertIsNotNone(c.casting)

    def test_cure_readiness_does_not_cast_for_fresh_healthy_target(self):
        c = self.c
        self.cast(100)
        c.receive(0x28, battle(), 101)
        c.receive(13, position(), 105.8)
        self.own(105.8, 18, 69)
        c.receive(0xdd, member(2, 90, 40, 100), 105.8)

        payload = c.tick(5, 106)
        self.assertNotEqual(payload[0] if payload else None, 0x1a)
        self.assertFalse(c.auto_pending)
        self.assertIsNone(c.casting)
        self.assertFalse(c.needs_cure(106))

    def test_cure_readiness_rejects_pre_result_target_hp_until_new_observation(self):
        c = self.c
        self.cast(100)
        c.receive(0x28, battle(), 101)
        c.receive(13, position(), 105.8)
        self.own(105.8, 18, 69)
        old_target_stamp = c.vitals[2][1]
        self.assertEqual(old_target_stamp, 100)

        # Even though the cached sample is under the ten-second age limit, it
        # predates the successful Cure and cannot authorize another cast.
        payload = c.tick(5, 106)
        self.assertEqual(payload[0], 0x76)  # existing stale-vitals refresh path
        self.assertEqual(c.vitals[2][1], old_target_stamp)
        self.assertFalse(c.auto_pending)
        self.assertIsNone(c.casting)
        self.assertIsNone(c.fresh_vitals(2, 106))

    def test_mp_rejection_cannot_retry_from_cached_mp(self):
        c = self.c
        c.autorest = True
        self.cast()
        c.receive(0x29, message(34, 1), 101)
        c.receive(13, position(), 106)
        self.assertFalse(c.needs_cure(106))
        self.assertEqual(c.refresh_observations(1, 106)[0], 0x76)
        self.own(106.1, 7, 27)
        self.assertIn(b"OOM", c.tick(1, 106.1))
        self.assertFalse(c.needs_cure(106.1))

    def test_oom_quiet_period_and_full_recovery_resume_follow(self):
        c = self.c
        c.autorest = True
        c.danger = 92
        self.own(100, 2, 7)
        self.assertIn(b"OOM", c.tick(1, 100))
        self.assertEqual(c.tick(2, 101), b"")
        self.assertEqual(c.pos, (0, 0, 0))
        self.assertEqual(c.tick(3, 102)[0], 0xe8)
        self.pose(33, 102.5)
        self.own(103, 12, 46)
        self.assertEqual(c.tick(4, 103), struct.pack("<BBHH2x", 0x16, 4, 4, 4))
        self.own(104, 26, 100)
        self.assertEqual(c.tick(5, 104), struct.pack("<BBHI", 0xe8, 4, 5, 2))
        self.assertEqual(c.tick(6, 104.25), b"")
        self.pose(0, 104.5)
        c.receive(13, position(), 104.5)
        c.receive(0xdd, member(2, 80, 40, 100), 104.5)
        c.tick(7, 104.5)
        self.assertGreater(c.pos[0], 0)
        self.assertFalse(c.recovering)

    def test_emergency_stand_confirm_heal_then_return_to_rest(self):
        c = self.c
        self.rest()
        self.own(101.1, 8, 31)
        c.receive(0xdd, member(2, 41, 40, 100), 101.1)
        self.assertFalse(c.tick(4, 101.1))
        self.own(101.2, 7, 27)
        c.receive(0xdd, member(2, 40, 40, 100), 101.2)
        self.assertFalse(c.tick(5, 101.2))
        self.own(101.3, 18, 69)
        self.assertEqual(c.tick(6, 101.3), struct.pack("<BBHI", 0xe8, 4, 6, 2))
        self.assertFalse(c.tick(7, 101.5))
        self.pose(0, 101.75)
        self.cast(101.75)
        c.receive(0x28, battle(), 104.3)
        self.own(104.4, 10, 38)
        c.receive(0xdd, member(2, 41, 40, 100), 104.4)
        c.receive(13, position(), 104.4)
        self.assertFalse(c.tick(8, 104.5))
        c.receive(13, position(), 114.3)
        self.assertEqual(c.tick(9, 114.3), struct.pack("<BBHI", 0xe8, 4, 9, 1))
        self.assertTrue(c.auto_cycle)

    def test_ko_raise_and_weakness_cap_prevent_early_stand(self):
        c = self.c
        self.cast()
        self.own(101, 0, 0, hp=0)
        self.assertTrue(c.dead)
        self.assertFalse(c.follow)
        self.assertIsNone(c.casting)
        self.assertEqual(c.tick(1, 101, "/rest"), b"")
        c.receive(0xf9, struct.pack("<IHB", 1, 3, 1), 101.1)
        self.assertEqual(c.tick(2, 101.2)[0], 0x1a)
        self.assertEqual(c.tick(3, 101.3), b"")
        self.own(102, 0, 0, hp=20)
        self.assertFalse(c.dead)
        self.assertFalse(c.follow)
        self.assertIsNone(c.raise_offer)
        c.autorest = True
        c.receive(0xdd, member(2, 60, 40, 100), 103)
        c.receive(13, position(), 103)
        self.assertIn(b"OOM", c.tick(4, 103))
        c.receive(13, position(), 113)
        self.own(113, 0, 0)
        self.assertEqual(c.tick(5, 113)[0], 0xe8)
        self.pose(33, 114)
        self.own(235, 6, 100)
        c.tick(6, 235)
        self.assertTrue(c.autorest)
        self.assertEqual(c.rest, "resting")
        self.own(236, 26, 100)
        self.assertEqual(c.tick(7, 236)[0], 0xe8)
        self.assertEqual(c.rest, "standing")

    def test_manual_rest_and_unknown_state_do_not_auto_cast(self):
        c = self.c
        c.autorest = True
        c.tick(1, 100, "/rest")
        self.pose(33, 101)
        c.receive(0xdd, member(2, 20, 40, 100), 101)
        self.own(101, 8, 31)
        self.assertEqual(c.tick(2, 101), b"")
        self.assertFalse(c.auto_cycle)
        c.tick(3, 102, "/stand")
        c.tick(4, 109)
        self.assertEqual(c.rest, "unknown")
        self.assertFalse(c.autorest)
        self.assertIsNone(c.casting)

    def test_emergency_is_cancelled_if_health_changes_before_stand_confirmation(self):
        c = self.c
        self.rest()
        c.receive(0xdd, member(2, 15, 40, 100), 101.25)
        self.own(101.25, 8, 31)
        self.assertEqual(c.tick(1, 101.25)[0], 0xe8)
        c.receive(0xdd, member(2, 60, 40, 100), 101.5)
        self.pose(0, 101.75)
        self.assertFalse(c.tick(2, 101.75))
        self.assertTrue(c.recovering)
        self.assertIsNone(c.preparing)
        self.assertEqual(c.pos, (0, 0, 0))

    def test_autorest_off_wakes_without_enabling_follow_or_autoheal(self):
        c = self.c
        c.follow = c.autoheal = False
        self.rest()
        self.assertEqual(c.set_autorest(False), (True, None))
        self.assertEqual(c.tick(1, 101.25), struct.pack("<BBHI", 0xe8, 4, 1, 2))
        self.pose(0, 101.5)
        self.assertFalse(c.recovering or c.follow or c.autoheal)

    def test_terminal_autorest_on_recognizes_exact_line_and_starts_recovery(self):
        c = self.c
        self.own(100, 2, 7)
        payload = c.tick(1, 100, "/autorest on\n")

        self.assertTrue(c.last_command_recognized)
        self.assertIn("AUTOREST ON — below 8 MP, party OOM enabled.", self.output.getvalue())
        self.assertTrue(c.autorest)
        self.assertTrue(c.recovering)
        self.assertNotEqual(payload, b"")

    def test_unknown_terminal_command_is_identified_without_echoing_input(self):
        secret_text = "/not-a-command private-secret-value\n"
        self.c.tick(1, 100, secret_text)

        output = self.output.getvalue()
        self.assertFalse(self.c.last_command_recognized)
        self.assertIn("Unknown command rejected (session fingerprint ", output)
        self.assertIn("input text suppressed", output)
        self.assertNotIn("private-secret-value", output)
        self.assertIn("/autorest on announces OOM", output)

    def test_recovery_ignores_leader_movement_combat_damage_and_distance(self):
        c = self.c
        self.rest()
        self.assertTrue(c.recovering)
        starting_position = c.pos

        # Exotaru moves well beyond follow range, fights another target, and
        # takes damage that remains outside the 40% emergency threshold.
        c.receive(13, position(x=80), 101.1)
        c.receive(0x28, battle(actor=2, target=3), 101.2)
        c.receive(0xdd, member(2, 45, 40, 100), 101.3)
        self.own(101.3, 2, 7)
        payload = c.tick(4, 101.3)

        self.assertEqual(c.rest, "resting")
        self.assertTrue(c.recovering)
        self.assertTrue(c.follow)
        self.assertEqual(c.pos, starting_position)
        self.assertNotEqual(payload[:1], b"\xe8")  # no stand request
        self.assertNotEqual(payload[:1], b"\x1a")  # no Cure request

        # Repeated fresh observations of a distant leader still cannot release
        # recovery or advance the follower's local movement position.
        c.receive(13, position(x=90), 104.0)
        c.receive(0xdd, member(2, 43, 40, 100), 104.0)
        self.own(104.0, 2, 7)
        payload = c.tick(5, 104.0)
        self.assertEqual(c.rest, "resting")
        self.assertTrue(c.recovering)
        self.assertEqual(c.pos, starting_position)
        self.assertNotEqual(payload[:1], b"\xe8")
        self.assertNotEqual(payload[:1], b"\x1a")

    def test_emergency_cure_uses_inclusive_40_percent_gate_and_all_blockers(self):
        c = self.c
        self.rest()

        # Sufficient MP and a valid nearby target at 41% must not interrupt
        # recovery. Exactly 40% becomes eligible once the MP gate also passes.
        self.own(101.1, 18, 69)
        c.receive(0xdd, member(2, 41, 40, 100), 101.1)
        self.assertFalse(c.tick(4, 101.1))
        self.assertEqual(c.rest, "resting")
        self.assertTrue(c.recovering)

        self.own(101.2, 7, 27)
        c.receive(0xdd, member(2, 40, 40, 100), 101.2)
        payload = c.tick(5, 101.2)
        self.assertNotEqual(payload[:1], b"\xe8")
        self.assertEqual(c.rest, "resting")

        # A dead target blocks even at the threshold with sufficient MP.
        self.own(101.3, 18, 69)
        c.receive(0xdd, member(2, 0, 40, 0), 101.3)
        payload = c.tick(6, 101.3)
        self.assertNotEqual(payload[:1], b"\xe8")
        self.assertEqual(c.rest, "resting")

        # A living target outside Cure range remains ineligible.
        c.receive(0xdd, member(2, 40, 40, 100), 101.4)
        c.receive(13, position(x=20), 101.4)
        payload = c.tick(7, 101.4)
        self.assertNotEqual(payload[:1], b"\xe8")
        self.assertEqual(c.rest, "resting")

        # A stale position also blocks the emergency until a fresh one arrives.
        c.receive(13, position(x=4), 90.0)
        payload = c.tick(8, 101.5)
        self.assertNotEqual(payload[:1], b"\xe8")
        self.assertNotEqual(payload[:1], b"\x1a")
        self.assertEqual(c.rest, "resting")

        # A target from another zone is not a valid party target.
        c.party[2] = 11
        payload = c.tick(9, 101.55)
        self.assertNotEqual(payload[:1], b"\xe8")
        self.assertNotEqual(payload[:1], b"\x1a")
        self.assertEqual(c.rest, "resting")
        c.party[2] = 10

        c.receive(13, position(x=4), 101.6)
        c.receive(0xdd, member(2, 40, 40, 100), 101.6)
        self.own(101.6, 18, 69)
        self.assertEqual(c.tick(10, 101.6), struct.pack("<BBHI", 0xe8, 4, 10, 2))
        self.assertEqual(c.rest, "standing")
        self.assertTrue(c.recovering)

    def test_interrupted_emergency_recovers_with_over_eight_mp_and_holds_follow_until_full(self):
        c = self.c
        self.rest()
        self.own(101.1, 18, 69)
        c.receive(0xdd, member(2, 40, 40, 100), 101.1)
        self.assertEqual(c.tick(4, 101.1), struct.pack("<BBHI", 0xe8, 4, 4, 2))
        self.pose(0, 101.2)
        c.receive(13, position(), 101.2)

        self.cast(101.2)
        c.receive(0x29, message(16, param=0), 101.8)
        self.assertTrue(c.recovering)
        self.assertEqual(c.cure_ready, 106.8)

        # The cast was interrupted. Keep emergency need present during the
        # recast window; it cannot trigger another Cure or release follow.
        self.own(102.0, 10, 38)
        c.receive(0xdd, member(2, 40, 40, 100), 102.0)
        before = c.pos
        payload = c.tick(5, 102.0)
        self.assertTrue(c.recovering)
        self.assertEqual(c.pos, before)
        self.assertNotEqual(payload[:1], b"\x1a")

        # Once Exotaru is above the emergency threshold, MP 10 is still below
        # full recovery but above the original 8 MP trigger. Recovery resumes.
        self.own(112.0, 10, 38)
        c.receive(0xdd, member(2, 41, 40, 100), 112.0)
        self.assertEqual(c.tick(6, 112.0), struct.pack("<BBHI", 0xe8, 4, 6, 1))
        self.assertTrue(c.recovering)
        self.assertTrue(c.auto_cycle)
        self.assertEqual(c.pos, before)
        self.pose(33, 112.1)

        # No follow movement is allowed for partial HP/MP. Full recovery first
        # requests standing; only then may the controller leave recovery.
        self.own(114.0, 12, 46, hp=80)
        c.receive(13, position(x=30), 114.0)
        payload = c.tick(7, 114.0)
        self.assertNotEqual(payload[:1], b"\xe8")
        self.assertTrue(c.recovering)
        self.assertEqual(c.pos, before)

        self.own(115.0, 26, 100)
        self.assertEqual(c.tick(8, 115.0), struct.pack("<BBHI", 0xe8, 4, 8, 2))
        self.assertTrue(c.recovering)
        self.pose(0, 115.1)
        c.receive(13, position(x=20), 115.1)
        self.own(115.1, 26, 100)
        c.receive(0xdd, member(2, 60, 40, 100), 115.1)
        c.tick(9, 115.1)
        self.assertFalse(c.recovering)


if __name__ == "__main__":
    unittest.main()
