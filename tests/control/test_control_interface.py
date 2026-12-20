import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import socket
import stat
import struct
import tempfile
import threading
import time
import unittest

from compainion_control.ffxi import CAPABILITY_DEFINITIONS, FFXIAdapter
from compainion_control.journal import AuditHealth, EventJournal
from compainion_control.protocol import ProtocolError, Request, encode_response, parse_request
from compainion_control.server import (EventLoopHeartbeat, QueuedRequest, RequestBroker,
                                       UnixControlServer)

ROOT = Path(__file__).resolve().parents[2]


def load_script(name, module_name):
    spec = importlib.util.spec_from_file_location(module_name, ROOT / name)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def new_controls(now=None):
    now = time.monotonic() if now is None else now
    mod = load_script("psms_ffxi_control_v1.py", "controlled_ffxi_test")
    c = mod.Controls(1)
    c.dead = False
    c.party = {1: 10, 2: 10}
    c.names = {2: b"exotaru"}
    c.target = 2
    c.party_observed_at = now
    c.vitals = {1: ((100, 100, 100, 100), now),
                2: ((75, 50, 75, 50), now)}
    c.indices[2] = 4
    c.visible[2] = ((1.0, 2.0, 3.0), now)
    return mod, c


def response_bytes(raw):
    return json.loads(raw.decode("utf-8"))


def new_broker(journal=None, queue_capacity=32, dedup_capacity=4096):
    journal = journal or EventJournal()
    health = AuditHealth()
    return RequestBroker(journal, health, queue_capacity=queue_capacity,
                         dedup_capacity=dedup_capacity)


def request_frame(request_id="r1", operation="status", arguments=None):
    envelope = {"protocol": "compainion-control", "version": 2,
                "request_id": request_id, "operation": operation,
                "arguments": {} if arguments is None else arguments}
    return (json.dumps(envelope, separators=(",", ":")) + "\n").encode()


class FakePacketSendBoundary:
    def __init__(self):
        self.sent = []

    def send(self, packet):
        self.sent.append(bytes(packet))
        return len(packet)


