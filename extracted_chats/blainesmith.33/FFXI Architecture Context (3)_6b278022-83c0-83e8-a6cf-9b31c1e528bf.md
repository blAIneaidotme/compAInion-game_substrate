# FFXI Architecture Context (3)

- Conversation ID: `6b278022-83c0-83e8-a6cf-9b31c1e528bf`
- Exported: 2026-12-23T16:55:40.232Z
- Scope: human-visible user/assistant messages on the active conversation branch
- Raw source: matching .raw.json archive containing the complete ChatGPT conversation endpoint response

---

## Assistant

The audit is sufficient to move from architecture into implementation. I recommend formally approving `psms_ffxi_cast_retry_v3.py` as the **repository source baseline for a new controlled successor**.

That approval has a deliberately narrow meaning:

- It is the most complete and suitable source iteration identified in the repository.
- It does not establish that it is identical to the code currently loaded by the live Hawtsforyou process.
- It does not authorize modifying historical scripts or interacting with the live process.
- New functionality should be additive and independently testable.

## Recommended implementation sequence

1. **Establish the successor** — preserve the selected baseline and create a separate implementation entry point.
2. **Build the control interface** — authenticated local Unix socket, bounded request queue, typed JSON Lines protocol.
3. **Expose read operations** — status, vitals, party, target, controller modes, and capability discovery.
4. **Add independent controls** — follow, party acceptance, autoheal, autorest, and Raise acceptance.
5. **Add observability** — immutable snapshots, freshness metadata, structured event journal, and request correlation.
6. **Test without the game** — fake events, fake send boundary, deterministic controller tests.
7. **Defer ambiguous actions** — Cure execution, Raise outcome correlation, and party failure correlation until their lifecycle semantics are sufficiently defined.

The existing terminal interface must continue working unchanged. All controller state reads and writes must remain on the event-loop thread.

## One important implementation distinction

Do not make perfect server confirmation a prerequisite for exposing every capability.

The interface should report the strongest evidence actually available:

- `controller_accepted`
- `packet_generated`
- `packet_sent`
- `server_confirmed`
- `server_failed`
- `confirmation_unknown`

For example, changing follow mode can be accepted locally without pretending the server acknowledged that particular request.

## Next step

I would have Codex verify the documentation diff, then implement the first controlled successor milestone. No further architecture document is necessary before beginning that work.

The baseline approval should be explicit in the implementation instructions: **use `psms_ffxi_cast_retry_v3.py` as the repository source baseline, not as a verified copy of the live process.**

## User

## **Next step**

I would have Codex verify the documentation diff, then implement the first controlled successor milestone. No further architecture document is necessary before beginning that work.



The baseline approval should be explicit in the implementation instructions: **use&#x20;**`psms_ffxi_cast_retry_v3.py`**&#x20;as the repository source baseline, not as a verified copy of the live process.**



lets do it

## Assistant

Use the following as the next Codex task. It explicitly approves `psms_ffxi_cast_retry_v3.py` as the repository baseline and authorizes implementation of the controlled successor while protecting the live process.

<WritingBlock id="63821" variant="document"># Task: Implement the First Controlled FFXI Successor

Repository: `/run/media/deck/WD5T/data_archive/blaineaidotme@gmail.com_repositories/compAInion-game_substrate`

## Authorization and baseline

**The approved repository source feature baseline is `psms_ffxi_cast_retry_v3.py`.**

Use this file as the source for a new controlled successor. This approval does NOT establish that the repository file is identical to the code currently loaded by the live Hawtsforyou process.

Do not modify, replace, rename, or delete the historical script. Preserve its behavior as a reference.

The existing live Hawtsforyou process must remain completely untouched.

## Phase 1 — Verify the existing documentation

Before implementation:

1. Inspect `docs/ffxi-controller-traceability.md`.
2. Inspect `docs/control-interface-architecture.md`.
3. Verify Markdown formatting, headings, code formatting, links, and technical consistency.
4. Run `git diff --check`.
5. Inspect untracked documentation separately; `git diff --check` alone does not validate untracked files.
6. Report any corrections made.

Do not rewrite or expand the architecture documents unnecessarily. The audit and architecture decisions are established. Correct demonstrable errors only.

## Phase 2 — Create the controlled successor

Create a separate successor based on `psms_ffxi_cast_retry_v3.py`.

Requirements:

- Preserve the existing controller's established behavior.
- Keep `Controls` as the sole decision-maker.
- Keep all controller state access and mutation on its existing event-loop thread.
- Keep the adapter as a transport boundary, not a second controller.
- Preserve existing terminal commands and their behavior.
- Do not introduce direct FFXI network access from the control-interface worker.
- Do not alter historical scripts.

Choose a clear successor filename consistent with the repository's conventions.

## Phase 3 — Implement the local control interface

Implement a local Unix domain socket interface using a typed JSON Lines protocol.

Security and transport requirements:

