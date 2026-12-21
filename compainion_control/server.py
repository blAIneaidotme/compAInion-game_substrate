"""Same-UID Unix socket transport and process-local request broker.

This module never receives a Controls reference. Controller operations are
claimed and executed by the companion's owner event loop.
"""

from dataclasses import dataclass, field
import copy
from collections import deque
import json
import logging
import os
import queue
import socket
import stat
import struct
import threading
import time
import uuid

from .journal import append_event
from .protocol import MAX_FRAME_BYTES, ProtocolError, encode_response, parse_request

LOG = logging.getLogger("compainion.control")
DEFAULT_QUEUE_CAPACITY = 32
DEFAULT_DEDUP_CAPACITY = 4096
MIN_DEDUP_CAPACITY = 256
MAX_DEDUP_CAPACITY = 16384
DEFAULT_DELIVERY_HISTORY_CAPACITY = 512
MAX_DELIVERY_HISTORY_CAPACITY = 8192
HEARTBEAT_STALL_SECONDS = 10.0


@dataclass
class QueuedRequest:
    request: object
    ingress_id: str = ""
    fingerprint: str = ""
    done: threading.Event = field(default_factory=threading.Event)
    _state: str = "queued"
    _outcome: dict | None = None
    _committed_outcome: dict | None = None
    _lock: threading.Lock = field(default_factory=threading.Lock)

    @property
    def state(self):
        with self._lock:
            return self._state

    @property
    def outcome(self):
        with self._lock:
            return copy.deepcopy(self._outcome)

    @property
    def committed_outcome(self):
        with self._lock:
            return copy.deepcopy(self._committed_outcome)

    def capture_commit(self, outcome):
        captured = copy.deepcopy(outcome)
        with self._lock:
            if self._state != "claimed":
                raise RuntimeError("only claimed work can capture a setter commit")
            if self._committed_outcome is not None:
                raise RuntimeError("setter commit was already captured")
            self._committed_outcome = captured

    def mark_queued(self):
        with self._lock:
            if self._state == "queued":
                return
            if self._state != "admitting":
                raise RuntimeError(f"cannot queue request in {self._state}")
            self._state = "queued"

    def claim(self):
        with self._lock:
            if self._state != "queued":
                return False
            self._state = "claimed"
            return True

    def reject_before_claim(self, reason, outcome="lifecycle_rejected"):
        with self._lock:
            if self._state not in {"admitting", "queued"}:
                return False
            self._state = "rejected"
            self._outcome = {"outcome": outcome, "reason": reason, "result": None}
            self.done.set()
            return True

    def cancel_if_queued(self, reason="cancelled"):
        with self._lock:
            if self._state != "queued":
                return False
            self._state = "cancelled"
            self._outcome = {"outcome": "preclaim_cancelled", "reason": reason,
                             "result": None}
            self.done.set()
            return True

    def complete(self, outcome):
        self._ensure_claimed("complete")
        prepared = self._prepare_terminal_outcome(outcome)
        with self._lock:
            if self._state != "claimed":
                raise RuntimeError("only claimed work can complete")
            self._outcome = prepared
            self._state = "completed"
            self.done.set()

    def mark_indeterminate(self, outcome):
        self._ensure_claimed("become indeterminate")
        prepared = self._prepare_terminal_outcome(outcome)
        with self._lock:
            if self._state != "claimed":
                raise RuntimeError("only claimed work can become indeterminate")
            self._outcome = prepared
            self._state = "indeterminate"
            self.done.set()

    def _ensure_claimed(self, transition):
        with self._lock:
            if self._state != "claimed":
                raise RuntimeError(f"only claimed work can {transition}")

    @staticmethod
    def _prepare_terminal_outcome(outcome):
        prepared = copy.deepcopy(outcome)
        if not isinstance(prepared, dict):
            raise TypeError("terminal outcome must be a dictionary")
        json.dumps(prepared, allow_nan=False)
        return prepared

    def mark_unclaimed_indeterminate(self, reason):
        """Close an unclaimed record when queue membership cannot be trusted."""
        with self._lock:
            if self._state not in {"admitting", "queued"}:
                return False
            self._state = "indeterminate"
            self._outcome = {"outcome": "confirmation_unknown", "reason": reason,
                             "result": None}
            self.done.set()
            return True

    def execution_view(self):
        with self._lock:
            result = {"request_id": self.request.request_id,
                      "operation": self.request.operation,
                      "state": self._state}
            if self._outcome:
                result.update(copy.deepcopy(self._outcome))
            else:
                result.update({"outcome": None, "reason": None, "result": None})
            return result


