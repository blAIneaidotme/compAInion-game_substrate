"""Command-line client for the local CompAInion control socket."""

import argparse
import json
import os
import socket
import stat
import struct
import sys
import uuid

from . import PROTOCOL_NAME, PROTOCOL_VERSION
from .protocol import MAX_FRAME_BYTES, REQUEST_ID, parse_request
from .server import default_socket_path

CONNECT_TIMEOUT_SECONDS = 5.0
RESPONSE_TIMEOUT_SECONDS = 45.0
MAX_RESPONSE_BYTES = 64 * 1024


class ControlClientError(Exception):
    """A local transport, protocol, or response error safe to show to a user."""


def build_party_leave_request(request_id=None):
    """Return a validated protocol-v2 JSON Lines party-leave request."""
    request_id = uuid.uuid4().hex if request_id is None else request_id
    if not isinstance(request_id, str) or not REQUEST_ID.fullmatch(request_id):
        raise ControlClientError("request ID must be 1–64 letters, digits, '.', '_', ':', or '-'")
    value = {"protocol": PROTOCOL_NAME, "version": PROTOCOL_VERSION,
             "request_id": request_id, "operation": "party_leave", "arguments": {}}
    frame = (json.dumps(value, separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")
    if len(frame) > MAX_FRAME_BYTES:
        raise ControlClientError("request exceeds the protocol frame limit")
    parse_request(frame)
    return request_id, frame


def _validate_socket_path(path):
    info = os.lstat(path)
    if (not stat.S_ISSOCK(info.st_mode) or stat.S_ISLNK(info.st_mode)
            or info.st_uid != os.getuid() or info.st_mode & 0o077):
        raise PermissionError("control socket is not a private socket owned by this user")


def _check_peer_uid(client):
    if not hasattr(socket, "SO_PEERCRED"):
        raise PermissionError("Unix peer credentials are unavailable; refusing an unauthenticated socket")
    raw = client.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, struct.calcsize("3i"))
    _, uid, _ = struct.unpack("3i", raw)
    if uid != os.getuid():
        raise PermissionError("control socket peer belongs to another operating-system user")


def _read_response(client):
    data = bytearray()
    while len(data) <= MAX_RESPONSE_BYTES:
        chunk = client.recv(min(4096, MAX_RESPONSE_BYTES + 1 - len(data)))
        if not chunk:
            break
        data.extend(chunk)
        newline = data.find(b"\n")
        if newline >= 0:
            if newline != len(data) - 1:
                raise ControlClientError("control server sent data after its JSON Lines response")
            try:
                value = json.loads(data[:newline].decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                raise ControlClientError("control server returned malformed JSON") from None
            if not isinstance(value, dict):
                raise ControlClientError("control server response must be a JSON object")
            return value
    if len(data) > MAX_RESPONSE_BYTES:
        raise ControlClientError("control server response exceeded the size limit")
    raise ControlClientError("control server closed the connection before a complete response")


def validate_response(response, request_id):
    if (response.get("protocol") != PROTOCOL_NAME
            or type(response.get("version")) is not int
            or response.get("version") != PROTOCOL_VERSION):
        raise ControlClientError("control server returned an unsupported protocol envelope")
    if response.get("request_id") != request_id or response.get("operation") != "party_leave":
        raise ControlClientError("control response does not match this request ID and operation")
    if not isinstance(response.get("ingress"), dict):
        raise ControlClientError("control response is missing its ingress disposition")
    return response


def connect_and_request(frame, request_id, path_provider=default_socket_path,
                        socket_factory=socket.socket):
    path = path_provider()
    _validate_socket_path(path)
    client = socket_factory(socket.AF_UNIX, socket.SOCK_STREAM)
    try:
        client.settimeout(CONNECT_TIMEOUT_SECONDS)
        client.connect(path)
        _check_peer_uid(client)
        client.settimeout(RESPONSE_TIMEOUT_SECONDS)
        client.sendall(frame)
        return validate_response(_read_response(client), request_id)
    finally:
        client.close()


def render_response(response):
    """Return (user-facing message, exit status) without overstating outcomes."""
    ingress = response["ingress"]
    disposition = ingress.get("disposition")
    reason = ingress.get("reason")
    execution = response.get("execution")
    request_id = response.get("request_id")

    if (isinstance(execution, dict)
            and execution.get("outcome") == "lifecycle_rejected"):
        lifecycle_reason = execution.get("reason") or reason or "unspecified lifecycle condition"
        return (f"Lifecycle rejected request {request_id}: {lifecycle_reason}. "
                "Rejected before controller execution; no party-leave packet was generated or transmitted.",
                2)
    if disposition == "conflict":
        return f"Request ID conflict: {reason or 'the ID belongs to a different request'}.", 2
    if disposition == "rejected":
        if reason == "not_in_party":
            return "Request rejected: Hawtsforyou is not in the freshly observed party roster.", 2
        return f"Request rejected: {reason or 'unspecified reason'}.", 2
    if disposition == "duplicate_in_progress":
        return ("This request ID is already in progress; no second leave packet was submitted. "
                "Retry with the same --request-id to retrieve its outcome.", 3)
    if disposition not in {"accepted", "replayed"}:
        return f"Request not accepted: {disposition or 'invalid ingress disposition'}.", 2
    if not isinstance(execution, dict):
        return "Request was accepted but its execution outcome is unavailable.", 3

    outcome = execution.get("outcome")
    reason = execution.get("reason") or reason
    result = execution.get("result") if isinstance(execution.get("result"), dict) else {}
    if outcome == "preclaim_cancelled":
        return (f"Request {request_id} was cancelled before claim: "
                f"{reason or 'unspecified cancellation reason'}. No packet was generated or transmitted.",
                2)
    if outcome == "server_confirmed" and result.get("party_left") is True:
        return "Party departure server-confirmed (leave packet transmitted).", 0
    if outcome == "transmission_failed":
        return (f"Controller accepted the request, but packet transmission failed: "
                f"{execution.get('reason') or 'unknown send error'}.", 2)
    if outcome == "confirmation_unknown":
        sent = "packet was transmitted" if result.get("packet_sent") else "packet transmission is unknown"
        return (f"Departure confirmation unknown; {sent}. Do not retry with a new request ID.", 3)
    if outcome == "controller_rejected":
        if execution.get("reason") == "not_in_party":
            return "Request rejected: Hawtsforyou is not in the freshly observed party roster.", 2
        return f"Controller rejected the request: {execution.get('reason') or 'unspecified reason'}.", 2
    state = execution.get("state")
    if state in {"queued", "claimed", "admitting"}:
        return ("Request accepted and still in progress; no departure is confirmed. "
                "Retry with the same --request-id to retrieve its outcome.", 3)
    if state == "cancelled":
        return (f"Request {request_id} was cancelled before claim: "
                f"{reason or 'unspecified cancellation reason'}. No packet was generated or transmitted.",
                2)
    if state == "rejected":
        return (f"Request {request_id} was rejected before controller execution: "
                f"{reason or 'unspecified rejection reason'}. No party-leave packet was generated or transmitted.",
                2)
    if state == "indeterminate":
        return (f"Request {request_id} has an indeterminate outcome: "
                f"{outcome or reason or 'the owner loop could not establish the result'}. "
                "Do not retry with a new request ID.", 3)
    return f"Request finished with an unrecognized outcome: {outcome!r}.", 3


def build_parser():
    parser = argparse.ArgumentParser(prog="python3 -m compainion_control.cli")
    namespace = parser.add_subparsers(dest="namespace", required=True)
    compainion = namespace.add_parser("compainion", help="CompAInion local control commands")
    actions = compainion.add_subparsers(dest="domain", required=True)
    party = actions.add_parser("party", help="party operations")
    party_actions = party.add_subparsers(dest="action", required=True)
    leave = party_actions.add_parser("leave", help="request a server-confirmed party departure")
    leave.add_argument("--request-id", help="stable ID to reuse when retrying this request")
    return parser


def main(argv=None, *, output=print, path_provider=default_socket_path,
         socket_factory=socket.socket):
    args = build_parser().parse_args(argv)
    request_id = args.request_id
    try:
        request_id, frame = build_party_leave_request(request_id)
        output(f"Request ID: {request_id}")
        response = connect_and_request(frame, request_id, path_provider, socket_factory)
        message, code = render_response(response)
        output(message)
        return code
    except (FileNotFoundError, ConnectionRefusedError, TimeoutError, socket.timeout) as exc:
        retry_id = request_id or "the printed request ID"
        output(f"Companion control socket unavailable or timed out: {exc}. "
               f"If retrying, reuse --request-id {retry_id}.")
        return 4
    except PermissionError as exc:
        output(f"Companion control socket permission/authentication failure: {exc}.")
        return 4
    except OSError as exc:
        output(f"Companion socket connection/transport failure: {exc}. "
               f"If retrying, reuse --request-id {request_id}.")
        return 4
    except ControlClientError as exc:
        output(f"Companion control request failed: {exc}. "
               f"If the request may have been sent, retry with --request-id {request_id}.")
        return 4


if __name__ == "__main__":
    sys.exit(main())