- Restrict access to the same operating-system user.
- Use Unix socket peer credentials where supported (`SO_PEERCRED`).
- Use restrictive socket directory and socket-file permissions.
- Validate incoming JSON and enforce a finite request schema.
- Use a bounded request queue.
- Reject malformed, unsupported, or unauthorized requests.
- Do not accept arbitrary Python expressions, shell commands, or arbitrary controller method names.
- Keep socket handling separate from controller execution.
- Queue typed requests for processing on the controller's event-loop thread.
- Return structured responses with request IDs and clear acceptance/rejection reasons.

The socket worker must never directly inspect or mutate `Controls`.

## Phase 4 — First supported operations

Implement the following read operations:

- `status`
- `vitals`
- `party`
- `target`
- `controller_modes`
- `capabilities`
- `recent_events`

Implement these independent controller operations:

- `set_follow`
- `set_party_accept`
- `set_autoheal`
- `set_autorest`
- `set_raise_accept`

Important: Follow and party acceptance must be independently controllable. Do not reuse legacy terminal commands in a way that couples these settings.

Use additive controller APIs. Preserve existing terminal command behavior.

For status and other reads:

- Produce copied or immutable snapshots.
- Include timestamps and freshness information where applicable.
- Do not toggle monitoring or other controller settings merely to obtain a read.
- Report unknown or unavailable data honestly.
- Do not invent a structured history from the existing terminal status string or movement trail.

For `recent_events`:

- Implement a bounded structured event journal.
- Include timestamps, event types, and relevant structured details.
- Use a cursor or equivalent mechanism to retrieve events incrementally.
- Do not represent terminal output as a substitute for structured events.

For capability discovery:

- Expose stable capability IDs, supported operations, argument schemas, read/write classification, restrictions, and availability.
- Keep static capability definitions separate from dynamic controller availability.
- Derive dynamic availability from actual controller state.
- Report unknown availability as unknown rather than guessing.

## Phase 5 — Action lifecycle and confirmation semantics

Represent action outcomes distinctly:

- `requested`
- `authorized` / `rejected`
- `controller_accepted` / `controller_rejected`
- `packet_generated`
- `packet_sent`
- `server_confirmed`
- `server_failed`
- `confirmation_unknown`

Do not claim server confirmation based solely on local controller acceptance or successful UDP transmission.

Follow mode changes are local state changes. Do not invent a per-request server acknowledgment.

Raise acceptance and party acceptance must not claim confirmation where the source protocol provides no correlated acknowledgment.

Cure execution is **not required in this first milestone**. Do not expose an action as fully supported if its request/result correlation is not implemented.

## Phase 6 — Tests

Implement deterministic unit tests using:

- Fake game events.
- A fake packet-send boundary.
- No real FFXI server connection.
- No interaction with the live companion process.

At minimum, test:

1. Read snapshots and freshness.
2. Independent follow and party-acceptance setters.
3. Legacy terminal command behavior remains intact.
4. Autoheal enable/disable behavior, including active-cast handling.
5. Autorest versus manual-rest behavior.
6. Raise acceptance state and pending-offer behavior.
7. Strict request validation and rejection.
8. Bounded queue behavior.
9. Event journal ordering, retention, and cursor retrieval.
10. Capability discovery schema and dynamic availability.
11. Event-loop ownership of all controller reads and writes.
12. Correct distinctions between local acceptance, packet transmission, and server confirmation.

Tests must not require the game to be running.

## Hard safety constraints

Do NOT:

- Start another FFXI companion.
- Connect to the FFXI server.
- Restart, stop, signal, attach to, or inject input into the live Hawtsforyou process.
- Use its terminal or PTY.
- Modify the currently running process or its environment.
- Assume the live process is running the repository's `cast_retry_v3.py`.
- Change production server configuration.
- Introduce a background daemon or automatic startup behavior.

All work must be limited to repository files and isolated unit tests.

## Completion criteria

The milestone is complete when:

- Documentation has been checked.
- The new successor exists independently of historical scripts.
- The local control interface is implemented.
- The first read and independent control operations are implemented.
- Structured events and capability discovery work.
- Automated tests pass without a game connection.
- Existing terminal behavior is preserved.
- The live Hawtsforyou process has not been contacted or disturbed.

Do not commit or push unless explicitly requested.

## Final report

Provide:

1. Files created and modified.
2. Successor filename and baseline used.
3. Interface protocol and security implementation.
4. Operations implemented and any intentionally deferred.
5. Tests run and exact results.
6. Any unresolved limitations.
7. Confirmation that no live process or game server was contacted.
8. Git status, including untracked files.

Prioritize a working, testable implementation over additional architecture documentation. If a requirement conflicts with the audited source behavior, stop and explain the conflict rather than silently changing controller semantics.</WritingBlock>

**After Codex finishes**, bring its final report and diff summary here. I'll review the implementation against the architecture decisions, especially event-loop ownership, independent controls, and whether the confirmation states accurately reflect what the FFXI protocol can prove.

