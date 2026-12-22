"""Offline Fields of Valor packet and event-sequencing tests."""
import contextlib
import io
import struct
import unittest

from compainion_control.ffxi_events import (
    event_end_packet, event_identity, talk_packet,
)
from tests.control.test_control_interface import load_script


def event34(unique_id, target_index, zone, event_id, page_mask=0):
    body = bytearray(48)
    struct.pack_into("<I", body, 0, unique_id)
    struct.pack_into("<I", body, 8, page_mask)
    struct.pack_into("<HHHHHH", body, 36, target_index, zone,
                     event_id, 0, zone, 0)
    return bytes(body)


class FieldsOfValorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load_script("psms_ffxi_control_v1.py", "fov_test")

    def setUp(self):
        self.output = io.StringIO()
        redirect = contextlib.redirect_stdout(self.output)
        redirect.__enter__()
        self.addCleanup(redirect.__exit__, None, None, None)
        self.c = self.mod.Controls(1)
        self.c.dead = False

    def test_event_packet_helpers_match_pinned_protocol_layout(self):
        self.assertEqual(talk_packet(7, 0x123), struct.pack(
            "<BBHIHH16x", 0x1a, 14, 7, 0, 0x123, 0))
        self.assertEqual(event_end_packet(8, 0x11223344, 0x123, 1, 0x15, 61, 50),
                         struct.pack("<BBHIIHHHH", 0x5b, 10, 8,
                                     0x11223344, 50, 0x123, 1, 0x15, 61))
        body = event34(0x11223344, 0x123, 0x15, 61)
        self.assertEqual(event_identity(0x34, body),
                         (0x11223344, 0x123, 0x15, 61))
        self.assertIsNone(event_identity(0x34, body[:40]))

    def test_terminal_command_runs_event_sequence_and_waits_for_each_reply(self):
        c = self.c
        c.follow = True
        talk = c.tick(7, 10.0, "/fov 3 0x123 nonrepeat")
        self.assertEqual(talk, talk_packet(7, 0x123))
        self.assertTrue(c.last_command_recognized)
        self.assertEqual(c.event_interaction.phase, "await_start")

        # Ignore unrelated event starts; learn the zone-specific event ID only
        # from a response tied to the requested NPC target index.
        c.receive(0x34, event34(0x11223344, 0x124, 0x15, 61), 10.1)
        self.assertEqual(c.tick(8, 10.2), b"")
        self.assertEqual(c.event_interaction.phase, "await_start")

        c.receive(0x34, event34(0x11223344, 0x123, 0x15, 61), 10.3)
        update = c.tick(9, 10.4)
        self.assertEqual(update, event_end_packet(9, 0x11223344, 0x123,
                                                  1, 0x15, 61, 50))
        self.assertEqual(c.event_interaction.phase, "await_update")

        # No update reply means no finish packet and therefore no registration
        # option is submitted prematurely.
        self.assertEqual(c.tick(10, 10.5), b"")
        self.assertEqual(c.event_interaction.phase, "await_update")

        c.receive(0x5c, struct.pack("<8I", 0, 0, 0, 0, 0, 0, 0, 0), 10.6)
        finish = c.tick(11, 10.7)
        self.assertEqual(finish, event_end_packet(11, 0x11223344, 0x123,
                                                  0, 0x15, 61, 50))
        self.assertEqual(c.event_interaction.phase, "await_finish")

        c.receive(0x52, struct.pack("<I", 1), 10.8)
        self.assertIsNone(c.event_interaction)
        self.assertIn("no explicit registration-success reply", self.output.getvalue())

    def test_all_fov_pages_map_to_server_options_and_invalid_requests_are_local(self):
        expected = {1: 18, 2: 34, 3: 50, 4: 66, 5: 82}
        for page, option in expected.items():
            with self.subTest(page=page):
                c = self.mod.Controls(1)
                c.dead = False
                self.assertEqual(c.tick(1, 1.0, f"/fov {page} 42 nonrepeat"), talk_packet(1, 42))
                self.assertEqual(c.event_interaction.option, option)
                self.assertFalse(c.event_interaction.repeat_regime)
        c = self.mod.Controls(1)
        c.dead = False
        self.assertEqual(c.tick(1, 1.0, "/fov 6 42 repeat"), b"")
        self.assertIsNone(c.event_interaction)
        self.assertEqual(c.tick(2, 1.1, "/fov 1 1024 repeat"), b"")
        self.assertIsNone(c.event_interaction)

    def test_repeat_flag_is_encoded_only_in_final_finish_option(self):
        expected = {1: 18, 2: 34, 3: 50, 4: 66, 5: 82}
        for page, base_option in expected.items():
            for choice, repeat_flag in (("nonrepeat", 0), ("repeat", 0x80000000)):
                with self.subTest(page=page, choice=choice):
                    c = self.mod.Controls(1)
                    c.dead = False
                    self.assertEqual(
                        c.tick(1, 1.0, f"/fov {page} 42 {choice}"),
                        talk_packet(1, 42))
                    c.receive(0x34, event34(0x22, 42, 0x15, 61), 1.1)
                    update = c.tick(2, 1.2)
                    self.assertEqual(update, event_end_packet(
                        2, 0x22, 42, 1, 0x15, 61, base_option))
                    c.receive(0x5c, struct.pack("<8I", *([0] * 8)), 1.3)
                    finish = c.tick(3, 1.4)
                    self.assertEqual(finish, event_end_packet(
                        3, 0x22, 42, 0, 0x15, 61,
                        base_option | repeat_flag))

    def test_repeat_choice_is_required_and_invalid_values_are_rejected(self):
        for command in ("/fov 1 42", "/fov 1 42 sometimes"):
            with self.subTest(command=command):
                c = self.mod.Controls(1)
                c.dead = False
                self.assertEqual(c.tick(1, 1.0, command), b"")
                self.assertIsNone(c.event_interaction)
        self.assertIn("repeat or nonrepeat", self.output.getvalue())

    def test_unavailable_zone_page_is_closed_without_submitting_page_option(self):
        c = self.c
        c.tick(1, 1.0, "/fov 3 42 repeat")
        c.receive(0x34, event34(0x22, 42, 0x15, 61, page_mask=1 << 3), 1.1)
        close = c.tick(2, 1.2)
        self.assertEqual(close, event_end_packet(2, 0x22, 42, 0, 0x15, 61, 0))
        self.assertEqual(c.event_interaction.phase, "await_finish")
        self.assertIn("not available", self.output.getvalue())
        self.assertTrue(c.event_interaction.cancelled)
        c.receive(0x52, struct.pack("<I", 1), 1.3)
        self.assertIsNone(c.event_interaction)
        self.assertIn("without registering", self.output.getvalue())

    def test_event_interaction_blocks_other_controller_packets_until_server_close(self):
        c = self.c
        c.pos = (0.0, 0.0, 0.0)
        c.follow = True
        c.tick(1, 1.0, "/fov 1 42 nonrepeat")
        self.assertEqual(c.tick(2, 1.1), b"")
        self.assertTrue(c.follow)
        self.assertEqual(c.event_interaction.phase, "await_start")


if __name__ == "__main__":
    unittest.main()