@dataclass
class AdmissionResult:
    disposition: str
    record: QueuedRequest | None
    reason: str | None = None
    conflict: dict | None = None


class DeliveryAttempt:
    def __init__(self, request_id, operation, ingress_id):
        self.request_id = request_id
        self.operation = operation
        self.ingress_id = ingress_id
        self.delivery_attempt_id = uuid.uuid4().hex
        self._lock = threading.Lock()
        self._state = "pending"

    @property
    def state(self):
        with self._lock:
            return self._state

    def finish(self, state):
        if state not in {"delivered", "failed", "unknown"}:
            raise ValueError("invalid delivery terminal state")
        with self._lock:
            if self._state != "pending":
                return False
            self._state = state
            return True

    def snapshot(self):
        with self._lock:
            return {"request_id": self.request_id,
                    "operation": self.operation,
                    "ingress_id": self.ingress_id,
                    "delivery_attempt_id": self.delivery_attempt_id,
                    "state": self._state}


class EventLoopHeartbeat:
    """Read-only progress telemetry; never owns or accesses controller state."""

    def __init__(self, monotonic=None, stall_seconds=HEARTBEAT_STALL_SECONDS):
        self.monotonic = monotonic or time.monotonic
        self.stall_seconds = stall_seconds
        self._lock = threading.Lock()
        self._last = self.monotonic()
        self._iteration = 0
        self._stalled = False

    def beat(self):
        with self._lock:
            self._last = self.monotonic()
            self._iteration += 1
            self._stalled = False

    def observe(self):
        now = self.monotonic()
        with self._lock:
            age = max(0.0, now - self._last)
            if age <= self.stall_seconds or self._stalled:
                return None
            self._stalled = True
            return {"age_seconds": age, "last_heartbeat_monotonic": self._last,
                    "iteration": self._iteration}

    def snapshot(self):
        now = self.monotonic()
        with self._lock:
            age = max(0.0, now - self._last)
            return {"stalled": self._stalled or age > self.stall_seconds,
                    "age_seconds": age, "last_heartbeat_monotonic": self._last,
                    "iteration": self._iteration,
                    "stall_threshold_seconds": self.stall_seconds}


