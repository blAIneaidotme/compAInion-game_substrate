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
from unittest.mock import patch

from compainion_control import PROTOCOL_NAME, PROTOCOL_VERSION
from compainion_control import cli
from compainion_control.ffxi import FFXIAdapter
from compainion_control.journal import AuditHealth, EventJournal
from compainion_control.protocol import Request
from compainion_control.server import RequestBroker, UnixControlServer
from tests.control.test_control_interface import load_script, new_controls


def response(request_id, *, disposition="accepted", execution=None, reason=None):
    ingress = {"disposition": disposition}
    if reason is not None:
        ingress["reason"] = reason
    return {"protocol": PROTOCOL_NAME, "version": PROTOCOL_VERSION,
            "request_id": request_id, "operation": "party_leave",
            "ingress_id": "ingress", "delivery_attempt_id": "delivery",
            "ingress": ingress, "execution": execution}


class FakeSocketServer:
    def __init__(self, path, replies):
        self.path = path
        self.replies = list(replies)
        self.requests = []
        self.errors = []
        self.listener = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            self.listener.bind(path)
        except BaseException:
            self.listener.close()
            raise
        os.chmod(path, 0o600)
        self.listener.listen(len(self.replies) or 1)
        self.thread = threading.Thread(target=self._serve)

    def start(self):
        self.thread.start()
        return self

    def _serve(self):
        try:
            for reply in self.replies:
                client, _ = self.listener.accept()
                with client:
                    data = bytearray()
                    while b"\n" not in data:
                        chunk = client.recv(4096)
                        if not chunk:
                            break
                        data.extend(chunk)
                    self.requests.append(bytes(data))
                    client.sendall(reply)
        except BaseException as exc:
            self.errors.append(exc)
        finally:
            self.listener.close()

    def close(self):
        self.thread.join(2)
        if self.thread.is_alive():
            self.listener.close()
            self.thread.join(2)
        if self.errors:
            raise self.errors[0]