## User

I’ll verify the two existing docs and repository state first, then build the successor as an isolated copy with a queued Unix-socket adapter and deterministic unit tests. I’ll keep all runtime work confined to fake events and a fake send boundary; I won’t launch or contact the live companion or game server.


we'll do it on the fly

## Assistant

Agreed. We'll work incrementally, with Codex doing the repository operations and me reviewing each meaningful result before we move on.

Start with the documentation and repository verification only. Have Codex:

1. Check `git status` and current branch.
2. Inspect both existing architecture documents.
3. Run `git diff --check`.
4. Check untracked documentation for formatting issues.
5. Report the results and any corrections.

**Don't start implementation yet.** I want to establish that the existing work is clean before we build on it. We'll then create the successor and implement it in manageable steps, testing as we go.

Keep the live Hawtsforyou process untouched throughout.

## User

Ran git status --short --branch && git diff --check && sed -n '1,240p' docs/ffxi-controller-traceability.md &…
      Ran sed -n '270,430p' psms_ffxi_cast_retry_v3.py && sed -n '470,710p' psms_ffxi_cast_retry_v3.py && sed -n '7

## Assistant

The command output is truncated in your message, so I can't verify the results yet.

Please have Codex provide the following as separate, concise outputs:

1. `git status --short --branch`
2. `git diff --check` and its exit status.
3. Documentation formatting findings, including any corrections.
4. Confirmation that both Markdown files were inspected completely.
5. Confirmation that no Python files or live processes were modified or contacted.

You can use this Codex prompt:

<WritingBlock id="73519" variant="chat_message">The previous command output was truncated. Do not make any changes yet.

Please report these checks separately, keeping the output concise:

1. `git status --short --branch`
2. `git diff --check`, including exit status.
3. Whether both `docs/ffxi-controller-traceability.md` and `docs/control-interface-architecture.md` were inspected completely.
4. Any Markdown formatting or technical consistency issues found.
5. Whether any corrections were made.
6. Whether any Python files were modified.
7. Confirm no live companion process or FFXI server was contacted.

Do not begin implementation. We will review these results before proceeding.</WritingBlock>

Once we have that, we'll move directly into creating the isolated successor.

## User

I'm giving you CODEX updates.



I’ll verify the two existing docs and repository state first, then build the successor as an isolated copy with a queued Unix-socket adapter and deterministic unit tests. I’ll keep all runtime work confined to fake events and a fake send boundary; I won’t launch or contact the live companion or game server.
```
      Ran git status --short --branch && git diff --check && sed -n '1,240p' docs/ffxi-controller-traceability.md &…
      Ran sed -n '270,430p' psms_ffxi_cast_retry_v3.py && sed -n '470,710p' psms_ffxi_cast_retry_v3.py && sed -n '7…
      Ran sed -n '1,100p' psms_ffxi_cast_retry_v3.py && sed -n '1080,1300p' psms_ffxi_cast_retry_v3.py && rg --file

```

## Assistant

Understood. You're relaying Codex's progress and command output as it happens. I'll treat each message as an update, not as a request for you to run another prompt.

So far, Codex has begun:

- Checking Git status and whitespace errors.
- Inspecting the controller implementation.
- Reviewing the source script's initialization and main loop.
- Listing repository files.

The output you've provided shows the commands, but not their results. I won't infer that the checks passed.

**Continue sending the Codex updates.** I'll review the findings as they arrive and flag issues or changes to make before we proceed.

## User

Edited 2 files (+3 -3)
  └ docs/control-interface-architecture.md (+2 -2)
 
-**Status:** Architecture record and implementation plan. No runtime interface is implemented yet.
+**Status:** Architecture record. The controlled successor implements this interface design; this does not establish identity with or alter the live Hawtsforyou process.
 
    ⋮
 - How should a client retrieve later action results: polling `recent_events`, a request-status operation, or server-pushed notifications? The first version can use `recent_events`, but this choice should be confirmed.
-- Which source snapshot is the approved base for a controlled successor, given that the live process's original Downloads script is missing?
+- The approved source baseline is `psms_ffxi_cast_retry_v3.py`; whether it matches the missing Downloads script used by the live process remains unknown.

  └ docs/ffxi-controller-traceability.md (+1 -1)
 
-- Whether the repository `cast_retry_v3.py` is the approved baseline for a new controlled successor; source completeness favors it, but runtime/source identity with the missing Downloads process is unknown.
+- Runtime/source identity between the approved repository baseline and the missing Downloads process remains unknown. The approved baseline for this controlled successor is `psms_ffxi_cast_retry_v3.py`.
 - Exact structured result contract for no-packet mode changes versus controller-rejected commands.
      Ran cp psms_ffxi_cast_retry_v3.py psms_ffxi_control_v1.py

## Assistant

Good. This is the first substantive implementation step.