class RequestBroker:
    """Bounded queue, dedup table, and shutdown/claim admission boundary."""

    def __init__(self, journal, audit_health, queue_capacity=DEFAULT_QUEUE_CAPACITY,
                 dedup_capacity=DEFAULT_DEDUP_CAPACITY):
        if type(queue_capacity) is not int or queue_capacity < 1:
            raise ValueError("queue_capacity must be a positive integer")
        if (type(dedup_capacity) is not int
                or not MIN_DEDUP_CAPACITY <= dedup_capacity <= MAX_DEDUP_CAPACITY):
            raise ValueError("dedup_capacity must be an integer from 256 through 16384")
        self.requests = queue.Queue(maxsize=queue_capacity)
        self.journal = journal
        self.audit_health = audit_health
        self.dedup_capacity = dedup_capacity
        self.admission_lock = threading.RLock()
        self.accepting = True
        self._records = {}
        self._consumer_thread = None
        self._shutdown_callback = None
        self._fail_closed_requested = False

    def set_shutdown_callback(self, callback):
        with self.admission_lock:
            self._shutdown_callback = callback

    def bind_consumer_thread(self):
        current = threading.get_ident()
        with self.admission_lock:
            if self._consumer_thread is not None and self._consumer_thread != current:
                raise RuntimeError("request queue already belongs to another event-loop thread")
            self._consumer_thread = current

    def _assert_consumer_thread(self):
        if (self._consumer_thread is not None
                and threading.get_ident() != self._consumer_thread):
            raise RuntimeError("only the bound event-loop thread may claim requests")

    @staticmethod
    def fingerprint(request):
        body = {"operation": request.operation, "arguments": request.arguments}
        return json.dumps(body, sort_keys=True, separators=(",", ":"), allow_nan=False)

    def admit(self, request, ingress_id):
        fingerprint = self.fingerprint(request)
        fatal = None
        result = None
        journal_started = False
        self.admission_lock.acquire()
        try:
            if not self.accepting:
                append_event(self.journal, self.audit_health, "transport_rejected",
                             request.request_id, request.operation,
                             {"reason": "companion_shutting_down", "ingress_id": ingress_id})
                return AdmissionResult("rejected", None, "companion_shutting_down")
            existing = self._records.get(request.request_id)
            if existing is not None:
                if existing.fingerprint != fingerprint:
                    append_event(self.journal, self.audit_health, "request_id_conflict",
                                 request.request_id, request.operation,
                                 {"ingress_id": ingress_id,
                                  "original_operation": existing.request.operation})
                    return AdmissionResult("conflict", None, "request_id_conflict",
                                           {"original_operation": existing.request.operation})
                if existing.state in {"admitting", "queued", "claimed"}:
                    append_event(self.journal, self.audit_health, "duplicate_in_progress",
                                 request.request_id, request.operation,
                                 {"ingress_id": ingress_id, "original_state": existing.state})
                    return AdmissionResult("duplicate_in_progress", existing,
                                           "already_in_progress")
                append_event(self.journal, self.audit_health, "request_replayed",
                             request.request_id, request.operation,
                             {"ingress_id": ingress_id, "original_state": existing.state})
                return AdmissionResult("replayed", existing)
            if len(self._records) >= self.dedup_capacity:
                append_event(self.journal, self.audit_health, "transport_rejected",
                             request.request_id, request.operation,
                             {"reason": "dedup_capacity_exhausted", "ingress_id": ingress_id})
                return AdmissionResult("rejected", None, "dedup_capacity_exhausted")

            record = QueuedRequest(request, ingress_id, fingerprint, _state="admitting")
            try:
                self._records[request.request_id] = record
                before_size = self.requests.qsize()
                put_started = True
                self.requests.put_nowait(record)
                inserted = True
                record.mark_queued()
                journal_started = True
                append_event(self.journal, self.audit_health, "queue_inserted",
                             request.request_id, request.operation,
                             {"ingress_id": ingress_id})
                result = AdmissionResult("accepted", record)
            except queue.Full:
                record.reject_before_claim("request_queue_full", "transport_rejected")
                append_event(self.journal, self.audit_health, "transport_rejected",
                             request.request_id, request.operation,
                             {"reason": "request_queue_full", "ingress_id": ingress_id})
                result = AdmissionResult("rejected", record, "request_queue_full")
            except BaseException as exc:
                fatal = exc
                # Recovery uses only public queue.Queue methods. The admission
                # lock excludes every queue user, making qsize deltas exact.
                if "record" in locals():
                    if "put_started" not in locals():
                        record.reject_before_claim("admission_interrupted_before_enqueue",
                                                   "transport_rejected")
                        try:
                            append_event(self.journal, self.audit_health, "transport_rejected",
                                         request.request_id, request.operation,
                                         {"reason": "admission_interrupted_before_enqueue",
                                          "ingress_id": ingress_id})
                        except BaseException:
                            pass
                    elif "inserted" not in locals():
                        after_size = self.requests.qsize()
                        delta = after_size - before_size
                        if delta == 1:
                            record.mark_queued()
                            result = AdmissionResult("accepted", record)
                            if not journal_started:
                                try:
                                    append_event(self.journal, self.audit_health, "queue_inserted",
                                                 request.request_id, request.operation,
                                                 {"ingress_id": ingress_id,
                                                  "recovered_after_fatal": True})
                                except BaseException:
                                    pass
                        elif delta == 0:
                            record.reject_before_claim("admission_interrupted_before_enqueue",
                                                       "transport_rejected")
                            result = AdmissionResult("rejected", record,
                                                     "admission_interrupted_before_enqueue")
                            try:
                                append_event(self.journal, self.audit_health,
                                             "transport_rejected", request.request_id,
                                             request.operation,
                                             {"reason": "admission_interrupted_before_enqueue",
                                              "ingress_id": ingress_id})
                            except BaseException:
                                pass
                        else:
                            self._fail_closed_drain_locked(record)
                            result = AdmissionResult("rejected", record,
                                                     "admission_queue_invariant_failed")
                    else:
                        record.mark_queued()
                        result = AdmissionResult("accepted", record)
                        if not journal_started:
                            try:
                                append_event(self.journal, self.audit_health, "queue_inserted",
                                             request.request_id, request.operation,
                                             {"ingress_id": ingress_id,
                                              "recovered_after_fatal": True})
                            except BaseException:
                                pass
        finally:
            self.admission_lock.release()
        with self.admission_lock:
            callback = self._shutdown_callback if self._fail_closed_requested else None
            self._fail_closed_requested = False
        if callback is not None:
            callback()
        if fatal is not None:
            raise fatal
        return result

    def _fail_closed_drain_locked(self, candidate):
        self.accepting = False
        self._fail_closed_requested = True
        drained = []
        while True:
            try:
                drained.append(self.requests.get_nowait())
            except queue.Empty:
                break
        target_found = False
        for record in drained:
            if record is candidate:
                target_found = True
            if not record.cancel_if_queued("admission_queue_invariant_failed"):
                if record.mark_unclaimed_indeterminate("admission_queue_invariant_failed"):
                    try:
                        append_event(self.journal, self.audit_health, "execution_indeterminate",
                                     record.request.request_id, record.request.operation,
                                     {"reason": "admission_queue_invariant_failed"})
                    except BaseException:
                        pass
            else:
                try:
                    append_event(self.journal, self.audit_health, "preclaim_cancelled",
                                 record.request.request_id, record.request.operation,
                                 {"reason": "admission_queue_invariant_failed"})
                except BaseException:
                    pass
        if not target_found and candidate.state == "admitting":
            candidate.mark_unclaimed_indeterminate("admission_queue_invariant_failed")
            try:
                append_event(self.journal, self.audit_health, "execution_indeterminate",
                             candidate.request.request_id, candidate.request.operation,
                             {"reason": "admission_queue_invariant_failed"})
            except BaseException:
                pass
        self.audit_health.record_invariant_fault("admission_queue_invariant_failed")

    def claim_next(self, lifecycle_reason=None):
        self._assert_consumer_thread()
        with self.admission_lock:
            if not self.accepting:
                return None
            try:
                record = self.requests.get_nowait()
            except queue.Empty:
                return None
            request = record.request
            if callable(lifecycle_reason):
                lifecycle_reason = lifecycle_reason(request)
            if lifecycle_reason is not None:
                if record.reject_before_claim(lifecycle_reason):
                    append_event(self.journal, self.audit_health, "lifecycle_rejected",
                                 request.request_id, request.operation,
                                 {"reason": lifecycle_reason})
                return record
            if not record.claim():
                return record
            return record

    def cancel_if_queued(self, record, reason):
        with self.admission_lock:
            if not record.cancel_if_queued(reason):
                return False
            append_event(self.journal, self.audit_health, "preclaim_cancelled",
                         record.request.request_id, record.request.operation,
                         {"reason": reason})
            return True

    def complete(self, record, outcome):
        record.complete(outcome)
        if outcome.get("outcome") == "controller_rejected":
            append_event(self.journal, self.audit_health, "controller_rejected",
                         record.request.request_id, record.request.operation,
                         {"reason": outcome.get("reason")})
        append_event(self.journal, self.audit_health,
                     "execution_completed" if outcome.get("outcome") != "confirmation_unknown"
                     else "execution_indeterminate",
                     record.request.request_id, record.request.operation, outcome)

    def capture_commit(self, record, outcome):
        record.capture_commit(outcome)

    def mark_indeterminate(self, record, captured_outcome):
        record.mark_indeterminate(captured_outcome)
        append_event(self.journal, self.audit_health, "execution_indeterminate",
                     record.request.request_id, record.request.operation,
                     captured_outcome)

    def close_admission(self):
        cancelled = []
        fatal = None
        with self.admission_lock:
            self.accepting = False
            while True:
                try:
                    record = self.requests.get_nowait()
                except queue.Empty:
                    break
                if record.cancel_if_queued("transport_shutdown_before_claim"):
                    cancelled.append(record)
                    try:
                        append_event(self.journal, self.audit_health, "preclaim_cancelled",
                                     record.request.request_id, record.request.operation,
                                     {"reason": "transport_shutdown_before_claim"})
                    except BaseException as exc:
                        fatal = fatal or exc
        if fatal is not None:
            raise fatal
        return cancelled


