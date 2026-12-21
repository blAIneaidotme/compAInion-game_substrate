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


def position(x=4, index=4, flags=5, pose=0):
    return struct.pack("<IHBxfff7xB", 2, index, flags, x, 0, 0, pose)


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


if __name__ == "__main__":
    unittest.main()