**What Codex has done:**

- Updated both architecture documents to formally record approval of `psms_ffxi_cast_retry_v3.py`.
- Preserved the explicit uncertainty about whether that source matches the live process.
- Corrected the architecture status to distinguish the controlled successor from the live companion.
- Created `psms_ffxi_control_v1.py` as an independent copy of the approved baseline.

**My review:** These are appropriate changes. The baseline decision is now documented, and the historical script remains separate.

One thing to verify later: the successor must actually be the basis for all subsequent implementation—not merely a copied file while changes continue elsewhere.

Continue with the Codex updates.

## User

Agreed. I’m making `psms_ffxi_control_v1.py` the actual implementation entrypoint: its `Controls` class will contain the additive controller methods, its `visit()` loop will own and drain the typed request queue, and the transport package will stay game-neutral. The historical baseline will remain unchanged.

## Assistant

That is the correct ownership model.

I agree with the division:

- **`psms_ffxi_control_v1.py`** — authoritative implementation entrypoint and owner of the FFXI controller.
- **`Controls`** — owns controller state, policy, validation, and additive setters.
- **`visit()` event loop** — drains queued requests and performs all controller reads and writes.
- **Transport package** — handles socket communication, authentication, protocol validation, and request queuing without knowing FFXI controller internals.
- **Historical baseline** — remains unchanged.

One implementation detail I want Codex to preserve: process queued requests at a defined point in the event loop, with deterministic ordering relative to terminal input, `receive()`, and `tick()`. This prevents external commands from racing controller state transitions.

Continue.

## User

it'll be exciting to see what we can do with this

## Assistant

It will be. This is an important transition for CompAInion: we're moving from a companion controlled through a terminal into a system that can expose its capabilities to other software through a defined interface.

The bigger opportunity is what that enables later:

- **Individual agency:** Each companion retains its own controller, state, and personality.
- **Coordination:** Companions can exchange information and coordinate without surrendering individual decision-making.
- **Party intelligence:** A coordinator can reason about party composition, roles, positioning, and tactical needs.
- **World awareness:** Game-state observations become structured inputs for memory, perception, and decision-making.
- **Reusable architecture:** The same substrate can eventually support other games and environments.

The important part is getting the foundation right. If one companion can reliably expose its state, accept controlled instructions, and report what actually happened, we have a foundation to scale toward parties and eventually entire groups of autonomous characters.

For now, let's get this first interface working reliably.

## User

and I'm still blown away at how resource friendly this actually is

## Assistant

That's one of the most interesting aspects of what we're building.

The current headless FFXI companion isn't rendering a second game client, maintaining a full graphical environment, or running a large AI model continuously. It's primarily doing:

- Network protocol handling.
- Packet parsing and state tracking.
- Deterministic controller logic.
- Position and vitals monitoring.
- Event-driven decisions.
- Small amounts of state management.

Those are relatively inexpensive operations compared with running a full game client.

And that's an important architectural advantage for CompAInion.

**We can separate the cost of inhabiting a world from the cost of thinking about that world.**

A lightweight companion can maintain its connection, observe events, track state, and execute validated behavior. More expensive cognition can happen selectively:

- A small model handles routine interpretation.
- Specialized models handle particular cognitive tasks.
- A larger model handles complex planning or unfamiliar situations.
- Deterministic code handles safety, validation, and execution.

That means we shouldn't need a large model running continuously for every NPC or companion.

If we get this separation right, scaling from one companion to a party of six—or eventually much larger populations—becomes a substantially more interesting engineering problem than simply trying to run dozens of full AI clients.

## User

Edited 4 files (+315 -0)
  └ compainion_control/__init__.py (+5 -0)
+"""Game-neutral local control transport for CompAInion adapters."""
+
+PROTOCOL_NAME = "compainion-control"
+PROTOCOL_VERSION = 1
+

  └ compainion_control/journal.py (+45 -0)
+"""Bounded structured event journal with monotonically increasing cursors."""
+
+from collections import deque
+from datetime import datetime, timezone
+import threading
+import time
+
+
+class EventJournal:
+    def __init__(self, capacity=512):
+        if type(capacity) is not int or capacity < 1:
+            raise ValueError("capacity must be a positive integer")
+        self._events = deque(maxlen=capacity)
+        self._next_cursor = 1
+        self._lock = threading.Lock()
+
+    def append(self, event_type, request_id=None, operation=None, details=None):
+        with self._lock:
+            event = {
+                "cursor": self._next_cursor,
+                "timestamp": datetime.now(timezone.utc).isoformat(),
+                "monotonic": time.monotonic(),
+                "type": event_type,
+                "request_id": request_id,
+                "operation": operation,
+                "details": dict(details or {}),
+            }
+            self._next_cursor += 1
+            self._events.append(event)
+            return dict(event)
+
+    def read(self, after=0, limit=100):
+        with self._lock:
+            events = list(self._events)
+            latest = self._next_cursor - 1
+            first = events[0]["cursor"] if events else self._next_cursor
+            selected = [dict(event) for event in events
+                        if event["cursor"] > after][:limit]
+            return {
+                "events": selected,
+                "next_cursor": selected[-1]["cursor"] if selected else after,
+                "latest_cursor": latest,
+                "truncated": after < first - 1,
+            }
+

  └ compainion_control/protocol.py (+99 -0)