def default_socket_path():
    uid = os.getuid()
    runtime = os.environ.get("XDG_RUNTIME_DIR")
    if runtime:
        runtime_path = os.path.abspath(runtime)
        info = os.lstat(runtime_path)
        if (not stat.S_ISDIR(info.st_mode) or stat.S_ISLNK(info.st_mode)
                or info.st_uid != uid or info.st_mode & 0o077):
            raise PermissionError("XDG_RUNTIME_DIR must be a private directory owned by this user")
        parent = os.path.join(runtime_path, "compainion")
    else:
        parent = os.path.join("/tmp", f"compainion-{uid}")
    os.makedirs(parent, mode=0o700, exist_ok=True)
    info = os.lstat(parent)
    if (not stat.S_ISDIR(info.st_mode) or stat.S_ISLNK(info.st_mode)
            or info.st_uid != uid or info.st_mode & 0o077):
        raise PermissionError("control socket directory must be a private directory owned by this user")
    return os.path.join(parent, "ffxi-control-v2.sock")


class UnixControlServer:
    def __init__(self, path, broker, request_timeout=30, heartbeat=None,
                 delivery_history_capacity=DEFAULT_DELIVERY_HISTORY_CAPACITY):
        if (type(delivery_history_capacity) is not int
                or not 1 <= delivery_history_capacity <= MAX_DELIVERY_HISTORY_CAPACITY):
            raise ValueError("delivery_history_capacity must be an integer from 1 through 8192")
        self.path = os.fspath(path)
        self.broker = broker
        self.journal = broker.journal
        self.audit_health = broker.audit_health
        self.expected_uid = os.getuid()
        self.request_timeout = request_timeout
        self.heartbeat = heartbeat
        self._socket = None
        self._thread = None
        self._stop = threading.Event()
        self._socket_identity = None
        self._active_lock = threading.Lock()
        self._clients = set()
        self._client_threads = set()
        self._delivery_lock = threading.Lock()
        self._delivery_history = deque(maxlen=delivery_history_capacity)
        self.broker.set_shutdown_callback(self.request_shutdown)

    def start(self):
        parent = os.path.dirname(os.path.abspath(self.path))
        os.makedirs(parent, mode=0o700, exist_ok=True)
        info = os.lstat(parent)
        if (not stat.S_ISDIR(info.st_mode) or stat.S_ISLNK(info.st_mode)
                or info.st_uid != os.getuid() or info.st_mode & 0o077):
            raise PermissionError("socket parent must be a private directory owned by this user")
        if os.path.lexists(self.path):
            raise FileExistsError("refusing to replace an existing socket path")
        listener = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        try:
            listener.bind(self.path)
            os.chmod(self.path, 0o600)
            info = os.lstat(self.path)
            if not stat.S_ISSOCK(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
                raise PermissionError("socket permissions or ownership are unsafe")
            self._socket_identity = (info.st_dev, info.st_ino)
            listener.listen(8)
            listener.settimeout(0.25)
            self._socket = listener
            self._thread = threading.Thread(target=self._serve, name="compainion-control-accept")
            self._thread.start()
            return self
        except BaseException:
            listener.close()
            self._unlink_owned_socket()
            raise

    def stop(self):
        self.request_shutdown()
        fatal = None
        try:
            self.broker.close_admission()
        except BaseException as exc:
            fatal = exc
        with self._active_lock:
            threads = list(self._client_threads)
        if self._thread is not None:
            self._thread.join(timeout=2)
            if self._thread.is_alive():
                raise RuntimeError("control accept worker did not stop")
        for worker in threads:
            worker.join(timeout=2)
            if worker.is_alive():
                raise RuntimeError("control client worker did not stop")
        self._unlink_owned_socket()
        if fatal is not None:
            raise fatal

    def request_shutdown(self):
        """Signal/close transport resources without joining any worker."""
        self._stop.set()
        with self._active_lock:
            clients = list(self._clients)
        for client in clients:
            try:
                client.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            try:
                client.close()
            except OSError:
                pass
        if self._socket is not None:
            try:
                self._socket.close()
            except OSError:
                pass

    def _unlink_owned_socket(self):
        try:
            info = os.lstat(self.path)
            if stat.S_ISSOCK(info.st_mode) and (info.st_dev, info.st_ino) == self._socket_identity:
                os.unlink(self.path)
        except FileNotFoundError:
            pass

    @staticmethod
    def _peer_uid(client):
        if not hasattr(socket, "SO_PEERCRED"):
            raise PermissionError("Unix peer credentials are unavailable")
        credentials = client.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED,
                                        struct.calcsize("3i"))
        _, uid, _ = struct.unpack("3i", credentials)
        return uid

    def _serve(self):
        while not self._stop.is_set():
            try:
                client, _ = self._socket.accept()
            except socket.timeout:
                self._observe_heartbeat()
                self._prune_client_threads()
                if not self.broker.accepting:
                    self._stop.set()
                continue
            except OSError:
                if self._stop.is_set():
                    break
                continue
            with self._active_lock:
                if self._stop.is_set() or not self.broker.accepting:
                    client.close()
                    break
                self._clients.add(client)
                worker = threading.Thread(target=self._handle_client, args=(client,),
                                          name="compainion-control-client")
                self._client_threads.add(worker)
                worker.start()

    def _prune_client_threads(self):
        with self._active_lock:
            self._client_threads = {worker for worker in self._client_threads
                                    if worker.is_alive()}

    def _handle_client(self, client):
        ingress_id = uuid.uuid4().hex
        record = None
        delivery = None
        request_id = operation = None
        try:
            client.settimeout(0.25)
            uid = self._peer_uid(client)
            if uid != self.expected_uid:
                append_event(self.journal, self.audit_health, "transport_rejected", details={
                    "reason": "unauthorized_peer", "uid": uid, "ingress_id": ingress_id})
                self._send(client, None, None, ingress_id, "rejected", "unauthorized_peer", None)
                return
            frame = self._read_frame(client, deadline=time.monotonic() + 30)
            request = parse_request(frame)
            request_id, operation = request.request_id, request.operation
            append_event(self.journal, self.audit_health, "request_received", request_id,
                         operation, {"ingress_id": ingress_id, "peer_uid": uid})
            append_event(self.journal, self.audit_health, "request_validated", request_id,
                         operation, {"ingress_id": ingress_id})
            append_event(self.journal, self.audit_health, "request_authorized", request_id,
                         operation, {"ingress_id": ingress_id, "peer_uid": uid})
            admitted = self.broker.admit(request, ingress_id)
            record = admitted.record
            if admitted.disposition == "conflict":
                self._send(client, request_id, operation, ingress_id, "conflict",
                           admitted.reason, None, admitted.conflict)
                return
            if admitted.disposition == "duplicate_in_progress":
                self._send(client, request_id, operation, ingress_id,
                           "duplicate_in_progress", admitted.reason,
                           record.execution_view())
                return
            if admitted.disposition == "replayed":
                self._send(client, request_id, operation, ingress_id, "replayed", None,
                           record.execution_view())
                return
            if admitted.disposition == "rejected" and record is None:
                self._send(client, request_id, operation, ingress_id, "rejected",
                           admitted.reason, None)
                return
            if record.state == "rejected":
                self._send(client, request_id, operation, ingress_id, "rejected",
                           admitted.reason or record.execution_view().get("reason"),
                           record.execution_view())
                return
            delivery = DeliveryAttempt(request_id, operation, ingress_id)
            deadline = time.monotonic() + self.request_timeout
            while not record.done.is_set() and not self._stop.is_set():
                self._observe_heartbeat()
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    if self.broker.cancel_if_queued(record, "event_loop_queue_timeout"):
                        break
                    deadline = float("inf")
                record.done.wait(min(0.1, remaining) if remaining != float("inf") else 0.1)
            if self._stop.is_set():
                return
            self._send(client, request_id, operation, ingress_id, "accepted", None,
                       record.execution_view(), delivery=delivery)
        except ProtocolError as exc:
            request_id, operation = exc.request_id, exc.operation
            append_event(self.journal, self.audit_health, "transport_rejected", request_id,
                         operation, {"reason": exc.code, "ingress_id": ingress_id})
            self._send(client, request_id, operation, ingress_id, "rejected", exc.code, None)
        except (OSError, PermissionError, ValueError):
            append_event(self.journal, self.audit_health, "transport_rejected", request_id,
                         operation, {"reason": "transport_error", "ingress_id": ingress_id})
        finally:
            if delivery is not None and delivery.finish("unknown"):
                try:
                    self._record_delivery(delivery, "unknown")
                except BaseException:
                    pass
            try:
                client.close()
            except OSError:
                pass
            with self._active_lock:
                self._clients.discard(client)

    def _send(self, client, request_id, operation, ingress_id, disposition, reason,
              execution, conflict=None, delivery=None):
        delivery = delivery or DeliveryAttempt(request_id, operation, ingress_id)
        try:
            append_event(self.journal, self.audit_health, "response_pending", request_id,
                         operation, {"ingress_id": ingress_id,
                                     "delivery_attempt_id": delivery.delivery_attempt_id})
            raw = encode_response(request_id, operation, ingress_id=ingress_id,
                                  delivery_attempt_id=delivery.delivery_attempt_id,
                                  ingress_disposition=disposition,
                                  ingress_reason=reason, execution=execution,
                                  conflict=conflict)
        except (ValueError, TypeError):
            if delivery.finish("failed"):
                self._record_delivery(delivery, "failed")
            return False
        try:
            client.sendall(raw)
        except OSError:
            # sendall() may have transmitted a prefix before raising; the
            # client-visible outcome is therefore unknown rather than failed.
            if delivery.finish("unknown"):
                self._record_delivery(delivery, "unknown")
            return False
        except BaseException:
            if delivery.finish("unknown"):
                try:
                    self._record_delivery(delivery, "unknown")
                except BaseException:
                    pass
            raise
        if delivery.finish("delivered"):
            self._record_delivery(delivery, "delivered")
        return True

    def _record_delivery(self, delivery, state):
        snapshot = delivery.snapshot()
        if snapshot["state"] != state:
            raise RuntimeError("delivery record state does not match terminal event")
        with self._delivery_lock:
            self._delivery_history.append(snapshot)
        append_event(self.journal, self.audit_health, f"response_delivery_{state}",
                     delivery.request_id, delivery.operation,
                     {"ingress_id": delivery.ingress_id,
                      "delivery_attempt_id": delivery.delivery_attempt_id})

    def recent_delivery_attempts(self):
        """Return copied terminal delivery records, oldest retained first."""
        with self._delivery_lock:
            return [dict(attempt) for attempt in self._delivery_history]

    def _observe_heartbeat(self):
        if self.heartbeat is None:
            return
        observation = self.heartbeat.observe()
        if observation is not None:
            append_event(self.journal, self.audit_health, "event_loop_stall_observed",
                         details=observation)
            LOG.warning("control event loop stalled: heartbeat_age_seconds=%.3f",
                        observation["age_seconds"])

    @staticmethod
    def _read_frame(client, deadline):
        data = bytearray()
        while time.monotonic() < deadline:
            try:
                chunk = client.recv(min(4096, MAX_FRAME_BYTES + 1 - len(data)))
            except socket.timeout:
                continue
            if not chunk:
                raise ProtocolError("invalid_json", "Connection ended before a complete request.")
            data.extend(chunk)
            if len(data) > MAX_FRAME_BYTES:
                raise ProtocolError("frame_too_large", "Request frame exceeds the size limit.")
            if b"\n" in chunk:
                if data.count(b"\n") != 1 or not data.endswith(b"\n"):
                    raise ProtocolError("invalid_schema", "Send exactly one JSON Lines request.")
                return bytes(data[:-1])
        raise ProtocolError("request_timeout", "Request frame deadline expired.")