class PartyLeaveCliTests(unittest.TestCase):
    def test_default_and_explicit_request_ids_build_protocol_v2_request(self):
        first_id, first_frame = cli.build_party_leave_request()
        second_id, second_frame = cli.build_party_leave_request()
        self.assertNotEqual(first_id, second_id)
        self.assertEqual(len(first_id), 32)
        self.assertEqual(json.loads(first_frame), {
            "protocol": PROTOCOL_NAME, "version": 2, "request_id": first_id,
            "operation": "party_leave", "arguments": {}})
        explicit_id, explicit_frame = cli.build_party_leave_request("retry-id")
        repeated_id, repeated_frame = cli.build_party_leave_request("retry-id")
        self.assertEqual(explicit_id, "retry-id")
        self.assertEqual(repeated_id, explicit_id)
        self.assertEqual(repeated_frame, explicit_frame)
        self.assertEqual(json.loads(second_frame)["arguments"], {})
        with self.assertRaises(cli.ControlClientError):
            cli.build_party_leave_request("bad id")

    def test_parser_routes_only_explicit_compainion_party_leave_namespace(self):
        args = cli.build_parser().parse_args(
            ["compainion", "party", "leave", "--request-id", "leave-1"])
        self.assertEqual((args.namespace, args.domain, args.action, args.request_id),
                         ("compainion", "party", "leave", "leave-1"))
        with self.assertRaises(SystemExit):
            cli.build_parser().parse_args(["party", "leave"])
        with self.assertRaises(SystemExit):
            cli.build_parser().parse_args(["compainion", "follow"])

    def test_cli_connects_to_socket_and_sends_expected_request(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "control.sock")
            request_id = "cli-confirmed"
            reply = response(request_id, execution={
                "request_id": request_id, "operation": "party_leave", "state": "completed",
                "outcome": "server_confirmed", "reason": None,
                "result": {"party_left": True, "packet_sent": True},
                "server_confirmation": "confirmed"})
            fake_server = FakeSocketServer(path, [
                (json.dumps(reply, separators=(",", ":")) + "\n").encode()]).start()
            output = []
            try:
                code = cli.main(["compainion", "party", "leave", "--request-id", request_id],
                                output=output.append, path_provider=lambda: path)
            finally:
                fake_server.close()
            self.assertEqual(code, 0)
            self.assertIn("server-confirmed", output[-1])
            self.assertIn("Request ID: cli-confirmed", output[0])
            self.assertEqual(json.loads(fake_server.requests[0]), {
                "protocol": PROTOCOL_NAME, "version": 2, "request_id": request_id,
                "operation": "party_leave", "arguments": {}})

    def test_cli_reaches_existing_party_leave_handler_and_reports_server_confirmation(self):
        with tempfile.TemporaryDirectory() as directory:
            os.chmod(directory, 0o700)
            path = os.path.join(directory, "ffxi-control-v2.sock")
            mod, controls = load_script("psms_ffxi_control_v1.py", "cli_party_leave_e2e"), new_controls()[1]
            journal = EventJournal()
            broker = RequestBroker(journal, AuditHealth(), queue_capacity=8,
                                   dedup_capacity=256)
            broker.bind_consumer_thread()
            adapter = FFXIAdapter(controls, journal)
            server = UnixControlServer(path, broker).start()
            output, returned = [], []
            request_id = "cli-e2e-leave"

            def invoke_cli():
                returned.append(cli.main(
                    ["compainion", "party", "leave", "--request-id", request_id],
                    output=output.append, path_provider=lambda: path))

            thread = threading.Thread(target=invoke_cli)
            try:
                thread.start()
                deadline = time.monotonic() + 2
                record = None
                while time.monotonic() < deadline:
                    record = broker._records.get(request_id)
                    if record is not None:
                        break
                    time.sleep(0.005)
                self.assertIsNotNone(record, "CLI request never reached the existing broker")
                pending = mod.process_control_request(
                    broker, adapter, journal, ready=True, leaving=False,
                    controls_quit=False, terminal_line=None, seq=0x4321,
                    now=controls.party_observed_at)
                self.assertIsInstance(pending, mod.PendingPartyLeave)
                sent = []
                mod.send_map_frame(lambda payload: sent.append(bytes(payload)) or len(payload),
                                   pending.payload, broker, journal, pending)
                self.assertEqual(len(sent), 1)
                self.assertEqual(sent[0], struct.pack("<BBHB3x", 0x6F, 4, 0x4321, 0))
                roster = bytes(64)
                controls.receive(0xC8, roster, time.monotonic())
                self.assertTrue(mod.observe_party_leave_roster(
                    broker, journal, pending, controls, roster))
                thread.join(2)
                self.assertFalse(thread.is_alive(), "CLI did not receive the final response")
            finally:
                server.stop()
                if thread.is_alive():
                    thread.join(2)
            self.assertEqual(returned, [0])
            self.assertIn("server-confirmed", output[-1])
            self.assertEqual(record.execution_view()["outcome"], "server_confirmed")
            events = [event["type"] for event in journal.read()["events"]
                      if event["request_id"] == request_id]
            self.assertEqual(events.count("controller_action_accepted"), 1)
            self.assertEqual(events.count("packet_sent"), 1)
            self.assertEqual(events.count("server_confirmed"), 1)

    def test_lifecycle_messages_do_not_conflate_acceptance_transmission_and_confirmation(self):
        cases = [
            (response("r", execution={"outcome": "server_confirmed",
                                      "result": {"party_left": True, "packet_sent": True}}),
             0, "server-confirmed"),
            (response("r", execution={"state": "rejected",
                                      "outcome": "lifecycle_rejected",
                                      "reason": "outgoing_payload_busy", "result": None}),
             2, "Lifecycle rejected request r: outgoing_payload_busy"),
            (response("r", execution={"state": "cancelled",
                                      "outcome": "preclaim_cancelled",
                                      "reason": "event_loop_queue_timeout", "result": None}),
             2, "cancelled before claim"),
            (response("r", execution={"outcome": "transmission_failed",
                                      "reason": "map_socket_send_failed",
                                      "result": {"packet_sent": False}}),
             2, "transmission failed"),
            (response("r", execution={"outcome": "confirmation_unknown",
                                      "reason": "party_departure_unconfirmed",
                                      "result": {"packet_sent": True}}),
             3, "confirmation unknown"),
            (response("r", disposition="duplicate_in_progress",
                      execution={"state": "claimed", "outcome": None}),
             3, "already in progress"),
            (response("r", disposition="rejected", reason="not_in_party",
                      execution={"outcome": "controller_rejected", "reason": "not_in_party"}),
             2, "not in the freshly observed party roster"),
            (response("r", disposition="conflict", reason="request_id_conflict"),
             2, "Request ID conflict"),
            (response("r", execution={"state": "indeterminate",
                                      "outcome": "confirmation_unknown",
                                      "reason": "owner_loop_execution_interrupted",
                                      "result": None}),
             3, "confirmation unknown"),
        ]
        for value, expected_code, expected_text in cases:
            with self.subTest(expected_text=expected_text):
                message, code = cli.render_response(value)
                self.assertEqual(code, expected_code)
                self.assertIn(expected_text, message)

    def test_unknown_future_outcome_is_non_success_and_lifecycle_rejection_is_pre_packet(self):
        future = response("future-id", execution={
            "state": "completed", "outcome": "future_success_like_value",
            "reason": None, "result": {"party_left": True}})
        message, code = cli.render_response(future)
        self.assertNotEqual(code, 0)
        self.assertIn("unrecognized outcome", message)

        mod, controls = load_script(
            "psms_ffxi_control_v1.py", "cli_lifecycle_rejection_test"), new_controls()[1]
        journal = EventJournal()
        broker = RequestBroker(journal, AuditHealth(), queue_capacity=8, dedup_capacity=256)
        broker.bind_consumer_thread()
        adapter = FFXIAdapter(controls, journal)
        request_id = "before-packet"
        record = broker.admit(Request(request_id, "party_leave", {}), "ingress").record
        mod.process_control_request(
            broker, adapter, journal, ready=True, leaving=False,
            controls_quit=False, terminal_line=None, seq=7,
            now=controls.party_observed_at, outgoing_payload_busy=True)
        outcome = record.execution_view()
        rendered, code = cli.render_response(response(
            request_id, disposition="rejected", reason=outcome["reason"], execution=outcome))
        self.assertEqual(outcome["outcome"], "lifecycle_rejected")
        self.assertEqual(outcome["reason"], "outgoing_payload_busy")
        self.assertEqual(code, 2)
        self.assertIn(request_id, rendered)
        self.assertIn("outgoing_payload_busy", rendered)
        self.assertFalse(any(event["type"] in {"packet_generated", "packet_sent"}
                             for event in journal.read()["events"]))

    def test_explicit_retry_id_is_preserved_and_response_is_replayed(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "control.sock")
            request_id = "same-id-retry"
            final = response(request_id, disposition="replayed", execution={
                "state": "indeterminate", "outcome": "confirmation_unknown",
                "reason": "party_departure_unconfirmed",
                "result": {"packet_sent": True}})
            raw = (json.dumps(final, separators=(",", ":")) + "\n").encode()
            fake_server = FakeSocketServer(path, [raw, raw]).start()
            outputs = []
            try:
                first = cli.main(["compainion", "party", "leave", "--request-id", request_id],
                                 output=outputs.append, path_provider=lambda: path)
                second = cli.main(["compainion", "party", "leave", "--request-id", request_id],
                                  output=outputs.append, path_provider=lambda: path)
            finally:
                fake_server.close()
            self.assertEqual((first, second), (3, 3))
            self.assertEqual(fake_server.requests[0], fake_server.requests[1])
            self.assertEqual([json.loads(raw)["request_id"] for raw in fake_server.requests],
                             [request_id, request_id])
            self.assertTrue(all("confirmation unknown" in line for line in outputs
                                if "confirmation unknown" in line))

    def test_socket_permission_and_unavailable_errors_are_clear(self):
        with tempfile.TemporaryDirectory() as directory:
            unsafe_path = os.path.join(directory, "unsafe.sock")
            listener = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            listener.bind(unsafe_path)
            os.chmod(unsafe_path, 0o660)
            try:
                output = []
                code = cli.main(["compainion", "party", "leave", "--request-id", "safe-id"],
                                output=output.append, path_provider=lambda: unsafe_path)
                self.assertEqual(code, 4)
                self.assertIn("permission/authentication failure", output[-1])
            finally:
                listener.close()
        output = []
        code = cli.main(["compainion", "party", "leave", "--request-id", "offline-id"],
                        output=output.append,
                        path_provider=lambda: "/tmp/compainion-cli-no-such-dir/absent.sock")
        self.assertEqual(code, 4)
        self.assertIn("unavailable or timed out", output[-1])

    def test_peer_credentials_reject_another_operating_system_user(self):
        class ForeignPeer:
            def getsockopt(self, _level, _option, _size):
                return struct.pack("3i", 123, os.getuid() + 1, os.getgid())

        with self.assertRaises(PermissionError):
            cli._check_peer_uid(ForeignPeer())

    def test_malformed_json_response_is_reported_as_transport_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "control.sock")
            fake_server = FakeSocketServer(path, [b"{not-json}\n"]).start()
            output = []
            try:
                code = cli.main(["compainion", "party", "leave", "--request-id", "bad-json"],
                                output=output.append, path_provider=lambda: path)
            finally:
                fake_server.close()
        self.assertEqual(code, 4)
        self.assertIn("malformed JSON", output[-1])

    def test_socket_timeout_reports_request_id_for_safe_retry(self):
        class TimedOutSocket:
            def settimeout(self, _value):
                pass

            def connect(self, _path):
                pass

            def getsockopt(self, _level, _option, _size):
                return struct.pack("3i", os.getpid(), os.getuid(), os.getgid())

            def sendall(self, _data):
                pass

            def recv(self, _size):
                raise socket.timeout("injected response timeout")

            def close(self):
                pass

        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "control.sock")
            listener = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            listener.bind(path)
            os.chmod(path, stat.S_IRUSR | stat.S_IWUSR)
            listener.close()
            output = []
            code = cli.main(["compainion", "party", "leave", "--request-id", "timeout-id"],
                            output=output.append, path_provider=lambda: path,
                            socket_factory=lambda *_args: TimedOutSocket())
        self.assertEqual(code, 4)
        self.assertIn("--request-id timeout-id", output[-1])

    def test_socket_connection_reset_is_reported_as_transport_failure(self):
        class ResetSocket:
            def settimeout(self, _value):
                pass

            def connect(self, _path):
                raise ConnectionResetError("injected connection reset")

            def close(self):
                pass

        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "control.sock")
            listener = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            listener.bind(path)
            os.chmod(path, 0o600)
            listener.close()
            output = []
            code = cli.main(["compainion", "party", "leave", "--request-id", "reset-id"],
                            output=output.append, path_provider=lambda: path,
                            socket_factory=lambda *_args: ResetSocket())
        self.assertEqual(code, 4)
        self.assertIn("socket connection/transport failure", output[-1])

    def test_malformed_or_mismatched_response_is_not_reported_as_success(self):
        wrong_id = response("other", execution={
            "outcome": "server_confirmed", "result": {"party_left": True}})
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "control.sock")
            fake_server = FakeSocketServer(path, [
                (json.dumps(wrong_id, separators=(",", ":")) + "\n").encode()]).start()
            output = []
            try:
                code = cli.main(["compainion", "party", "leave", "--request-id", "expected"],
                                output=output.append, path_provider=lambda: path)
            finally:
                fake_server.close()
        self.assertEqual(code, 4)
        self.assertIn("does not match", output[-1])


if __name__ == "__main__":
    unittest.main()
