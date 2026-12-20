"""Bounded structured event journal with monotonically increasing cursors."""

from collections import deque
import copy
from datetime import datetime, timezone
import json
import threading
import time


class EventJournal:
    def __init__(self, capacity=512):
        if type(capacity) is not int or capacity < 1:
            raise ValueError("capacity must be a positive integer")
        self._events = deque(maxlen=capacity)
        self._next_cursor = 1
        self._lock = threading.Lock()

    def append(self, event_type, request_id=None, operation=None, details=None):
        with self._lock:
            safe_details = copy.deepcopy(dict(details or {}))
            json.dumps(safe_details, allow_nan=False)
            event = {
                "cursor": self._next_cursor,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "monotonic": time.monotonic(),
                "type": event_type,
                "request_id": request_id,
                "operation": operation,
                "details": safe_details,
            }
            self._next_cursor += 1
            self._events.append(event)
            return copy.deepcopy(event)

    def read(self, after=0, limit=100):
        with self._lock:
            events = list(self._events)
            latest = self._next_cursor - 1
            first = events[0]["cursor"] if events else self._next_cursor
            selected = [copy.deepcopy(event) for event in events
                        if event["cursor"] > after][:limit]
            return {
                "events": selected,
                "next_cursor": selected[-1]["cursor"] if selected else after,
                "latest_cursor": latest,
                "truncated": after < first - 1,
            }


class AuditHealth:
    """Process-local accounting for journal append failures."""

    def __init__(self):
        self._lock = threading.Lock()
        self._total = 0
        self._by_event_type = {}
        self._last = None
        self._invariant_faults = 0

    def record_append_failure(self, event_type, exc):
        now_utc = datetime.now(timezone.utc).isoformat()
        safe_type = event_type if isinstance(event_type, str) else "unknown"
        with self._lock:
            self._total += 1
            self._by_event_type[safe_type] = self._by_event_type.get(safe_type, 0) + 1
            self._last = {"event_type": safe_type, "exception_type": type(exc).__name__,
                          "timestamp": now_utc, "monotonic": time.monotonic()}

    def record_invariant_fault(self, fault):
        with self._lock:
            self._invariant_faults += 1
            self._last = {"event_type": "invariant_fault", "fault": str(fault),
                          "timestamp": datetime.now(timezone.utc).isoformat(),
                          "monotonic": time.monotonic()}

    def snapshot(self):
        with self._lock:
            return {"healthy": self._total == 0 and self._invariant_faults == 0,
                    "append_failures_total": self._total,
                    "append_failures_by_event_type": dict(self._by_event_type),
                    "invariant_faults_total": self._invariant_faults,
                    "last_append_failure": copy.deepcopy(self._last)}


def append_event(journal, audit_health, event_type, request_id=None,
                 operation=None, details=None):
    """Append best-effort; account for failure without recursively journaling it."""
    try:
        journal.append(event_type, request_id, operation, details)
        return True
    except BaseException as exc:
        audit_health.record_append_failure(event_type, exc)
        if isinstance(exc, Exception):
            return False
        raise