class ControlInterfaceTests(unittest.TestCase):
    def test_terminal_outcome_preparation_failure_leaves_claimed_record_untouched(self):
        class CopyFailure:
            def __deepcopy__(self, memo):
                raise RuntimeError("injected outcome copy failure")

        bad_outcomes = (
            {"outcome": "read_completed", "result": CopyFailure()},
            {"outcome": "read_completed", "result": object()},
        )
        transitions = (
            ("complete", "completed", {"outcome": "read_completed", "result": {}}),
            ("mark_indeterminate", "indeterminate",
             {"outcome": "confirmation_unknown", "reason": "test", "result": None}),
        )
        for method_name, expected_state, good_outcome in transitions:
            for bad_outcome in bad_outcomes:
                with self.subTest(method=method_name, bad_outcome=type(bad_outcome["result"]).__name__):
                    item = QueuedRequest(Request("terminal-copy", "status", {}))
                    self.assertTrue(item.claim())
                    with self.assertRaises((RuntimeError, TypeError)):
                        getattr(item, method_name)(bad_outcome)
                    self.assertEqual(item.state, "claimed")
                    self.assertIsNone(item.outcome)
                    self.assertFalse(item.done.is_set())

                    getattr(item, method_name)(good_outcome)
                    self.assertEqual(item.state, expected_state)
                    self.assertEqual(item.outcome["outcome"], good_outcome["outcome"])
                    self.assertTrue(item.done.is_set())

    def test_protocol_is_strict_and_typed(self):
        request = parse_request(request_frame("x1", "set_follow", {"enabled": True}))
        self.assertEqual((request.operation, request.arguments["enabled"]), ("set_follow", True))
        for frame in (
            request_frame(arguments={"surprise": True}),
            request_frame(operation="set_follow", arguments={"enabled": 1}),
            request_frame(operation="set_follow", arguments={"enabled": True, "extra": 1}),
            request_frame(operation="recent_events", arguments={"after": True}),
            request_frame(operation="recent_events", arguments={"limit": False}),
            request_frame(operation="recent_events", arguments={"limit": 101}),
            request_frame(operation="shell", arguments={"command": "x"}),
            b'{"protocol":"compainion-control","protocol":"compainion-control"}\n',
        ):
            with self.assertRaises(ProtocolError):
                parse_request(frame.rstrip(b"\n"))

        v1 = request_frame().replace(b'"version":2', b'"version":1')
        with self.assertRaises(ProtocolError) as raised:
            parse_request(v1.rstrip(b"\n"))
        self.assertEqual(raised.exception.code, "unsupported_version")

    def test_snapshots_are_copied_and_report_freshness(self):
        _, c = new_controls(100.0)
        journal = EventJournal()
        adapter = FFXIAdapter(c, journal, wall_clock=lambda: "fixed", monotonic=lambda: 105.0)
        party = adapter.snapshot("party", {})
        vitals = adapter.snapshot("vitals", {})
        self.assertEqual(party["observation_state"], "fresh")
        self.assertEqual(party["observed_age_seconds"], 5.0)
        self.assertTrue(vitals["members"]["2"]["fresh"])
        c.party.clear()
        c.vitals[2] = ((0, 0, 0, 0), 105.0)
        self.assertEqual(len(party["members"]), 2)
        self.assertEqual(vitals["members"]["2"]["hp"], 75)
        self.assertTrue(c.watch_vitals is False)

    def test_fake_authoritative_events_update_observation_timestamps(self):
        _, c = new_controls()
        now = 123.0
        roster = bytearray(16)
        roster[0] = 0
        roster[4:16] = (2).to_bytes(4, "little") + (4).to_bytes(2, "little") + b"\0\0" + (10).to_bytes(2, "little") + b"\0\0"
        c.receive(0xC8, bytes(roster), now)
        self.assertEqual(c.party_observed_at, now)
        position = bytearray(20)
        position[7] = 12
        import struct
        struct.pack_into("<fff", position, 8, 2.0, 3.0, 4.0)
        c.receive(10, bytes(position), now + 1)
        self.assertEqual(c.position_observed_at, now + 1)

    def test_party_observation_boundary_and_diagnostic(self):
        _, c = new_controls(40.0)
        self.assertEqual(c.party_observation_age(100.0), 60.0)
        self.assertEqual(c.party_observation_state(100.0), "fresh")
        adapter = FFXIAdapter(c, EventJournal(), monotonic=lambda: 100.0)
        snapshot = adapter.snapshot("party", {})
        self.assertEqual(snapshot["observed_age_seconds"], 60.0)
        self.assertEqual(snapshot["observation_state"], "fresh")
        c.party_observed_at = 39.999
        self.assertGreater(c.party_observation_age(100.0), 60.0)
        self.assertEqual(c.party_observation_state(100.0), "stale")
        snapshot = adapter.snapshot("party", {})
        self.assertEqual(snapshot["observation_state"], "stale")
        c.party_observed_at = 101.0
        self.assertLess(c.party_observation_age(100.0), 0)
        self.assertEqual(c.party_observation_state(100.0), "stale")
        adapter = FFXIAdapter(c, EventJournal(), monotonic=lambda: 100.0)
        snapshot = adapter.snapshot("party", {})
        self.assertEqual(snapshot["observation_state"], "stale")
        self.assertEqual(snapshot["observation_diagnostic"], "monotonic_clock_regression")
        c.party_observed_at = None
        self.assertEqual(c.party_observation_state(100.0), "never_observed")
        snapshot = adapter.snapshot("target", {})
        self.assertIsNone(snapshot["observation_diagnostic"])

    def test_independent_setters_and_disable_under_unknown_or_stale_state(self):
        _, c = new_controls()
        c.accept = False
        self.assertEqual(c.set_follow(True), (True, None))
        self.assertTrue(c.follow)
        self.assertFalse(c.accept)
        self.assertEqual(c.set_party_accept(True), (False, "already_grouped_with_target"))
        self.assertFalse(c.accept)
        c.target = None
        self.assertEqual(c.set_party_accept(True), (True, None))
        c.party_observed_at = None
        c.follow = True
        self.assertEqual(c.set_follow(False), (True, None))
        c.autoheal = True
        c.autorest = True
        c.dead = None
        c.party_observed_at = -100.0
        self.assertEqual(c.set_autoheal(False), (True, None))
        self.assertEqual(c.set_autorest(False), (True, None))
        self.assertEqual(c.set_raise_accept(False), (True, None))

    def test_autoheal_disable_preserves_active_cast_and_cancels_preparation(self):
        _, c = new_controls()
        c.autoheal = True
        c.auto_pending = True
        c.preparing = 2
        self.assertEqual(c.set_autoheal(False), (True, None))
        self.assertFalse(c.autoheal)
        self.assertFalse(c.auto_pending)
        self.assertIsNone(c.preparing)
        c.autoheal = True
        c.casting = (2, 99.0)
        self.assertEqual(c.set_autoheal(False), (True, None))
        self.assertFalse(c.autoheal)
        self.assertEqual(c.casting, (2, 99.0))

    def test_autorest_does_not_turn_manual_rest_into_auto_cycle(self):
        _, c = new_controls()
        c.rest = "resting"
        c.auto_cycle = False
        self.assertEqual(c.set_autorest(False), (True, None))
        self.assertFalse(c.auto_cycle)
        self.assertEqual(c.rest, "resting")
        c.autorest = True
        c.dead = True
        self.assertEqual(c.set_autorest(False), (True, None))

    def test_raise_mode_and_offer_are_separate_from_confirmation(self):
        _, c = new_controls()
        self.assertEqual(c.set_raise_accept(False), (True, None))
        c.dead, c.raise_offer = True, 5
        self.assertEqual(c.tick(2, time.monotonic()), b"")
        self.assertEqual(c.set_raise_accept(True), (True, None))
        packet = c.tick(2, time.monotonic())
        self.assertTrue(packet)
        self.assertTrue(c.raise_sent)
        self.assertEqual(c.set_raise_accept(False), (True, None))
        self.assertTrue(c.raise_sent)  # a mode toggle cannot retract a sent packet

    def test_legacy_terminal_commands_keep_baseline_behavior(self):
        historical = load_script("psms_ffxi_cast_retry_v3.py", "historical_ffxi_test")
        successor = load_script("psms_ffxi_control_v1.py", "successor_cli_test")
        for command in ("follow", "party", "stop", "autoheal off", "autorest off"):
            old, new = historical.Controls(1), successor.Controls(1)
            old.dead = new.dead = False
            old.target = new.target = None
            with contextlib.redirect_stdout(io.StringIO()):
                old_payload = old.command(command, 7, 10.0)
                new_payload = new.command(command, 7, 10.0)
            self.assertEqual(old_payload, new_payload, command)
            for field in ("follow", "accept", "autoheal", "autorest", "invite", "watch_vitals"):
                self.assertEqual(getattr(old, field), getattr(new, field), (command, field))

    def test_capabilities_expose_enabled_controllability_and_effectiveness(self):
        _, c = new_controls(40.0)
        journal = EventJournal()
        adapter = FFXIAdapter(c, journal, monotonic=lambda: 100.0)
        capabilities = adapter.snapshot("capabilities", {})["capabilities"]
        self.assertEqual(len(capabilities), len(CAPABILITY_DEFINITIONS))
        by_id = {cap["id"]: cap for cap in capabilities}
        heal = by_id["healing.automatic"]
        self.assertFalse(heal["enabled"])
        self.assertEqual(heal["effective"], "no")
        self.assertEqual(heal["controllable"]["enable"], "available")
        c.autoheal = True
        c.party_observed_at = 39.0
        c.autorest = True
        c.follow = True
        capabilities = adapter.snapshot("capabilities", {})["capabilities"]
        by_id = {cap["id"]: cap for cap in capabilities}
        heal = by_id["healing.automatic"]
        self.assertEqual(heal["effective"], "unknown")
        self.assertEqual(heal["effectiveness_reason"], "party_observation_stale")
        self.assertEqual(by_id["recovery.automatic"]["effective"], "unknown")
        self.assertEqual(by_id["movement.follow"]["effective"], "unknown")
        c.party_observed_at = 100.0
        c.target = None
        capabilities = adapter.snapshot("capabilities", {})["capabilities"]
        by_id = {cap["id"]: cap for cap in capabilities}
        follow = by_id["movement.follow"]
        self.assertEqual(follow["controllable"]["enable"], "unavailable")
        self.assertEqual(by_id["healing.automatic"]["controllable"]["enable"], "unavailable")
        c.party_observed_at = None
        c.autoheal = c.autorest = True
        capabilities = adapter.snapshot("capabilities", {})["capabilities"]
        by_id = {cap["id"]: cap for cap in capabilities}
        self.assertEqual(by_id["healing.automatic"]["controllable"]["enable"], "unknown")
        self.assertEqual(by_id["recovery.automatic"]["controllable"]["enable"], "unknown")
        self.assertTrue(all("description" in cap for cap in capabilities))

    def test_follow_effectiveness_uses_monotonic_three_second_boundary(self):
        _, c = new_controls(100.0)
        c.follow = True
        c.pos = (0.0, 0.0, 0.0)
        c.visible[2] = ((1.0, 0.0, 0.0), 100.0)
        adapter = FFXIAdapter(c, EventJournal(), monotonic=lambda: 103.0)
        follow = {cap["id"]: cap for cap in adapter.snapshot("capabilities", {})["capabilities"]}["movement.follow"]
        self.assertEqual(follow["effective"], "yes")
        self.assertEqual(follow["effectiveness_reason"], "follow_controller_prerequisites_met")
        adapter.monotonic = lambda: 103.001
        follow = {cap["id"]: cap for cap in adapter.snapshot("capabilities", {})["capabilities"]}["movement.follow"]
        self.assertEqual(follow["effective"], "no")
        self.assertEqual(follow["effectiveness_reason"], "target_position_stale")
        c.dead = None
        adapter.monotonic = lambda: 103.0
        follow = {cap["id"]: cap for cap in adapter.snapshot("capabilities", {})["capabilities"]}["movement.follow"]
        self.assertEqual(follow["effective"], "unknown")
        self.assertEqual(follow["effectiveness_reason"], "alive_state_not_observed")

    def test_follow_capability_handles_zone_distance_and_malformed_positions(self):
        _, c = new_controls(100.0)
        c.follow = True
        c.pos = (0.0, 0.0, 0.0)
        c.visible[2] = ((35.0, 0.0, 0.0), 100.0)
        adapter = FFXIAdapter(c, EventJournal(), monotonic=lambda: 100.0)

        def follow_capability():
            return {cap["id"]: cap for cap in adapter.snapshot("capabilities", {})["capabilities"]}["movement.follow"]

        self.assertEqual(follow_capability()["effective"], "yes")
        c.visible[2] = ((35.001, 0.0, 0.0), 100.0)
        self.assertEqual(follow_capability()["effectiveness_reason"],
                         "target_zone_or_distance_precondition_failed")
        c.visible[2] = ((1.0, 0.0, 0.0), 100.0)
        c.party[2] = 11
        self.assertEqual(follow_capability()["effective"], "no")
        c.party[2] = 10
        for point in ((float("nan"), 0.0, 0.0), (1.0, 2.0), (1.0, "bad", 3.0)):
            c.visible[2] = (point, 100.0)
            result = follow_capability()
            self.assertEqual(result["effective"], "no")
            self.assertEqual(result["effectiveness_reason"], "target_position_invalid")
        c.follow = False
        c.party_observed_at = time.monotonic()
        adapter.monotonic = lambda: c.party_observed_at
        self.assertEqual(follow_capability()["effective"], "no")
        self.assertEqual(c.set_follow(True), (True, None))
        c.follow = True
        c.visible.pop(2)
        self.assertEqual(follow_capability()["effectiveness_reason"],
                         "target_position_not_observed")
        c.pos = (float("nan"), 0.0, 0.0)
        self.assertEqual(follow_capability()["effectiveness_reason"],
                         "controller_position_invalid")

    def test_enable_prerequisites_and_disable_remain_consistent(self):
        _, c = new_controls()
        c.dead = None
        c.party_observed_at = time.monotonic()
        self.assertEqual(c.set_follow(True), (False, "alive_state_not_confirmed"))
        self.assertEqual(c.set_autoheal(True), (False, "alive_state_not_confirmed"))
        self.assertEqual(c.set_autorest(True), (False, "alive_state_not_confirmed"))
        c.follow = c.autoheal = c.autorest = True
        c.party_observed_at = 39.0
        self.assertEqual(c.set_follow(False), (True, None))
        self.assertEqual(c.set_autoheal(False), (True, None))
        self.assertEqual(c.set_autorest(False), (True, None))
        self.assertEqual(c.set_party_accept(False), (True, None))
        self.assertEqual(c.set_raise_accept(False), (True, None))

    def test_setter_contract_and_never_observed_party_acceptance(self):
        _, c = new_controls()
        c.target = None
        c.party_observed_at = None
        self.assertEqual(c.set_party_accept(True), (True, None))
        c.dead = False
        for method in (c.set_follow, c.set_party_accept, c.set_autoheal,
                       c.set_autorest, c.set_raise_accept):
            result = method("yes")
            self.assertIsInstance(result, tuple)
            self.assertEqual(len(result), 2)
            self.assertFalse(result[0])
            self.assertIsInstance(result[1], str)
        adapter = FFXIAdapter(c, EventJournal())
        by_id = {cap["id"]: cap for cap in adapter.snapshot("capabilities", {})["capabilities"]}
        party_accept = by_id["party.invite_acceptance"]
        self.assertTrue(party_accept["enabled"])
        self.assertEqual(party_accept["controllable"]["enable"], "available")
        self.assertEqual(party_accept["effective"], "unknown")
        recent = by_id["diagnostics.recent_events"]["operations"][0]["argument_schema"]
        self.assertEqual(recent["limit"], {"type": "integer", "minimum": 1,
                                            "maximum": 100, "default": 50,
                                            "required": False})

    def test_capability_enable_availability_matches_setter_prerequisites(self):
        setter_ops = {
            "movement.follow": "set_follow",
            "party.invite_acceptance": "set_party_accept",
            "healing.automatic": "set_autoheal",
            "recovery.automatic": "set_autorest",
            "resurrection.raise_acceptance": "set_raise_accept",
        }
        for cap_id, method_name in setter_ops.items():
            _, c = new_controls()
            if cap_id == "party.invite_acceptance":
                c.target = None
            adapter = FFXIAdapter(c, EventJournal())
            capability = {item["id"]: item for item in
                          adapter.snapshot("capabilities", {})["capabilities"]}[cap_id]
            self.assertEqual(capability["controllable"]["enable"], "available", cap_id)
            self.assertTrue(getattr(c, method_name)(True)[0], cap_id)

        _, c = new_controls()
        c.party_observed_at = time.monotonic() - 61
        adapter = FFXIAdapter(c, EventJournal())
        by_id = {item["id"]: item for item in adapter.snapshot("capabilities", {})["capabilities"]}
        for cap_id, method_name in (("movement.follow", "set_follow"),
                                    ("party.invite_acceptance", "set_party_accept"),
                                    ("healing.automatic", "set_autoheal"),
                                    ("recovery.automatic", "set_autorest")):
            self.assertEqual(by_id[cap_id]["controllable"]["enable"], "unknown", cap_id)
            accepted, reason = getattr(c, method_name)(True)
            self.assertFalse(accepted, cap_id)
            self.assertEqual(reason, "party_observation_stale", cap_id)

    def test_adapter_rejects_cross_thread_snapshot_and_execution(self):
        _, c = new_controls()
        adapter = FFXIAdapter(c, EventJournal())
        errors = []

        def call():
            for operation in (lambda: adapter.snapshot("status", {}),
                              lambda: adapter.execute(Request("x", "set_follow", {"enabled": True}))):
                try:
                    operation()
                except RuntimeError as exc:
                    errors.append(str(exc))

        thread = threading.Thread(target=call)
        thread.start()
        thread.join()
        self.assertEqual(len(errors), 2)
        self.assertFalse(c.follow)

    def test_journal_is_deep_copied_bounded_and_incremental(self):
        journal = EventJournal(capacity=2)
        details = {"nested": {"value": 1}}
        event = journal.append("requested", details=details)
        details["nested"]["value"] = 2
        event["details"]["nested"]["value"] = 3
        journal.append("controller_accepted")
        journal.append("server_confirmed")
        page = journal.read(after=0, limit=1)
        self.assertTrue(page["truncated"])
        self.assertEqual(page["events"][0]["type"], "controller_accepted")
        self.assertEqual(page["next_cursor"], page["events"][-1]["cursor"])
        next_page = journal.read(after=page["next_cursor"], limit=10)
        self.assertEqual(next_page["events"][0]["type"], "server_confirmed")
        page["events"][0]["details"]["new"] = True
        self.assertNotIn("new", journal.read(after=1, limit=1)["events"][0]["details"])
        with self.assertRaises(TypeError):
            journal.append("bad", details={"opaque": object()})

    def test_event_loop_claim_skips_cancelled_and_terminal_wins(self):
        mod, c = new_controls()
        journal = EventJournal()
        adapter = FFXIAdapter(c, journal)
        broker = new_broker(journal)
        cancelled = broker.admit(Request("cancelled", "set_follow", {"enabled": True}), "i1").record
        self.assertTrue(broker.cancel_if_queued(cancelled, "test_cancel"))
        self.assertTrue(mod.process_control_request(broker, adapter, journal, ready=True,
                                                    leaving=False, controls_quit=False,
                                                    terminal_line=None))
        self.assertFalse(c.follow)
        terminal = broker.admit(Request("conflict", "set_follow", {"enabled": True}), "i2").record
        c.follow = True
        c.accept = True
        with contextlib.redirect_stdout(io.StringIO()):
            c.tick(1, time.monotonic(), "/stop")
        self.assertTrue(mod.process_control_request(broker, adapter, journal, ready=True,
                                                    leaving=False, controls_quit=False,
                                                    terminal_line="/stop"))
        self.assertEqual(terminal.execution_view()["reason"], "terminal_command_priority")
        self.assertFalse(c.follow)
        logout = broker.admit(Request("logout", "set_follow", {"enabled": True}), "i3").record
        mod.process_control_request(broker, adapter, journal, ready=True, leaving=False,
                                    controls_quit=True, terminal_line="/logout")
        self.assertEqual(logout.execution_view()["reason"], "companion_shutting_down")
        not_ready = broker.admit(Request("early", "status", {}), "i4").record
        mod.process_control_request(broker, adapter, journal, ready=False, leaving=False,
                                    controls_quit=False, terminal_line=None)
        self.assertEqual(not_ready.execution_view()["reason"], "companion_not_ready")

    def test_event_loop_handles_outgoing_payload_and_only_one_request_per_iteration(self):
        mod, c = new_controls()
        journal = EventJournal()
        adapter = FFXIAdapter(c, journal)
        broker = new_broker(journal)
        first = broker.admit(Request("one", "set_raise_accept", {"enabled": False}), "i1").record
        second = broker.admit(Request("two", "set_raise_accept", {"enabled": True}), "i2").record
        outgoing_payload = b"existing-controller-payload"
        self.assertTrue(outgoing_payload)
        self.assertTrue(mod.process_control_request(broker, adapter, journal, ready=True,
                                                    leaving=False, controls_quit=False,
                                                    terminal_line=None))
        self.assertEqual(first.execution_view()["outcome"], "controller_accepted")
        self.assertEqual(broker.requests.qsize(), 1)
        self.assertEqual(second.state, "queued")
        self.assertTrue(mod.process_control_request(broker, adapter, journal, ready=True,
                                                    leaving=False, controls_quit=False,
                                                    terminal_line=None))
        self.assertEqual(second.execution_view()["outcome"], "controller_accepted")
        self.assertEqual(broker.requests.qsize(), 0)

    def test_deduplication_replays_original_and_rejects_conflicts(self):
        journal = EventJournal()
        broker = new_broker(journal)
        request = Request("same-id", "set_follow", {"enabled": True})
        first = broker.admit(request, "ingress-1")
        duplicate = broker.admit(request, "ingress-2")
        conflict = broker.admit(Request("same-id", "set_follow", {"enabled": False}),
                                "ingress-3")
        self.assertEqual(first.disposition, "accepted")
        self.assertEqual(duplicate.disposition, "duplicate_in_progress")
        self.assertIs(duplicate.record, first.record)
        self.assertEqual(conflict.disposition, "conflict")
        self.assertEqual(broker.requests.qsize(), 1)
        self.assertIs(broker.claim_next(), first.record)
        broker.complete(first.record, {"outcome": "controller_accepted", "reason": None,
                                       "result": {"enabled": True},
                                       "server_confirmation": "not_required"})
        replay = broker.admit(request, "ingress-4")
        self.assertEqual(replay.disposition, "replayed")
        self.assertEqual(replay.record.execution_view()["outcome"], "controller_accepted")
        self.assertEqual(broker.requests.qsize(), 0)

    def test_deduplication_capacity_fails_closed_and_config_is_bounded(self):
        for invalid in (True, 255, 16385, 1.5):
            with self.assertRaises(ValueError):
                new_broker(dedup_capacity=invalid)
        broker = new_broker(queue_capacity=256, dedup_capacity=256)
        for index in range(256):
            result = broker.admit(Request(f"id-{index}", "status", {}), f"i-{index}")
            self.assertEqual(result.disposition, "accepted")
        rejected = broker.admit(Request("overflow", "status", {}), "overflow-ingress")
        self.assertEqual(rejected.disposition, "rejected")
        self.assertEqual(rejected.reason, "dedup_capacity_exhausted")
        self.assertNotIn("overflow", broker._records)
        self.assertEqual(broker.requests.qsize(), 256)

    def test_admission_fatal_recovery_before_and_during_queue_insert(self):
        class InjectedFatal(BaseException):
            pass

        # qsize fails before put_started: the reserved ID becomes a terminal rejection.
        broker = new_broker()
        broker.requests.qsize = lambda: (_ for _ in ()).throw(InjectedFatal())
        with self.assertRaises(InjectedFatal):
            broker.admit(Request("before", "status", {}), "before-i")
        self.assertEqual(broker._records["before"].state, "rejected")
        self.assertEqual(broker.requests.maxsize, 32)

        # put raises before insertion: qsize delta is zero and the ID is rejected.
        broker = new_broker()
        broker.requests.put_nowait = lambda item: (_ for _ in ()).throw(InjectedFatal())
        with self.assertRaises(InjectedFatal):
            broker.admit(Request("not-inserted", "status", {}), "not-i")
        self.assertEqual(broker._records["not-inserted"].state, "rejected")
        self.assertEqual(broker.requests.qsize(), 0)

        # put inserts, then raises before returning: qsize reconciliation preserves one item.
        broker = new_broker()
        original_put = broker.requests.put_nowait

        def insert_then_fatal(item):
            original_put(item)
            raise InjectedFatal()

        broker.requests.put_nowait = insert_then_fatal
        with self.assertRaises(InjectedFatal):
            broker.admit(Request("inserted", "status", {}), "inserted-i")
        self.assertEqual(broker._records["inserted"].state, "queued")
        claimed = broker.claim_next()
        self.assertEqual(claimed.request.request_id, "inserted")
        broker.complete(claimed, {"outcome": "read_completed", "result": {},
                                  "reason": None, "server_confirmation": "not_applicable"})
        self.assertEqual(broker._records["inserted"].state, "completed")

    def test_admission_fatal_during_queued_transition_recovers_once(self):
        class InjectedFatal(BaseException):
            pass

        broker = new_broker()
        original = QueuedRequest.mark_queued
        calls = []

        def mark_then_fatal(item):
            original(item)
            calls.append(True)
            if len(calls) == 1:
                raise InjectedFatal()

        QueuedRequest.mark_queued = mark_then_fatal
        try:
            with self.assertRaises(InjectedFatal):
                broker.admit(Request("transition", "status", {}), "transition-i")
        finally:
            QueuedRequest.mark_queued = original
        self.assertEqual(broker._records["transition"].state, "queued")
        self.assertEqual(broker.requests.qsize(), 1)
        self.assertEqual(broker.claim_next().request.request_id, "transition")

    def test_admission_journal_fatal_preserves_queue_and_invariant_failure_fails_closed(self):
        class InjectedFatal(BaseException):
            pass

        class FatalQueueJournal(EventJournal):
            def append(self, event_type, *args, **kwargs):
                if event_type == "queue_inserted":
                    raise InjectedFatal("fault during admission journal")
                return super().append(event_type, *args, **kwargs)

        journal = FatalQueueJournal()
        health = AuditHealth()
        broker = RequestBroker(journal, health)
        with self.assertRaises(InjectedFatal):
            broker.admit(Request("journal-fatal", "status", {}), "i")
        self.assertEqual(broker._records["journal-fatal"].state, "queued")
        self.assertEqual(broker.requests.qsize(), 1)
        self.assertEqual(health.snapshot()["append_failures_total"], 1)
        self.assertEqual(broker.claim_next().request.request_id, "journal-fatal")

        broker = new_broker(queue_capacity=2)
        shutdown_requested = threading.Event()
        broker.set_shutdown_callback(shutdown_requested.set)
        original_qsize = broker.requests.qsize
        values = iter((0, 2))

        def inconsistent_qsize():
            try:
                return next(values)
            except StopIteration:
                return original_qsize()

        broker.requests.qsize = inconsistent_qsize
        with self.assertRaises(SystemExit):
            # The put succeeds, then an injected fatal exception forces qsize
            # reconciliation to detect the deliberately inconsistent delta.
            original_put = broker.requests.put_nowait

            def put_then_fatal(item):
                original_put(item)
                raise SystemExit("injected invariant boundary")

            broker.requests.put_nowait = put_then_fatal
            broker.admit(Request("invariant", "status", {}), "i2")
        self.assertFalse(broker.accepting)
        self.assertEqual(broker.requests.qsize(), 0)
        self.assertEqual(broker._records["invariant"].state, "indeterminate")
        self.assertEqual(broker.audit_health.snapshot()["invariant_faults_total"], 1)
        self.assertTrue(shutdown_requested.is_set())

    def test_audit_health_counts_append_failures_and_heartbeat_is_diagnostic(self):
        class FailingJournal(EventJournal):
            def append(self, *args, **kwargs):
                raise OSError("offline test failure")

        health = AuditHealth()
        broker = RequestBroker(FailingJournal(), health)
        admitted = broker.admit(Request("audit", "status", {}), "audit-i")
        self.assertEqual(admitted.record.state, "queued")
        self.assertEqual(health.snapshot()["append_failures_total"], 1)
        self.assertFalse(health.snapshot()["healthy"])

        clock = [100.0]
        heartbeat = EventLoopHeartbeat(monotonic=lambda: clock[0], stall_seconds=10)
        clock[0] = 111.0
        observed = heartbeat.observe()
        self.assertEqual(observed["age_seconds"], 11.0)
        self.assertTrue(heartbeat.snapshot()["stalled"])
        clock[0] = 112.0
        self.assertIsNone(heartbeat.observe())
        heartbeat.beat()
        self.assertFalse(heartbeat.snapshot()["stalled"])

    def test_server_observes_heartbeat_stall_and_status_reports_resumed_progress(self):
        mod, controls = new_controls(now=500.0)
        journal = EventJournal()
        clock = [500.0]
        heartbeat = EventLoopHeartbeat(monotonic=lambda: clock[0], stall_seconds=10.0)
        broker = new_broker(journal)
        adapter = FFXIAdapter(controls, journal, monotonic=lambda: clock[0],
                              heartbeat=heartbeat)
        server = UnixControlServer("unused.sock", broker, heartbeat=heartbeat)

        # Model completed owner-loop iterations using the same process-then-beat
        # order as visit(); ordinary progress does not report a stall.
        for request_id in ("heartbeat-1", "heartbeat-2"):
            record = broker.admit(Request(request_id, "status", {}), request_id).record
            self.assertTrue(mod.process_control_request(
                broker, adapter, journal, ready=True, leaving=False,
                controls_quit=False, terminal_line=None))
            self.assertEqual(record.execution_view()["outcome"], "read_completed")
            clock[0] += 0.25
            heartbeat.beat()
        self.assertEqual(heartbeat.snapshot()["iteration"], 2)
        self.assertEqual(heartbeat.snapshot()["last_heartbeat_monotonic"], 500.5)
        server._observe_heartbeat()
        self.assertFalse(heartbeat.snapshot()["stalled"])

        # Advance past the configured threshold without an owner-loop beat.
        clock[0] = 511.0
        server._observe_heartbeat()
        self.assertTrue(heartbeat.snapshot()["stalled"])
        server._observe_heartbeat()
        stall_events = [event for event in journal.read()["events"]
                        if event["type"] == "event_loop_stall_observed"]
        self.assertEqual(len(stall_events), 1)

        # A completed iteration after resume clears the diagnostic. The next
        # owner-loop status request sees that updated heartbeat snapshot.
        clock[0] = 512.0
        heartbeat.beat()
        modes_before = (controls.follow, controls.accept, controls.autoheal,
                        controls.autorest, controls.autoraise)
        status_record = broker.admit(Request("heartbeat-status", "status", {}), "status-i").record
        self.assertTrue(mod.process_control_request(
            broker, adapter, journal, ready=True, leaving=False,
            controls_quit=False, terminal_line=None))
        status_outcome = status_record.execution_view()
        self.assertEqual(status_outcome["outcome"], "read_completed")
        self.assertFalse(status_outcome["result"]["event_loop_health"]["stalled"])
        self.assertEqual(status_outcome["result"]["event_loop_health"]["iteration"], 3)
        self.assertEqual(status_outcome["result"]["event_loop_health"]["age_seconds"], 0.0)
        self.assertEqual((controls.follow, controls.accept, controls.autoheal,
                          controls.autorest, controls.autoraise), modes_before)

    def test_claimed_baseexception_is_completed_as_indeterminate_before_reraise(self):
        class InjectedFatal(BaseException):
            pass

        class FatalAdapter:
            def execute(self, request, on_commit=None):
                raise InjectedFatal("fault after claim")

        mod, _ = new_controls()
        journal = EventJournal()
        broker = new_broker(journal)
        record = broker.admit(Request("fatal-exec", "status", {}), "fatal-i").record
        with self.assertRaises(InjectedFatal):
            mod.process_control_request(broker, FatalAdapter(), journal, ready=True,
                                        leaving=False, controls_quit=False,
                                        terminal_line=None)
        self.assertEqual(record.state, "indeterminate")
        self.assertTrue(record.done.is_set())
        self.assertEqual(record.execution_view()["outcome"], "confirmation_unknown")
        self.assertIsNone(broker.claim_next())

    def test_setter_commit_is_preserved_if_adapter_outcome_construction_raises(self):
        class InjectedFatal(BaseException):
            pass

        mod, controls = new_controls()
        journal = EventJournal()
        broker = new_broker(journal)
        request = Request("commit-before-build", "set_raise_accept", {"enabled": False})
        record = broker.admit(request, "commit-i").record
        adapter = FFXIAdapter(controls, journal)

        def fail_after_capture(captured):
            self.assertEqual(captured["outcome"], "controller_accepted")
            raise InjectedFatal("after setter commit, before adapter result")

        adapter._build_setter_outcome = fail_after_capture
        with self.assertRaises(InjectedFatal):
            mod.process_control_request(broker, adapter, journal, ready=True,
                                        leaving=False, controls_quit=False,
                                        terminal_line=None)
        self.assertFalse(controls.autoraise)
        self.assertEqual(record.state, "completed")
        self.assertEqual(record.execution_view()["outcome"], "controller_accepted")
        self.assertTrue(record.done.is_set())
        self.assertEqual(broker.admit(request, "retry-i").record.execution_view()["outcome"],
                         "controller_accepted")

    def test_execution_journal_failure_after_setter_commit_keeps_recorded_success(self):
        class FailingTerminalJournal(EventJournal):
            def append(self, event_type, *args, **kwargs):
                if event_type == "execution_completed":
                    raise OSError("offline terminal journal fault")
                return super().append(event_type, *args, **kwargs)

        mod, controls = new_controls()
        journal = FailingTerminalJournal()
        health = AuditHealth()
        broker = RequestBroker(journal, health)
        request = Request("journal-after-commit", "set_raise_accept", {"enabled": False})
        record = broker.admit(request, "journal-i").record
        adapter = FFXIAdapter(controls, journal, audit_health=health)
        self.assertTrue(mod.process_control_request(broker, adapter, journal, ready=True,
                                                    leaving=False, controls_quit=False,
                                                    terminal_line=None))
        self.assertFalse(controls.autoraise)
        self.assertEqual(record.state, "completed")
        self.assertEqual(record.execution_view()["outcome"], "controller_accepted")
        self.assertEqual(health.snapshot()["append_failures_by_event_type"],
                         {"execution_completed": 1})

    def test_response_delivery_failure_cannot_reexecute_committed_setter(self):
        class FailingClient:
            def sendall(self, data):
                raise OSError("offline response loss")

        journal = EventJournal()
        broker = new_broker(journal)
        request = Request("commit-once", "set_raise_accept", {"enabled": False})
        record = broker.admit(request, "i1").record
        claimed = broker.claim_next()
        _, controls = new_controls()
        adapter = FFXIAdapter(controls, journal)
        outcome = adapter.execute(request)
        broker.complete(claimed, outcome)
        server = UnixControlServer("unused.sock", broker)
        self.assertFalse(server._send(FailingClient(), request.request_id,
                                      request.operation, "i1", "accepted", None,
                                      record.execution_view()))
        self.assertEqual(controls.autoraise, False)
        self.assertEqual(record.state, "completed")
        replay = broker.admit(request, "i2")
        self.assertEqual(replay.disposition, "replayed")
        self.assertEqual(replay.record.execution_view()["outcome"], "controller_accepted")
        events = [event for event in journal.read()["events"]
                  if event["request_id"] == request.request_id]
        self.assertEqual(sum(event["type"] == "execution_completed" for event in events), 1)
        self.assertEqual(sum(event["type"] == "response_delivery_unknown" for event in events), 1)
        retained = server.recent_delivery_attempts()
        self.assertEqual(len(retained), 1)
        self.assertEqual(retained[0]["request_id"], request.request_id)
        self.assertEqual(retained[0]["delivery_attempt_id"],
                         next(event["details"]["delivery_attempt_id"] for event in events
                              if event["type"] == "response_delivery_unknown"))
        self.assertEqual(retained[0]["state"], "unknown")

    def test_delivery_history_retains_success_failure_and_multiple_attempts(self):
        class SuccessfulClient:
            def sendall(self, data):
                self.data = data

        class FailingClient:
            def sendall(self, data):
                raise OSError("offline ambiguous send")

        journal = EventJournal()
        broker = new_broker(journal)
        request = Request("multi-delivery", "set_raise_accept", {"enabled": False})
        record = broker.admit(request, "execution-ingress").record
        self.assertIs(broker.claim_next(), record)
        _, controls = new_controls()
        adapter = FFXIAdapter(controls, journal)
        broker.complete(record, adapter.execute(request))
        execution_before = record.execution_view()
        server = UnixControlServer("unused.sock", broker, delivery_history_capacity=4)

        self.assertTrue(server._send(SuccessfulClient(), request.request_id,
                                     request.operation, "delivery-one", "replayed", None,
                                     execution_before))

        import compainion_control.server as server_module
        original_encode = server_module.encode_response
        server_module.encode_response = lambda *args, **kwargs: (_ for _ in ()).throw(
            ValueError("offline encoding fault"))
        try:
            self.assertFalse(server._send(SuccessfulClient(), request.request_id,
                                          request.operation, "delivery-two", "replayed", None,
                                          execution_before))
        finally:
            server_module.encode_response = original_encode

        self.assertFalse(server._send(FailingClient(), request.request_id,
                                      request.operation, "delivery-three", "replayed", None,
                                      execution_before))
        attempts = server.recent_delivery_attempts()
        self.assertEqual([attempt["state"] for attempt in attempts],
                         ["delivered", "failed", "unknown"])
        self.assertTrue(all(attempt["request_id"] == request.request_id
                            for attempt in attempts))
        self.assertEqual(len({attempt["delivery_attempt_id"] for attempt in attempts}), 3)
        self.assertEqual(record.execution_view(), execution_before)

    def test_delivery_history_is_bounded(self):
        class SuccessfulClient:
            def sendall(self, data):
                pass

        server = UnixControlServer("unused.sock", new_broker(),
                                   delivery_history_capacity=2)
        for request_id in ("old", "middle", "new"):
            self.assertTrue(server._send(SuccessfulClient(), request_id, "status",
                                         f"ingress-{request_id}", "rejected", "test", None))
        attempts = server.recent_delivery_attempts()
        self.assertEqual(len(attempts), 2)
        self.assertEqual([attempt["request_id"] for attempt in attempts], ["middle", "new"])
        self.assertTrue(all(attempt["state"] == "delivered" for attempt in attempts))

    def test_response_construction_failure_preserves_setter_commit(self):
        class CapturingClient:
            def sendall(self, data):
                raise AssertionError("encoding failure must happen before sendall")

        journal = EventJournal()
        broker = new_broker(journal)
        request = Request("encode-once", "set_raise_accept", {"enabled": False})
        record = broker.admit(request, "i1").record
        self.assertIs(broker.claim_next(), record)
        _, controls = new_controls()
        adapter = FFXIAdapter(controls, journal)
        captured = adapter.execute(request)
        broker.complete(record, captured)
        self.assertFalse(controls.autoraise)

        import compainion_control.server as server_module
        original_encode = server_module.encode_response
        server_module.encode_response = lambda *args, **kwargs: (_ for _ in ()).throw(
            ValueError("offline response-construction fault"))
        try:
            server = UnixControlServer("unused.sock", broker)
            self.assertFalse(server._send(CapturingClient(), request.request_id,
                                          request.operation, "i1", "accepted", None,
                                          record.execution_view()))
        finally:
            server_module.encode_response = original_encode
        self.assertEqual(record.state, "completed")
        self.assertEqual(record.execution_view()["outcome"], "controller_accepted")
        self.assertEqual(broker.admit(request, "i2").disposition, "replayed")

    def test_protocol_v2_response_has_independent_ingress_execution_and_delivery_ids(self):
        raw = encode_response("rid", "status", ingress_id="frame-1",
                              delivery_attempt_id="delivery-1",
                              ingress_disposition="duplicate_in_progress",
                              execution={"request_id": "rid", "operation": "status",
                                         "state": "claimed", "outcome": None,
                                         "reason": None, "result": None})
        value = response_bytes(raw)
        self.assertEqual(value["version"], 2)
        self.assertEqual(value["ingress"]["disposition"], "duplicate_in_progress")
        self.assertEqual(value["execution"]["state"], "claimed")
        self.assertEqual(value["ingress_id"], "frame-1")
        self.assertEqual(value["delivery_attempt_id"], "delivery-1")

    def test_socket_permissions_are_private(self):
        with tempfile.TemporaryDirectory() as directory:
            os.chmod(directory, 0o700)
            broker = new_broker(queue_capacity=1)
            server = UnixControlServer(Path(directory) / "control.sock", broker).start()
            try:
                self.assertEqual(stat.S_IMODE(os.stat(server.path).st_mode), 0o600)
                self.assertEqual(os.stat(directory).st_mode & 0o077, 0)
            finally:
                server.stop()

    def test_claim_cancel_race_is_atomic(self):
        for _ in range(50):
            item = QueuedRequest(Request("race", "status", {}))
            gate = threading.Barrier(3)
            outcome = []

            def claimant():
                gate.wait()
                outcome.append(("claim", item.claim()))

            def canceller():
                gate.wait()
                outcome.append(("cancel", item.cancel_if_queued()))

            a = threading.Thread(target=claimant)
            b = threading.Thread(target=canceller)
            a.start(); b.start(); gate.wait(); a.join(); b.join()
            winners = [name for name, won in outcome if won]
            self.assertEqual(len(winners), 1)
            if winners[0] == "claim":
                self.assertEqual(item._state, "claimed")
                self.assertFalse(item.done.is_set())
                self.assertFalse(item.cancel_if_queued())
            else:
                self.assertEqual(item._state, "cancelled")
                self.assertTrue(item.done.is_set())
                self.assertFalse(item.claim())
                with self.assertRaises(RuntimeError):
                    item.complete(b"never")

    def test_shutdown_racing_with_enqueue_cancels_or_rejects_without_stranding(self):
        broker = new_broker(queue_capacity=1)
        entered_put = threading.Event()
        release_put = threading.Event()
        original_put = broker.requests.put_nowait

        def gated_put(item):
            entered_put.set()
            self.assertTrue(release_put.wait(1))
            return original_put(item)

        broker.requests.put_nowait = gated_put
        admission = []
        producer = threading.Thread(target=lambda: admission.append(
            broker.admit(Request("shutdown-race", "status", {}), "race-i")))
        producer.start()
        self.assertTrue(entered_put.wait(1))
        shutdown_done = threading.Event()
        shutdown = threading.Thread(target=lambda: (broker.close_admission(),
                                                    shutdown_done.set()))
        shutdown.start()
        release_put.set()
        producer.join(timeout=2)
        shutdown.join(timeout=2)
        self.assertFalse(producer.is_alive())
        self.assertFalse(shutdown.is_alive())
        self.assertTrue(shutdown_done.is_set())
        self.assertEqual(len(admission), 1)
        record = broker._records["shutdown-race"]
        self.assertEqual(record.state, "cancelled")
        self.assertTrue(record.done.is_set())
        self.assertEqual(broker.requests.qsize(), 0)
        self.assertFalse(broker.accepting)

    def test_shutdown_closes_admission_before_competing_enqueue(self):
        journal = EventJournal()
        broker = new_broker(journal, queue_capacity=2)
        prior = broker.admit(Request("before-shutdown", "status", {}), "prior-i").record
        self.assertEqual(prior.state, "queued")

        drain_entered = threading.Event()
        release_drain = threading.Event()
        original_get = broker.requests.get_nowait
        gated_once = threading.Event()

        def gated_get_nowait():
            if not gated_once.is_set():
                gated_once.set()
                drain_entered.set()
                if not release_drain.wait(1):
                    raise TimeoutError("test did not release shutdown drain")
            return original_get()

        broker.requests.get_nowait = gated_get_nowait
        shutdown_done = threading.Event()
        shutdown = threading.Thread(target=lambda: (broker.close_admission(),
                                                    shutdown_done.set()))
        shutdown.start()
        self.assertTrue(drain_entered.wait(1))
        self.assertFalse(broker.accepting)
        self.assertFalse(broker.admission_lock.acquire(blocking=False))

        enqueue_started = threading.Event()
        enqueue_done = threading.Event()
        result = []

        def competing_enqueue():
            enqueue_started.set()
            result.append(broker.admit(Request("after-shutdown", "status", {}), "late-i"))
            enqueue_done.set()

        producer = threading.Thread(target=competing_enqueue)
        producer.start()
        self.assertTrue(enqueue_started.wait(1))
        self.assertFalse(enqueue_done.wait(0.05))
        release_drain.set()
        shutdown.join(timeout=2)
        producer.join(timeout=2)

        self.assertFalse(shutdown.is_alive())
        self.assertFalse(producer.is_alive())
        self.assertTrue(shutdown_done.is_set())
        self.assertTrue(enqueue_done.is_set())
        self.assertEqual(result[0].disposition, "rejected")
        self.assertEqual(result[0].reason, "companion_shutting_down")
        self.assertIsNone(result[0].record)
        self.assertNotIn("after-shutdown", broker._records)
        self.assertEqual(prior.state, "cancelled")
        self.assertTrue(prior.done.is_set())
        self.assertEqual(broker.requests.qsize(), 0)
        self.assertIsNone(broker.claim_next())

        events = journal.read()["events"]
        prior_events = [event["type"] for event in events
                        if event["request_id"] == "before-shutdown"]
        late_events = [event for event in events
                       if event["request_id"] == "after-shutdown"]
        self.assertIn("queue_inserted", prior_events)
        self.assertEqual(prior_events.count("preclaim_cancelled"), 1)
        self.assertEqual([event["type"] for event in late_events], ["transport_rejected"])
        self.assertEqual(late_events[0]["details"]["reason"], "companion_shutting_down")

    def test_broker_claim_and_cancel_race_has_one_winner_and_no_stranded_item(self):
        for iteration in range(30):
            broker = new_broker(queue_capacity=1)
            record = broker.admit(Request(f"race-{iteration}", "status", {}), "i").record
            gate = threading.Barrier(3)
            results = []

            def claim():
                gate.wait()
                results.append(("claim", broker.claim_next()))

            def cancel():
                gate.wait()
                results.append(("cancel", broker.cancel_if_queued(record, "race")))

            claimant = threading.Thread(target=claim)
            canceller = threading.Thread(target=cancel)
            claimant.start(); canceller.start(); gate.wait()
            claimant.join(timeout=1); canceller.join(timeout=1)
            self.assertFalse(claimant.is_alive())
            self.assertFalse(canceller.is_alive())
            if record.state == "claimed":
                self.assertFalse(record.done.is_set())
                broker.complete(record, {"outcome": "read_completed", "result": {},
                                         "reason": None,
                                         "server_confirmation": "not_applicable"})
            else:
                self.assertEqual(record.state, "cancelled")
                self.assertTrue(record.done.is_set())
            self.assertEqual(broker.requests.qsize(), 0)

    def test_bound_broker_rejects_claim_from_non_owner_thread(self):
        broker = new_broker()
        broker.admit(Request("owner", "status", {}), "i")
        broker.bind_consumer_thread()
        failures = []

        def wrong_thread_claim():
            try:
                broker.claim_next()
            except RuntimeError as exc:
                failures.append(str(exc))

        thread = threading.Thread(target=wrong_thread_claim)
        thread.start(); thread.join(timeout=1)
        self.assertFalse(thread.is_alive())
        self.assertEqual(failures, ["only the bound event-loop thread may claim requests"])
        self.assertEqual(broker._records["owner"].state, "queued")
        self.assertIs(broker.claim_next(), broker._records["owner"])

    def test_socket_queue_full_and_preclaim_timeout_never_execute(self):
        with tempfile.TemporaryDirectory() as directory:
            os.chmod(directory, 0o700)
            journal = EventJournal()
            broker = new_broker(journal, queue_capacity=1)
            broker.admit(Request("occupied", "status", {}), "prefill")
            server = UnixControlServer(Path(directory) / "control.sock", broker,
                                       request_timeout=0.05).start()
            try:
                with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
                    client.connect(server.path)
                    client.sendall(request_frame("full", "status"))
                    reply = response_bytes(client.recv(4096))
                self.assertEqual(reply["ingress"]["reason"], "request_queue_full")
            finally:
                server.stop()

        with tempfile.TemporaryDirectory() as directory:
            os.chmod(directory, 0o700)
            journal = EventJournal()
            broker = new_broker(journal, queue_capacity=1)
            server = UnixControlServer(Path(directory) / "control.sock", broker,
                                       request_timeout=0.05).start()
            try:
                with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
                    client.settimeout(2)
                    client.connect(server.path)
                    client.sendall(request_frame("cancel", "set_follow", {"enabled": True}))
                    reply = response_bytes(client.recv(4096))
                self.assertEqual(reply["ingress"]["disposition"], "accepted")
                self.assertEqual(reply["execution"]["state"], "cancelled")
                self.assertEqual(reply["execution"]["reason"], "event_loop_queue_timeout")
                record = broker._records["cancel"]
                self.assertEqual(record.state, "cancelled")
                self.assertFalse(record.claim())
            finally:
                server.stop()

    def test_socket_duplicate_in_progress_conflict_and_cached_replay_envelopes(self):
        with tempfile.TemporaryDirectory() as directory:
            os.chmod(directory, 0o700)
            journal = EventJournal()
            broker = new_broker(journal, queue_capacity=4)
            server = UnixControlServer(Path(directory) / "control.sock", broker,
                                       request_timeout=3).start()
            original = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            original.settimeout(2)
            original.connect(server.path)
            try:
                original.sendall(request_frame("dup", "set_raise_accept", {"enabled": False}))
                deadline = time.monotonic() + 1
                record = broker._records.get("dup")
                while record is None and time.monotonic() < deadline:
                    time.sleep(0.005)
                    record = broker._records.get("dup")
                self.assertIsNotNone(record)
                self.assertIs(broker.claim_next(), record)

                with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as duplicate:
                    duplicate.settimeout(2)
                    duplicate.connect(server.path)
                    duplicate.sendall(request_frame("dup", "set_raise_accept",
                                                    {"enabled": False}))
                    in_progress = response_bytes(duplicate.recv(4096))
                self.assertEqual(in_progress["ingress"]["disposition"],
                                 "duplicate_in_progress")
                self.assertEqual(in_progress["execution"]["state"], "claimed")

                with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as conflict:
                    conflict.settimeout(2)
                    conflict.connect(server.path)
                    conflict.sendall(request_frame("dup", "set_raise_accept",
                                                    {"enabled": True}))
                    conflict_response = response_bytes(conflict.recv(4096))
                self.assertEqual(conflict_response["ingress"]["disposition"], "conflict")
                self.assertIsNone(conflict_response["execution"])

                broker.complete(record, {"outcome": "controller_accepted", "reason": None,
                                         "result": {"enabled": False},
                                         "server_confirmation": "not_required"})
                completed = response_bytes(original.recv(4096))
                self.assertEqual(completed["execution"]["outcome"], "controller_accepted")
                self.assertNotEqual(completed["delivery_attempt_id"],
                                    in_progress["delivery_attempt_id"])

                with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as retry:
                    retry.settimeout(2)
                    retry.connect(server.path)
                    retry.sendall(request_frame("dup", "set_raise_accept",
                                                {"enabled": False}))
                    replay = response_bytes(retry.recv(4096))
                self.assertEqual(replay["ingress"]["disposition"], "replayed")
                self.assertEqual(replay["execution"]["outcome"], "controller_accepted")
                self.assertEqual(broker.requests.qsize(), 0)
            finally:
                original.close()
                server.stop()

    def test_protocol_v2_retry_of_indeterminate_request_replays_without_reexecution(self):
        class InjectedFatal(BaseException):
            pass

        class FatalAdapter:
            def __init__(self):
                self.calls = 0

            def execute(self, request, on_commit=None):
                self.calls += 1
                raise InjectedFatal("offline indeterminate execution")

        with tempfile.TemporaryDirectory() as directory:
            os.chmod(directory, 0o700)
            journal = EventJournal()
            broker = new_broker(journal, queue_capacity=4)
            server = UnixControlServer(Path(directory) / "control.sock", broker,
                                       request_timeout=3).start()
            adapter = FatalAdapter()
            request_id = "indeterminate-retry"
            frame = request_frame(request_id, "status")
            try:
                with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as original:
                    original.settimeout(2)
                    original.connect(server.path)
                    original.sendall(frame)
                    deadline = time.monotonic() + 1
                    record = broker._records.get(request_id)
                    while record is None and time.monotonic() < deadline:
                        time.sleep(0.005)
                        record = broker._records.get(request_id)
                    self.assertIsNotNone(record)

                    with self.assertRaises(InjectedFatal):
                        mod = load_script("psms_ffxi_control_v1.py", "indeterminate_retry_test")
                        mod.process_control_request(broker, adapter, journal, ready=True,
                                                    leaving=False, controls_quit=False,
                                                    terminal_line=None)
                    original_reply = response_bytes(original.recv(4096))

                self.assertEqual(record.state, "indeterminate")
                self.assertEqual(original_reply["execution"]["outcome"],
                                 "confirmation_unknown")
                original_record = record.execution_view()
                self.assertEqual(adapter.calls, 1)
                self.assertEqual(broker.requests.qsize(), 0)

                with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as retry:
                    retry.settimeout(2)
                    retry.connect(server.path)
                    retry.sendall(frame)
                    retry_reply = response_bytes(retry.recv(4096))
                self.assertEqual(retry_reply["version"], 2)
                self.assertEqual(retry_reply["ingress"]["disposition"], "replayed")
                self.assertEqual(retry_reply["execution"], original_record)
                self.assertEqual(adapter.calls, 1)
                self.assertEqual(broker.requests.qsize(), 0)

                with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as conflict:
                    conflict.settimeout(2)
                    conflict.connect(server.path)
                    conflict.sendall(request_frame(request_id, "vitals"))
                    conflict_reply = response_bytes(conflict.recv(4096))
                self.assertEqual(conflict_reply["version"], 2)
                self.assertEqual(conflict_reply["ingress"]["disposition"], "conflict")
                self.assertIsNone(conflict_reply["execution"])
                self.assertEqual(record.execution_view(), original_record)
                self.assertEqual(adapter.calls, 1)
                self.assertEqual(broker.requests.qsize(), 0)
                terminal_events = [event for event in journal.read()["events"]
                                   if event["request_id"] == request_id
                                   and event["type"] == "execution_indeterminate"]
                self.assertEqual(len(terminal_events), 1)
            finally:
                server.stop()

    def test_client_disconnect_before_claim_does_not_cancel_queued_request(self):
        with tempfile.TemporaryDirectory() as directory:
            os.chmod(directory, 0o700)
            journal = EventJournal()
            broker = new_broker(journal, queue_capacity=2)
            server = UnixControlServer(Path(directory) / "control.sock", broker,
                                       request_timeout=3).start()
            mod, controls = new_controls()
            adapter = FFXIAdapter(controls, journal)
            client = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            client.settimeout(2)
            client.connect(server.path)
            client.sendall(request_frame("disconnect-before-claim", "status"))
            try:
                deadline = time.monotonic() + 1
                record = broker._records.get("disconnect-before-claim")
                while ((record is None or record.state != "queued")
                       and time.monotonic() < deadline):
                    time.sleep(0.005)
                    record = broker._records.get("disconnect-before-claim")
                self.assertIsNotNone(record)
                self.assertEqual(record.state, "queued")
                self.assertEqual(broker.requests.qsize(), 1)

                client.shutdown(socket.SHUT_RDWR)
                client.close()
                time.sleep(0.05)
                self.assertEqual(record.state, "queued")
                self.assertFalse(record.done.is_set())
                self.assertEqual(broker.requests.qsize(), 1)

                self.assertTrue(mod.process_control_request(
                    broker, adapter, journal, ready=True, leaving=False,
                    controls_quit=False, terminal_line=None))
                self.assertEqual(record.state, "completed")
                self.assertEqual(record.execution_view()["outcome"], "read_completed")
                self.assertTrue(record.done.is_set())
                self.assertEqual(broker.requests.qsize(), 0)
                self.assertIsNone(broker.claim_next())

                request_events = [event["type"] for event in journal.read()["events"]
                                  if event["request_id"] == "disconnect-before-claim"]
                self.assertIn("queue_inserted", request_events)
                self.assertIn("request_claimed", request_events)
                self.assertIn("execution_completed", request_events)
                self.assertNotIn("preclaim_cancelled", request_events)
                self.assertNotIn("lifecycle_rejected", request_events)
            finally:
                client.close()
                server.stop()

    def test_claimed_request_survives_disconnect_and_completes_once(self):
        with tempfile.TemporaryDirectory() as directory:
            os.chmod(directory, 0o700)
            journal = EventJournal()
            broker = new_broker(journal, queue_capacity=1)
            server = UnixControlServer(Path(directory) / "control.sock", broker,
                                       request_timeout=5).start()
            client = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            client.connect(server.path)
            client.sendall(request_frame("claimed", "set_raise_accept", {"enabled": False}))
            item = broker._records.get("claimed")
            deadline = time.monotonic() + 1
            while item is None and time.monotonic() < deadline:
                time.sleep(0.005)
                item = broker._records.get("claimed")
            self.assertIsNotNone(item)
            claimed = threading.Event()
            finish = threading.Event()
            calls = []

            def fake_event_loop():
                self.assertTrue(item.claim())
                claimed.set()
                self.assertTrue(finish.wait(2))
                calls.append("execute")
                journal.append("controller_accepted", "claimed", "set_raise_accept",
                               {"enabled": False})
                broker.complete(item, {"outcome": "controller_accepted", "reason": None,
                                       "result": {"raise_accept": False},
                                       "server_confirmation": "not_required"})

            loop = threading.Thread(target=fake_event_loop)
            loop.start()
            self.assertTrue(claimed.wait(1))
            client.close()
            finish.set()
            loop.join(timeout=2)
            self.assertFalse(loop.is_alive())
            server.stop()
            self.assertFalse(server._thread.is_alive())
            self.assertFalse(item.cancel_if_queued())
            self.assertEqual(calls, ["execute"])
            self.assertEqual(item.state, "completed")
            self.assertTrue(any(event["type"] == "controller_accepted"
                                and event["request_id"] == "claimed"
                                for event in journal.read()["events"]))

    def test_shutdown_cancels_unclaimed_request_once(self):
        with tempfile.TemporaryDirectory() as directory:
            os.chmod(directory, 0o700)
            journal = EventJournal()
            broker = new_broker(journal, queue_capacity=1)
            server = UnixControlServer(Path(directory) / "control.sock", broker,
                                       request_timeout=5).start()
            client = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            client.connect(server.path)
            client.sendall(request_frame("queued-shutdown", "status"))
            deadline = time.monotonic() + 1
            item = broker._records.get("queued-shutdown")
            while item is None and time.monotonic() < deadline:
                time.sleep(0.005)
                item = broker._records.get("queued-shutdown")
            self.assertIsNotNone(item)
            server.stop()
            self.assertEqual(item._state, "cancelled")
            self.assertFalse(server._thread.is_alive())
            cancellations = [event for event in journal.read()["events"]
                             if event["request_id"] == "queued-shutdown"
                             and event["details"].get("reason") == "transport_shutdown_before_claim"]
            self.assertEqual(len(cancellations), 1)
            self.assertEqual(client.recv(1024), b"")
            client.close()

    def test_shutdown_is_bounded_while_claimed_request_finishes_on_event_loop(self):
        with tempfile.TemporaryDirectory() as directory:
            os.chmod(directory, 0o700)
            journal = EventJournal()
            broker = new_broker(journal, queue_capacity=1)
            server = UnixControlServer(Path(directory) / "control.sock", broker,
                                       request_timeout=5).start()
            client = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            client.connect(server.path)
            client.sendall(request_frame("stalled", "set_raise_accept", {"enabled": False}))
            deadline = time.monotonic() + 1
            item = broker._records.get("stalled")
            while item is None and time.monotonic() < deadline:
                time.sleep(0.005)
                item = broker._records.get("stalled")
            self.assertIsNotNone(item)
            self.assertIs(broker.claim_next(), item)
            started = time.monotonic()
            server.stop()
            self.assertLess(time.monotonic() - started, 2.5)
            self.assertFalse(server._thread.is_alive())
            self.assertEqual(item._state, "claimed")
            # A later owner-loop completion remains valid after transport stop.
            broker.complete(item, {"outcome": "controller_accepted", "reason": None,
                                   "result": {"enabled": False},
                                   "server_confirmation": "not_required"})
            self.assertEqual(item.state, "completed")
            client.close()

    def test_mode_response_distinguishes_local_acceptance_from_server_confirmation(self):
        _, c = new_controls()
        adapter = FFXIAdapter(c, EventJournal())
        packet_boundary = FakePacketSendBoundary()
        outcome = adapter.execute(Request("mode1", "set_raise_accept",
                                          {"enabled": False}))
        self.assertEqual(outcome["outcome"], "controller_accepted")
        self.assertEqual(outcome["server_confirmation"], "not_required")
        self.assertEqual(packet_boundary.sent, [])

    def test_party_leave_protocol_validation_and_not_in_party_rejection(self):
        request = parse_request(request_frame("leave-valid", "party_leave"))
        self.assertEqual(request.operation, "party_leave")
        self.assertEqual(request.arguments, {})
        with self.assertRaises(ProtocolError):
            parse_request(request_frame("leave-extra", "party_leave", {"enabled": True}).rstrip(b"\n"))

        mod, controls = new_controls()
        controls.party = {2: 10}
        adapter = FFXIAdapter(controls, EventJournal())
        outcome = adapter.execute(request, seq=33, now=controls.party_observed_at)
        self.assertEqual(outcome["outcome"], "controller_rejected")
        self.assertEqual(outcome["reason"], "not_in_party")
        self.assertEqual(outcome["server_confirmation"], "not_applicable")

        capability = {item["id"]: item for item in adapter.snapshot(
            "capabilities", {})["capabilities"]}["party.leave"]
        self.assertEqual(capability["controllable"]["execute"], "unavailable")
        self.assertEqual(capability["effectiveness_reason"], "not_in_party")

        controls.party = {controls.cid: 10, 2: 10}
        controls.party_observed_at = time.monotonic() - 61.0
        stale = adapter.execute(request, seq=35, now=time.monotonic())
        self.assertEqual(stale["outcome"], "controller_rejected")
        self.assertEqual(stale["reason"], "party_observation_stale")
        capability = {item["id"]: item for item in adapter.snapshot(
            "capabilities", {})["capabilities"]}["party.leave"]
        self.assertEqual(capability["controllable"]["execute"], "unknown")

        controls.party = {2: 10}
        controls.party_observed_at = time.monotonic()
        journal = EventJournal()
        broker = new_broker(journal)
        record = broker.admit(request, "not-party-ingress").record
        self.assertTrue(mod.process_control_request(
            broker, adapter, journal, ready=True, leaving=False,
            controls_quit=False, terminal_line=None, seq=34,
            now=controls.party_observed_at))
        self.assertEqual(record.state, "completed")
        self.assertEqual(record.execution_view()["reason"], "not_in_party")
        terminal_types = [event["type"] for event in journal.read()["events"]
                          if event["request_id"] == request.request_id]
        self.assertIn("controller_rejected", terminal_types)
        self.assertIn("execution_completed", terminal_types)

    def test_party_leave_routes_one_0x06f_and_confirms_from_fresh_roster(self):
        mod, controls = new_controls()
        journal = EventJournal()
        adapter = FFXIAdapter(controls, journal)
        broker = new_broker(journal)
        request = Request("leave-once", "party_leave", {})
        record = broker.admit(request, "leave-ingress").record

        pending = mod.process_control_request(
            broker, adapter, journal, ready=True, leaving=False,
            controls_quit=False, terminal_line=None, seq=0x1234,
            now=controls.party_observed_at)
        self.assertIsInstance(pending, mod.PendingPartyLeave)
        self.assertEqual(record.state, "claimed")
        self.assertFalse(record.done.is_set())
        self.assertEqual(pending.payload, struct.pack("<BBHB3x", 0x6F, 4, 0x1234, 0))

        boundary = FakePacketSendBoundary()
        self.assertEqual(mod.send_map_frame(boundary.send, pending.payload,
                                            broker, journal, pending), len(pending.payload))
        self.assertTrue(pending.packet_sent)
        self.assertEqual(boundary.sent, [pending.payload])

        # The LandSandBoat 0x0C8 group table after LeaveParty is empty for the
        # departing character. Feed that server-originated observation offline.
        roster = bytes(64)
        controls.receive(0xC8, roster, 101.0)
        self.assertTrue(mod.observe_party_leave_roster(
            broker, journal, pending, controls, roster))
        result = record.execution_view()
        self.assertEqual(result["state"], "completed")
        self.assertEqual(result["outcome"], "server_confirmed")
        self.assertTrue(result["result"]["party_left"])
        self.assertTrue(result["result"]["packet_sent"])

        repeated = broker.admit(request, "leave-retry")
        self.assertEqual(repeated.disposition, "replayed")
        self.assertIs(repeated.record, record)
        self.assertEqual(broker.requests.qsize(), 0)
        self.assertEqual(boundary.sent, [pending.payload])
        events = [event["type"] for event in journal.read()["events"]
                  if event["request_id"] == request.request_id]
        self.assertEqual(events.count("packet_generated"), 1)
        self.assertEqual(events.count("packet_sent"), 1)
        self.assertEqual(events.count("server_confirmed"), 1)

    def test_party_leave_transmission_failure_is_not_reported_as_departure(self):
        mod, controls = new_controls()
        journal = EventJournal()
        broker = new_broker(journal)
        adapter = FFXIAdapter(controls, journal)
        request = Request("leave-send-fail", "party_leave", {})
        record = broker.admit(request, "leave-fail-ingress").record
        pending = mod.process_control_request(
            broker, adapter, journal, ready=True, leaving=False,
            controls_quit=False, terminal_line=None, seq=10,
            now=controls.party_observed_at)
        boundary = FakePacketSendBoundary()

        def failed_send(_packet):
            raise OSError("injected send failure")

        with self.assertRaises(OSError):
            mod.send_map_frame(failed_send, pending.payload, broker, journal, pending)
        self.assertEqual(boundary.sent, [])
        outcome = record.execution_view()
        self.assertEqual(outcome["outcome"], "transmission_failed")
        self.assertFalse(outcome["result"]["packet_sent"])
        self.assertNotEqual(outcome["outcome"], "server_confirmed")
        types = [event["type"] for event in journal.read()["events"]
                 if event["request_id"] == request.request_id]
        self.assertEqual(types.count("packet_send_failed"), 1)
        self.assertEqual(types.count("execution_completed"), 1)

    def test_party_leave_still_present_and_missing_roster_are_indeterminate(self):
        mod, controls = new_controls()

        def start_action(request_id):
            journal = EventJournal()
            broker = new_broker(journal)
            adapter = FFXIAdapter(controls, journal)
            request = Request(request_id, "party_leave", {})
            record = broker.admit(request, request_id).record
            pending = mod.process_control_request(
                broker, adapter, journal, ready=True, leaving=False,
                controls_quit=False, terminal_line=None, seq=20,
                now=controls.party_observed_at)
            self.assertTrue(mod.mark_party_leave_packet_sent(broker, journal, pending, 200.0))
            return broker, journal, record, pending

        # A roster still containing Hawtsforyou is not a request-correlated
        # rejection. It cannot be counted as either departure or server failure.
        broker, journal, still_present_record, pending = start_action("leave-still-present")
        roster = bytearray(64)
        struct.pack_into("<IH2xH", roster, 4, controls.cid, 1, 10)
        controls.receive(0xC8, bytes(roster), 201.0)
        self.assertFalse(mod.observe_party_leave_roster(
            broker, journal, pending, controls, bytes(roster)))
        self.assertEqual(still_present_record.state, "claimed")
        self.assertTrue(mod.expire_party_leave_confirmation(
            broker, journal, pending, 208.0))
        self.assertEqual(still_present_record.execution_view()["outcome"],
                         "confirmation_unknown")
        self.assertFalse(any(event["type"] == "server_failed"
                             for event in journal.read()["events"]))

        # No authoritative post-send table leaves execution indeterminate.
        broker, journal, unknown_record, pending = start_action("leave-no-confirmation")
        self.assertFalse(mod.expire_party_leave_confirmation(
            broker, journal, pending, 207.9))
        self.assertTrue(mod.expire_party_leave_confirmation(
            broker, journal, pending, 208.0))
        unknown = unknown_record.execution_view()
        self.assertEqual(unknown["state"], "indeterminate")
        self.assertEqual(unknown["outcome"], "confirmation_unknown")
        self.assertTrue(unknown["result"]["packet_sent"])
        retry = broker.admit(Request("leave-no-confirmation", "party_leave", {}),
                             "unknown-retry")
        self.assertEqual(retry.disposition, "replayed")
        self.assertIs(retry.record, unknown_record)
        self.assertEqual(broker.requests.qsize(), 0)
        types = [event["type"] for event in journal.read()["events"]
                 if event["request_id"] == "leave-no-confirmation"]
        self.assertEqual(types.count("execution_indeterminate"), 1)

    def test_party_leave_pending_action_blocks_second_leave_and_idempotent_retry(self):
        mod, controls = new_controls()
        journal = EventJournal()
        broker = new_broker(journal)
        adapter = FFXIAdapter(controls, journal)
        request = Request("leave-dedup", "party_leave", {})
        record = broker.admit(request, "first-ingress").record
        pending = mod.process_control_request(
            broker, adapter, journal, ready=True, leaving=False,
            controls_quit=False, terminal_line=None, seq=21,
            now=controls.party_observed_at)
        duplicate = broker.admit(request, "duplicate-ingress")
        self.assertEqual(duplicate.disposition, "duplicate_in_progress")
        self.assertIs(duplicate.record, record)
        conflict = broker.admit(Request("leave-dedup", "status", {}), "conflict-ingress")
        self.assertEqual(conflict.disposition, "conflict")
        self.assertIs(broker._records["leave-dedup"], record)

        second = broker.admit(Request("leave-second", "party_leave", {}), "second-ingress").record
        result = mod.process_control_request(
            broker, adapter, journal, ready=True, leaving=False,
            controls_quit=False, terminal_line=None, seq=22,
            now=controls.party_observed_at, pending_action=pending)
        self.assertTrue(result)
        self.assertEqual(second.state, "rejected")
        self.assertEqual(second.execution_view()["reason"], "party_leave_already_pending")
        self.assertEqual(record.state, "claimed")
        self.assertEqual(broker.requests.qsize(), 0)

        self.assertTrue(mod.fail_party_leave_transmission(
            broker, journal, pending, "injected_send_failure"))
        retry = broker.admit(request, "retry-ingress")
        self.assertEqual(retry.disposition, "replayed")
        self.assertEqual(retry.record.execution_view()["outcome"], "transmission_failed")

    def test_party_leave_rejects_if_map_tick_already_has_an_outbound_payload(self):
        mod, controls = new_controls()
        journal = EventJournal()
        broker = new_broker(journal)
        adapter = FFXIAdapter(controls, journal)
        record = broker.admit(Request("leave-busy", "party_leave", {}), "busy-ingress").record
        result = mod.process_control_request(
            broker, adapter, journal, ready=True, leaving=False,
            controls_quit=False, terminal_line=None, seq=23,
            now=controls.party_observed_at, outgoing_payload_busy=True)
        self.assertTrue(result)
        self.assertEqual(record.state, "rejected")
        self.assertEqual(record.execution_view()["reason"], "outgoing_payload_busy")
        self.assertFalse(any(event["type"] == "packet_generated"
                             for event in journal.read()["events"]))


if __name__ == "__main__":
    unittest.main()

