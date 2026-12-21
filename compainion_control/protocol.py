"""Strict versioned JSON Lines request validation."""

from dataclasses import dataclass
import json
import re

from . import PROTOCOL_NAME, PROTOCOL_VERSION

MAX_FRAME_BYTES = 16 * 1024
MAX_EVENTS = 100
REQUEST_ID = re.compile(r"^[A-Za-z0-9._:-]{1,64}$")

READ_OPERATIONS = {
    "status", "vitals", "party", "target", "controller_modes",
    "capabilities", "recent_events",
}
SET_OPERATIONS = {
    "set_follow", "set_party_accept", "set_autoheal", "set_autorest",
    "set_raise_accept",
}
ACTION_OPERATIONS = {"party_leave"}
WRITE_OPERATIONS = SET_OPERATIONS | ACTION_OPERATIONS
OPERATIONS = READ_OPERATIONS | WRITE_OPERATIONS


class ProtocolError(ValueError):
    def __init__(self, code, message, request_id=None, operation=None):
        super().__init__(message)
        self.code = code
        self.request_id = request_id
        self.operation = operation


@dataclass(frozen=True)
class Request:
    request_id: str
    operation: str
    arguments: dict


def _object_no_duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def parse_request(frame):
    if not isinstance(frame, bytes) or len(frame) > MAX_FRAME_BYTES:
        raise ProtocolError("frame_too_large", "Request frame exceeds the size limit.")
    try:
        value = json.loads(frame.decode("utf-8"), object_pairs_hook=_object_no_duplicates,
                           parse_constant=lambda _: (_ for _ in ()).throw(ValueError("invalid number")))
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError, RecursionError):
        raise ProtocolError("invalid_json", "Request must be valid UTF-8 JSON.") from None
    if not isinstance(value, dict):
        raise ProtocolError("invalid_schema", "Request must be a JSON object.")
    req_id, operation = value.get("request_id"), value.get("operation")
    if set(value) != {"protocol", "version", "request_id", "operation", "arguments"}:
        raise ProtocolError("invalid_schema", "Request has missing or unexpected fields.", req_id, operation)
    if value["protocol"] != PROTOCOL_NAME or type(value["version"]) is not int or value["version"] != PROTOCOL_VERSION:
        raise ProtocolError("unsupported_version", "Unsupported protocol name or version.", req_id, operation)
    if not isinstance(req_id, str) or not REQUEST_ID.fullmatch(req_id):
        raise ProtocolError("invalid_request_id", "request_id must be 1–64 safe characters.", None, operation)
    if not isinstance(operation, str) or operation not in OPERATIONS:
        raise ProtocolError("unsupported_operation", "Operation is not supported.", req_id, operation)
    arguments = value["arguments"]
    if not isinstance(arguments, dict):
        raise ProtocolError("invalid_arguments", "arguments must be an object.", req_id, operation)
    if operation in SET_OPERATIONS:
        if set(arguments) != {"enabled"} or type(arguments.get("enabled")) is not bool:
            raise ProtocolError("invalid_arguments", "Expected exactly one boolean argument: enabled.", req_id, operation)
    elif operation in ACTION_OPERATIONS:
        if arguments:
            raise ProtocolError("invalid_arguments", "party_leave accepts no arguments.", req_id, operation)
    elif operation == "recent_events":
        if set(arguments) - {"after", "limit"}:
            raise ProtocolError("invalid_arguments", "recent_events accepts only after and limit.", req_id, operation)
        after, limit = arguments.get("after", 0), arguments.get("limit", 50)
        if type(after) is not int or after < 0 or type(limit) is not int or not 1 <= limit <= MAX_EVENTS:
            raise ProtocolError("invalid_arguments", "after must be nonnegative and limit must be 1–100.", req_id, operation)
        arguments = {"after": after, "limit": limit}
    elif arguments:
        raise ProtocolError("invalid_arguments", "This read operation accepts no arguments.", req_id, operation)
    return Request(req_id, operation, arguments)


def encode_response(request_id, operation, *, ingress_id=None, delivery_attempt_id=None,
                    ingress_disposition="accepted", ingress_reason=None,
                    execution=None, conflict=None):
    """Encode the protocol-v2 envelope with independent ingress and execution."""
    ingress = {"disposition": ingress_disposition}
    if ingress_reason is not None:
        ingress["reason"] = ingress_reason
    response = {
        "protocol": PROTOCOL_NAME,
        "version": PROTOCOL_VERSION,
        "request_id": request_id,
        "operation": operation,
        "ingress_id": ingress_id,
        "delivery_attempt_id": delivery_attempt_id,
        "ingress": ingress,
        "execution": execution,
    }
    if conflict is not None:
        response["conflict"] = conflict
    return (json.dumps(response, separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")

