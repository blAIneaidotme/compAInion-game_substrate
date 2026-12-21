import contextlib
import io
import tempfile
from pathlib import Path
import unittest

from tests.control.test_control_interface import load_script


class SpellCastTimingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load_script("psms_ffxi_control_v1.py", "cast_timing_test")

    @staticmethod
    def success_packet(caster_id=1, target_id=2):
        fields = ((8, 32, caster_id), (40, 6, 1), (50, 4, 4), (54, 32, 1),
                  (118, 32, target_id), (150, 4, 1), (198, 10, 7))
        bits = 0
        for start, width, value in fields:
            bits |= value << start
        return bits.to_bytes(26, "little")

    def controls(self, timings):
        c = self.mod.Controls(1, spell_cast_times=timings)
        c.dead = False
        c.follow = True
        c.target = 2
        c.party = {1: 10, 2: 10}
        c.party_observed_at = 10.0
        c.names[2] = b"exotaru"
        c.labels[2] = "Exotaru"
        c.indices[2] = 4
        c.pos = (0.0, 0.0, 0.0)
        c.visible[2] = ((1.0, 0.0, 0.0), 10.0)
        c.vitals = {1: ((100, 50, 100, 100), 10.0),
                    2: ((50, 40, 50, 100), 10.0)}
        return c

    def arm_cast(self, controls, spell_id, sent_at):
        controls.start_spell_cast(2, spell_id)
        with contextlib.redirect_stdout(io.StringIO()):
            result = controls.mark_cast_packet_sent(sent_at)
        return result

    def test_land_sand_boat_yaml_cast_time_field_is_loaded_in_seconds(self):
        source = """meta: {}
spells:
  cure:
    id: 1
    cast_time: 2
  cure_ii:
    id: 2
    cast_time: 2.25
  cure_iii:
    id: 3
    cast_time: 2.5
  missing_example:
    id: 9
    recast_time: 5
"""
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory) / "data"
            data.mkdir()
            (data / "spells.yaml").write_text(source, encoding="utf-8")
            timings = self.mod.load_spell_cast_times(Path(directory))
        self.assertEqual(timings[1], ("Cure", 2.0))
        self.assertEqual(timings[2], ("Cure II", 2.25))
        self.assertEqual(timings[3], ("Cure III", 2.5))
        self.assertEqual(timings[9], ("Missing Example", None))
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual(self.mod.load_spell_cast_times(Path(directory)), {})

    def test_auto_cure_starts_spell_specific_wait_after_packet_send(self):
        c = self.controls({1: ("Cure", 2.0)})
        payload = c.request_cure(17, 10.0, settled=True)
        self.assertEqual(payload[0], 0x1A)
        self.assertTrue(c.cast_packet_pending)
        self.assertIsNone(c.cast_wait_until)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertTrue(c.mark_cast_packet_sent(10.2))
        self.assertEqual(c.cast_wait_until, 12.2)
        self.assertEqual(c.casting, (2, 10.2))

    def test_different_spells_use_their_own_cast_durations(self):
        c = self.controls({1: ("Cure", 2.0), 2: ("Cure II", 2.25),
                           3: ("Cure III", 2.5)})
        for spell_id, expected in ((1, 2.0), (2, 2.25), (3, 2.5)):
            c.cast_wait_until = None
            c.cast_wait_expired = False
            c.cast_wait_missing = False
            self.arm_cast(c, spell_id, 100.0)
            self.assertEqual(c.cast_wait_until, 100.0 + expected)
            self.assertEqual(c.cast_wait_duration, expected)

    def test_early_server_confirmation_does_not_bypass_wait_and_follow_resumes_at_expiry(self):
        c = self.controls({1: ("Cure", 2.0)})
        logs = io.StringIO()
        c.start_spell_cast(2, 1)
        with contextlib.redirect_stdout(logs):
            c.mark_cast_packet_sent(10.0)
            c.cast_result(0x28, self.success_packet(), 10.4)
        self.assertIsNone(c.casting)
        self.assertEqual(c.hold_for, 2)
        steps = []
        c.step = lambda now, dt: steps.append(now)
        with contextlib.redirect_stdout(io.StringIO()):
            c.tick(1, 11.999)
        self.assertEqual(steps, [])
        self.assertEqual(c.hold_for, 2)
        with contextlib.redirect_stdout(logs):
            c.tick(1, 12.0)
        self.assertEqual(steps, [12.0])
        self.assertIsNone(c.hold_for)
        text = logs.getvalue()
        cast_at = text.index("CAST INITIATED — Cure")
        expiry_at = text.index("CAST WAIT EXPIRED — Cure")
        resume_at = text.index("FOLLOW RESUMED — Exotaru")
        self.assertLess(cast_at, expiry_at)
        self.assertLess(expiry_at, resume_at)
        self.assertIn("configured casting duration 2.000 seconds", text)

    def test_wait_expiry_before_server_confirmation_keeps_follow_suspended(self):
        c = self.controls({1: ("Cure", 2.0)})
        self.arm_cast(c, 1, 20.0)
        steps = []
        c.step = lambda now, dt: steps.append(now)
        with contextlib.redirect_stdout(io.StringIO()):
            c.tick(1, 22.0)
        self.assertTrue(c.cast_wait_expired)
        self.assertIsNotNone(c.casting)
        self.assertEqual(c.hold_for, 2)
        self.assertEqual(steps, [])
        with contextlib.redirect_stdout(io.StringIO()):
            c.cast_result(0x28, self.success_packet(), 22.2)
        self.assertIsNone(c.casting)
        self.assertIsNone(c.hold_for)
        self.assertEqual(steps, [])
        with contextlib.redirect_stdout(io.StringIO()):
            c.tick(1, 22.21)
        self.assertEqual(steps, [22.21])

    def test_repeated_cast_extends_pending_wait_and_later_cast_resets_it(self):
        c = self.controls({1: ("Cure", 2.0), 2: ("Cure II", 2.25)})
        self.arm_cast(c, 1, 30.0)
        c.finish_cast(30.5)
        self.arm_cast(c, 2, 30.75)
        self.assertEqual(c.cast_wait_until, 33.0)
        self.assertEqual(c.cast_wait_name, "Cure II")
        self.assertFalse(c.cast_wait_expired)

        c.finish_cast(32.5)
        c.advance_cast_wait(33.0)
        self.assertTrue(c.cast_wait_expired)
        self.assertIsNone(c.hold_for)
        self.arm_cast(c, 1, 34.0)
        self.assertEqual(c.cast_wait_until, 36.0)
        self.assertFalse(c.cast_wait_expired)
        self.assertEqual(c.hold_for, 2)

    def test_missing_timing_keeps_follow_suspended_even_after_action_state_clears(self):
        c = self.controls({})
        self.arm_cast(c, 99, 40.0)
        self.assertTrue(c.cast_wait_missing)
        c.finish_cast(50.0)
        steps = []
        c.step = lambda now, dt: steps.append(now)
        with contextlib.redirect_stdout(io.StringIO()):
            c.tick(1, 500.0)
        self.assertEqual(steps, [])
        self.assertEqual(c.hold_for, 2)
        self.assertTrue(c.follow_suspended_for_cast(500.0))

    def test_cast_timeout_does_not_clear_unknown_action_state_or_resume_follow(self):
        c = self.controls({1: ("Cure", 2.0)})
        self.arm_cast(c, 1, 60.0)
        steps = []
        c.step = lambda now, dt: steps.append(now)
        with contextlib.redirect_stdout(io.StringIO()):
            c.tick(1, 67.1)
            c.tick(1, 68.0)
        self.assertIsNotNone(c.casting)
        self.assertTrue(c.cast_timed_out)
        self.assertTrue(c.follow_suspended_for_cast(68.0))
        self.assertEqual(steps, [])


if __name__ == "__main__":
    unittest.main()