+"""Strict versioned JSON Lines request validation."""
+
+from dataclasses import dataclass
+import json
+import re
+
+from . import PROTOCOL_NAME, PROTOCOL_VERSION
+
+MAX_FRAME_BYTES = 16 * 1024
+MAX_EVENTS = 100
+REQUEST_ID = re.compile(r"^[A-Za-z0-9._:-]{1,64}$")
+
+READ_OPERATIONS = {
+    "status", "vitals", "party", "target", "controller_modes",
+    "capabilities", "recent_events",
+}
+SET_OPERATIONS = {
+    "set_follow", "set_party_accept", "set_autoheal", "set_autorest",
+    "set_raise_accept",
+}
+OPERATIONS = READ_OPERATIONS | SET_OPERATIONS
+
+
+class ProtocolError(ValueError):
+    def __init__(self, code, message, request_id=None, operation=None):
+        super().__init__(message)
+        self.code = code
+        self.request_id = request_id
+        self.operation = operation
+
+
+@dataclass(frozen=True)
+class Request:
+    request_id: str
+    operation: str
+    arguments: dict
+
+
+def _object_no_duplicates(pairs):
+    result = {}
+    for key, value in pairs:
+        if key in result:
+            raise ValueError("duplicate JSON key")
+        result[key] = value
+    return result
+
+
+def parse_request(frame):
+    if not isinstance(frame, bytes) or len(frame) > MAX_FRAME_BYTES:
+        raise ProtocolError("frame_too_large", "Request frame exceeds the size limit.")
+    try:
+        value = json.loads(frame.decode("utf-8"), object_pairs_hook=_object_no_duplicates,
+                           parse_constant=lambda _: (_ for _ in ()).throw(ValueError("invalid number")))
+    except (UnicodeDecodeError, json.JSONDecodeError, ValueError):
+        raise ProtocolError("invalid_json", "Request must be valid UTF-8 JSON.") from None
+    if not isinstance(value, dict):
+        raise ProtocolError("invalid_schema", "Request must be a JSON object.")
+    req_id, operation = value.get("request_id"), value.get("operation")
+    if set(value) != {"protocol", "version", "request_id", "operation", "arguments"}:
+        raise ProtocolError("invalid_schema", "Request has missing or unexpected fields.", req_id, operation)
+    if value["protocol"] != PROTOCOL_NAME or type(value["version"]) is not int or value["version"] != PROTOCOL_VERSION:
+        raise ProtocolError("unsupported_version", "Unsupported protocol name or version.", req_id, operation)
+    if not isinstance(req_id, str) or not REQUEST_ID.fullmatch(req_id):
+        raise ProtocolError("invalid_request_id", "request_id must be 1–64 safe characters.", None, operation)
+    if not isinstance(operation, str) or operation not in OPERATIONS:
+        raise ProtocolError("unsupported_operation", "Operation is not supported.", req_id, operation)
+    arguments = value["arguments"]
+    if not isinstance(arguments, dict):
+        raise ProtocolError("invalid_arguments", "arguments must be an object.", req_id, operation)
+    if operation in SET_OPERATIONS:
+        if set(arguments) != {"enabled"} or type(arguments.get("enabled")) is not bool:
+            raise ProtocolError("invalid_arguments", "Expected exactly one boolean argument: enabled.", req_id, operation)
+    elif operation == "recent_events":
+        if set(arguments) - {"after", "limit"}:
+            raise ProtocolError("invalid_arguments", "recent_events accepts only after and limit.", req_id, operation)
+        after, limit = arguments.get("after", 0), arguments.get("limit", 50)
+        if type(after) is not int or after < 0 or type(limit) is not int or not 1 <= limit <= MAX_EVENTS:
+            raise ProtocolError("invalid_arguments", "after must be nonnegative and limit must be 1–100.", req_id, operation)
+        arguments = {"after": after, "limit": limit}
+    elif arguments:
+        raise ProtocolError("invalid_arguments", "This read operation accepts no arguments.", req_id, operation)
+    return Request(req_id, operation, arguments)
+
+
+def encode_response(request_id, operation, *, accepted, reason=None, result=None,
+                    phase=None, server_confirmation="not_applicable"):
+    response = {
+        "protocol": PROTOCOL_NAME,
+        "version": PROTOCOL_VERSION,
+        "request_id": request_id,
+        "operation": operation,
+        "accepted": bool(accepted),
+        "rejection_reason": reason,
+        "phase": phase or ("controller_accepted" if accepted else "rejected"),
+        "resulting_controller_state": result,
+        "server_confirmation": server_confirmation,
+    }
+    return (json.dumps(response, separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")
+

  └ compainion_control/server.py (+166 -0)
+"""Same-UID Unix socket ingress. This module never receives a Controls reference."""
+
+from dataclasses import dataclass, field
+import os
+import queue
+import socket
+import stat
+import struct
+import threading
+
+from .protocol import MAX_FRAME_BYTES, ProtocolError, encode_response, parse_request
+
+
+@dataclass
+class QueuedRequest:
+    request: object
+    done: threading.Event = field(default_factory=threading.Event)
+    response: bytes | None = None
+
+
+def default_socket_path():
+    uid = os.getuid()
+    runtime = os.environ.get("XDG_RUNTIME_DIR")
+    if runtime:
+        runtime_path = os.path.abspath(runtime)
+        info = os.lstat(runtime_path)
+        if (not stat.S_ISDIR(info.st_mode) or stat.S_ISLNK(info.st_mode)
+                or info.st_uid != uid or info.st_mode & 0o077):
+            raise PermissionError("XDG_RUNTIME_DIR must be a private directory owned by this user")
+        parent = os.path.join(runtime_path, "compainion")
+    else:
+        parent = os.path.join("/tmp", f"compainion-{uid}")
+    os.makedirs(parent, mode=0o700, exist_ok=True)
+    info = os.lstat(parent)
+    if (not stat.S_ISDIR(info.st_mode) or stat.S_ISLNK(info.st_mode)
+            or info.st_uid != uid or info.st_mode & 0o077):
+        raise PermissionError("control socket directory must be a private directory owned by this user")
+    return os.path.join(parent, "ffxi-control-v1.sock")
+
+
+class UnixControlServer:
+    def __init__(self, path, requests, journal, expected_uid=None):
+        self.path = os.fspath(path)
+        self.requests = requests
+        self.journal = journal
+        self.expected_uid = os.getuid() if expected_uid is None else expected_uid
+        self._socket = None
+        self._thread = None
+        self._stop = threading.Event()
+        self._socket_identity = None
+
+    def start(self):
+        parent = os.path.dirname(os.path.abspath(self.path))
+        os.makedirs(parent, mode=0o700, exist_ok=True)
+        info = os.lstat(parent)
+        if not stat.S_ISDIR(info.st_mode) or stat.S_ISLNK(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
+            raise PermissionError("socket parent must be a private directory owned by this user")
+        if os.path.lexists(self.path):
+            raise FileExistsError("refusing to replace an existing socket path")
+        listener = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
+        try:
+            listener.bind(self.path)
+            os.chmod(self.path, 0o600)
+            info = os.lstat(self.path)
+            if not stat.S_ISSOCK(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
+                raise PermissionError("socket permissions or ownership are unsafe")
+            self._socket_identity = (info.st_dev, info.st_ino)
+            listener.listen(8)
+            listener.settimeout(0.25)
+            self._socket = listener
+            self._thread = threading.Thread(target=self._serve, name="compainion-control-socket", daemon=True)
+            self._thread.start()
+            return self
+        except BaseException:
+            listener.close()
+            if self._socket_identity:
+                self._unlink_owned_socket()
+            raise
+
+    def stop(self):
+        self._stop.set()
+        if self._socket:
+            self._socket.close()
+        if self._thread:
+            self._thread.join(timeout=2)
+        self._unlink_owned_socket()
+
+    def _unlink_owned_socket(self):
+        try:
+            info = os.lstat(self.path)
+            if stat.S_ISSOCK(info.st_mode) and (info.st_dev, info.st_ino) == self._socket_identity:
+                os.unlink(self.path)
+        except FileNotFoundError:
+            pass
+
+    @staticmethod
+    def _peer_uid(client):
+        if not hasattr(socket, "SO_PEERCRED"):
+            raise PermissionError("Unix peer credentials are unavailable")
+        credentials = client.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, struct.calcsize("3i"))
+        _, uid, _ = struct.unpack("3i", credentials)
+        return uid
+
+    def _serve(self):
+        while not self._stop.is_set():
+            try:
+                client, _ = self._socket.accept()
+            except (socket.timeout, OSError):
+                continue
+            with client:
+                client.settimeout(30)
+                try:
+                    uid = self._peer_uid(client)
+                    if uid != self.expected_uid:
+                        self.journal.append("rejected", details={"reason": "unauthorized_peer", "uid": uid})
+                        client.sendall(encode_response(None, None, accepted=False, reason="unauthorized_peer"))
+                        continue
+                    frame = self._read_frame(client)
+                    request = parse_request(frame)
+                    self.journal.append("requested", request.request_id, request.operation,
+                                        {"peer_uid": uid})
+                    self.journal.append("authorized", request.request_id, request.operation,
+                                        {"peer_uid": uid})
+                    item = QueuedRequest(request)
+                    try:
+                        self.requests.put_nowait(item)
+                    except queue.Full:
+                        self.journal.append("rejected", request.request_id, request.operation,
+                                            {"reason": "request_queue_full"})
+                        client.sendall(encode_response(request.request_id, request.operation,
+                                                       accepted=False, reason="request_queue_full"))
+                        continue
+                    if not item.done.wait(30):
+                        self.journal.append("confirmation_unknown", request.request_id, request.operation,
+                                            {"reason": "event_loop_timeout"})
+                        client.sendall(encode_response(request.request_id, request.operation,
+                                                       accepted=False, reason="event_loop_timeout",
+                                                       phase="confirmation_unknown"))
+                    else:
+                        client.sendall(item.response)
+                except ProtocolError as exc:
+                    self.journal.append("rejected", exc.request_id, exc.operation,
+                                        {"reason": exc.code})
+                    try:
+                        client.sendall(encode_response(exc.request_id, exc.operation,
+                                                       accepted=False, reason=exc.code))
+                    except OSError:
+                        pass
+                except (OSError, PermissionError, ValueError):
+                    self.journal.append("rejected", details={"reason": "transport_error"})
+
+    @staticmethod
+    def _read_frame(client):
+        data = bytearray()
+        while True:
+            chunk = client.recv(min(4096, MAX_FRAME_BYTES + 1 - len(data)))
+            if not chunk:
+                raise ProtocolError("invalid_json", "Connection ended before a complete request.")
+            data.extend(chunk)
+            if len(data) > MAX_FRAME_BYTES:
+                raise ProtocolError("frame_too_large", "Request frame exceeds the size limit.")
+            if b"\n" in chunk:
+                if data.count(b"\n") != 1 or not data.endswith(b"\n"):
+                    raise ProtocolError("invalid_schema", "Send exactly one JSON Lines request.")
+                return bytes(data[:-1])
+

## Assistant

This is a substantial first implementation step. The separation is taking shape correctly: the transport package has no `Controls` reference, and requests are queued rather than executed by the socket worker.

### Initial code review

The four new files establish:

| File | Responsibility |
|---|---|
| `__init__.py` | Protocol identity and version |
| `journal.py` | Bounded event retention and cursors |
| `protocol.py` | Strict JSON Lines validation |
| `server.py` | Unix socket, peer authentication, request queueing |

Several good decisions are already visible:
- Duplicate JSON keys are rejected.
- Requests have a finite operation allowlist.
- Setter arguments require actual booleans.
- Socket directory and file permissions are checked.
- Linux peer credentials are used.
- Existing socket paths are not blindly overwritten.
- Queue saturation is explicitly rejected.

### Three things I want addressed

**1. Event journal isolation**

`EventJournal.append()` and `read()` make shallow copies. Nested objects inside `details` can still be mutated after insertion or retrieval. Use deep copies or enforce immutable, JSON-compatible event details.

**2. Request timeout semantics**

The socket worker waits 30 seconds for the event loop. If that wait expires, the queued request remains eligible for execution. The client could receive `confirmation_unknown` and subsequently have the operation execute anyway.

We need an explicit timeout/cancellation policy that prevents misleading lifecycle reporting.

**3. Queue ownership and bounds**

The server receives its queue externally. Verify that the successor creates a bounded queue and that only the event loop consumes and executes its requests.

These are implementation refinements, not reasons to change the architecture.

**Continue with the controller integration.** I particularly want to see how Codex implements the setters and schedules queue draining relative to `receive()`, terminal input, and `tick()`.

No live-process interaction or game connection is authorized.

## User

I’m applying those refinements. The event journal will deep-copy and validate JSON data; the successor will own a bounded queue with the socket server as producer and the game loop as its sole consumer. Queue requests will be cancelled if they time out before the loop claims them; once claimed, the response will wait for the loop’s immediate result rather than report an outcome that might later change.

## Assistant

Agreed. That resolves the three concerns without changing the architecture.

The timeout policy is particularly important:

- **Queued, not claimed:** A timeout cancels the request, so it cannot execute later.
- **Claimed by the event loop:** The operation proceeds to an immediate controller result.
- **Response delivered:** The client receives the actual result, not an ambiguous timeout that could conceal a later execution.

One additional detail: make the claim/cancel transition atomic, so a timeout and event-loop claim cannot both win the race.

The ownership model is now clear:

<box border radius="lg" padding={3} gap={2}>
  <box background="surface-secondary" radius="md" padding={3} align="center">
    **External client / Codex**
  </box>
  <box align="center">
    <icon name="arrow-down" color="secondary" size="lg"/>
  </box>
  <box background="surface-secondary" radius="md" padding={3} align="center">
    **Unix socket transport**

    <text color="secondary" size="xs">Authentication · Validation · Bounded queue</text>
  </box>
  <box align="center">
    <icon name="arrow-down" color="secondary" size="lg"/>
  </box>
  <box border={{size:1,color:"#16A34A"}} radius="md" padding={3} align="center">
    **FFXI event loop**

    <text color="secondary" size="xs">Sole queue consumer · Controls · State ownership</text>
  </box>
  <box align="center">
    <icon name="arrow-down" color="secondary" size="lg"/>
  </box>
  <box background="surface-secondary" radius="md" padding={3} align="center">
    **LandSandBoat server**

    <text color="secondary" size="xs">Authoritative game state</text>
  </box>
</box>

I'm happy with this direction. The next important evidence will be the actual controller integration and tests demonstrating that the socket worker cannot bypass event-loop ownership.

Keep going.

## User

• Edited 2 files (+43 -9)
  └ compainion_control/journal.py (+7 -3)
 from collections import deque
+import copy
 from datetime import datetime, timezone
+import json
 import threading
   ⋮
         with self._lock:
+            safe_details = copy.deepcopy(dict(details or {}))
+            json.dumps(safe_details, allow_nan=False)
             event = {
   ⋮
                 "operation": operation,
-                "details": dict(details or {}),
+                "details": safe_details,
             }
   ⋮
             self._events.append(event)
-            return dict(event)
+            return copy.deepcopy(event)
 
   ⋮
             first = events[0]["cursor"] if events else self._next_cursor
-            selected = [dict(event) for event in events
+            selected = [copy.deepcopy(event) for event in events
                         if event["cursor"] > after][:limit]

  └ compainion_control/server.py (+36 -6)
     response: bytes | None = None
+    _state: str = "queued"
+    _lock: threading.Lock = field(default_factory=threading.Lock)
+
+    def claim(self):
+        with self._lock:
+            if self._state != "queued":
+                return False
+            self._state = "claimed"
+            return True
+
+    def cancel_if_queued(self):
+        with self._lock:
+            if self._state != "queued":
+                return False
+            self._state = "cancelled"
+            self.done.set()
+            return True
+
+    def complete(self, response):
+        with self._lock:
+            if self._state != "claimed":
+                raise RuntimeError("only a claimed request can complete")
+            self.response = response
+            self._state = "complete"
+            self.done.set()
 
    ⋮
                     if not item.done.wait(30):
-                        self.journal.append("confirmation_unknown", request.request_id, request.operation,
-                                            {"reason": "event_loop_timeout"})
-                        client.sendall(encode_response(request.request_id, request.operation,
-                                                       accepted=False, reason="event_loop_timeout",
-                                                       phase="confirmation_unknown"))
-                    else:
+                        if item.cancel_if_queued():
+                            self.journal.append("rejected", request.request_id, request.operation,
+                                                {"reason": "event_loop_queue_timeout"})
+                            client.sendall(encode_response(request.request_id, request.operation,
+                                                           accepted=False, reason="event_loop_queue_timeout"))
+                            continue
+                        # Claim and cancellation share the request lock. If the
+                        # loop won, wait for its synchronous result; never tell
+                        # the client the operation timed out and then execute it.
+                        item.done.wait()
+                    if item.response is not None:
                         client.sendall(item.response)
      Read server.py
      Read server.py

## Assistant

The two refinements address the main concerns from the previous review.

### 1. Event journal — corrected

The journal now:
- Deep-copies event details before storage.
- Rejects values that cannot be serialized as strict JSON, including NaN and Infinity.
- Returns deep copies from both `append()` and `read()`.

That prevents callers from mutating historical journal entries through shared nested objects.

One remaining consideration: `json.dumps()` validates serializability, but it does not impose a size limit on `details`. The journal has a bounded event count, but an individual event can still be large. A reasonable per-event size limit would make the memory bound more predictable.

### 2. Request timeout — corrected in principle

The `QueuedRequest` lock establishes the critical race:

- If cancellation wins, the event loop cannot claim the request.
- If claiming wins, cancellation fails and the client waits for the result.
- Only a claimed request can complete.

This is the correct state-transition model. It prevents a request from being reported as timed out and then executed afterward.

**One thing to verify:** the event loop must actually call `item.claim()` before executing anything, skip cancelled items, and call `item.complete(response)` afterward. The socket worker must never execute controller operations itself.

### 3. Next review priorities

The next integration pass should address three areas:

1. **Response semantics:** read operations should report something like `read_completed`, not `controller_accepted`. Setter acceptance must remain distinct from packet transmission and server confirmation.
2. **Event-loop integration:** verify the bounded queue, atomic claim, cancellation handling, and single-thread ownership in the actual successor.
3. **Shutdown behavior:** verify that stopping the socket server does not leave its worker blocked on a client request or interfere with the companion's game loop.

The architecture remains sound: transport authenticates and queues requests; the FFXI event loop owns controller state and execution; the game server remains authoritative.

Continue with the controller integration. Keep the live Hawtsforyou process and game session untouched.
