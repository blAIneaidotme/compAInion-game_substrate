# Local Companion Control Interface

**Status:** Architecture record. The controlled successor implements this interface design; this does not establish identity with or alter the live Hawtsforyou process.

This document records the current design for a local control boundary between Codex or another authorized client and a running game companion. It is based on the repository copy of `psms_ffxi_cast_retry_v3.py`. The live Hawtsforyou process was launched from a Downloads path that no longer exists; the repository copy has not been proven identical to that process.

For the inspected v2 implementation and WHM's actual native/controller command
surfaces, read the [WHM capability, command, and companion-state investigation](whm-capability-and-state-investigation.md).
This architecture record retains earlier proposals as history; its proposed
operations are not proof of current interface support. The current operation
list is defined in `compainion_control/protocol.py` and exercised by the
control-interface tests.

## Goals and boundaries

The interface lets authorized local clients request status, inspect selected state, and submit explicitly supported controls without taking over the companion's terminal or obtaining access to its game connection.

```text
Codex / authorized client
          |
          | authenticated, versioned local requests
          v
Local control interface
  - authenticates and validates
  - records request and decision events
  - queues typed requests
          |
          | event-loop-owned snapshots and requests
          v
Companion adapter ---> existing Controls object
                              |
                              | existing game protocol only
                              v
                       FFXI server
```

The transport must not expose shell execution, Python execution, raw packets, or FFXI network sockets. It forwards only validated typed operations to the companion's existing event loop. The FFXI server remains authoritative for game outcomes.

### Formation boundary

The proposed [Formation System](../PROJECT_DIRECTION_AND_PROGRESS.md#formation-system) may supply desired slots. The existing PC event loop and `Controls` retain gameplay authority. Preset selection grants no movement permission. Keep follow, stop, party acceptance, healing, rest and Raise controls independent. A future adapter must discard superseded goals and yield to stop, recovery, cast holds and human takeover. No formation operation or new transport is added to protocol v2.

## Confirmed architectural decisions

These decisions were explicitly requested and confirmed:

1. The interface uses a local Unix-domain socket with access restricted to the owning user.
2. Local clients authenticate before using the interface.
3. Requests use a versioned protocol and an explicit operation allowlist. Every request is validated before it reaches the companion controller.
4. **`Controls` remains the sole decision-maker.** The adapter is a transport boundary, not another controller.
5. The adapter does not own, read from, or write to the FFXI network connection. All FFXI sockets and packet handling remain private to the companion.
6. Read operations return snapshots of existing state, created on the event-loop thread.
7. Write operations enter a typed request queue and are processed on that same event-loop thread. No other thread reads or mutates `Controls`.
8. Follow movement and party acceptance are independently controllable capabilities. Existing terminal commands, including `/follow` and `/stop`, keep their established behavior.
9. A request being accepted, a controller executing it, and the FFXI server confirming its outcome are distinct states.
10. FFXI behavior belongs in an FFXI adapter. The control protocol and transport must remain usable by future game adapters.
11. The first implementation must not restart or attach to the current live process. It is introduced only in a later, controlled launch.

## Initial operations

The initial read operations are `status`, `vitals`, `party`, `target`, `controller_modes`, `capabilities`, and `recent_events`.

The initial write operations are `set_autoheal`, `set_autorest`, `set_follow`, and `supported_command`. The independent capability model also includes `set_party_accept` and `set_raise_accept` so the full set is explicit:

| Capability | Operation | Intended effect |
| --- | --- | --- |
| Follow movement | `set_follow` | Enable or disable movement following independently. |
| Party acceptance | `set_party_accept` | Enable or disable the existing party-acceptance behavior independently. |
| Automatic healing | `set_autoheal` | Enable or disable the existing healing policy. |
| Automatic recovery | `set_autorest` | Enable or disable the existing recovery policy. |
| Raise acceptance | `set_raise_accept` | Enable or disable the existing Raise-acceptance policy. |

`set_party_accept` and `set_raise_accept` are additions to the initial operation list, required by the subsequently confirmed independent-capability design.

The `supported_command` operation accepts a registered command identifier and typed arguments, never an arbitrary terminal string. The exact command identifiers remain to be selected. Each identifier must map to a documented existing controller operation and must not bypass controller rules.

For the first controlled successor, `supported_command` and direct Cure execution are deferred. The five mode setters change local controller state and may allow the existing autonomous controller to act on a later tick. Their responses do not claim movement, invitation acceptance, or Raise server confirmation; no per-request action correlation is implemented yet.

## Proposed protocol and security details

The following are implementation proposals, not yet finalized choices.

### Request and response

Proposed transport: UTF-8 JSON Lines over `AF_UNIX` `SOCK_STREAM`, one request and one response per connection. Set a small fixed maximum frame size (proposed 16 KiB), reject invalid UTF-8, malformed JSON, duplicate or missing required fields, unsupported versions, unknown operations, and unexpected arguments.

Proposed request envelope:

```json
{
  "protocol": "compainion-control",
  "version": 1,
  "request_id": "client-generated-unique-id",
  "operation": "set_follow",
  "arguments": {"enabled": true}
}
```

Proposed response envelope:

```json
{
  "protocol": "compainion-control",
  "version": 1,
  "request_id": "client-generated-unique-id",
  "operation": "set_follow",
  "accepted": true,
  "rejection_reason": null,
  "resulting_controller_state": {"follow": true},
  "server_confirmation": "not_required"
}
```

Every response includes the request ID, requested operation, accepted/rejected decision, rejection reason when rejected, resulting controller state, and whether game-server confirmation is pending. Read-only operations use `server_confirmation: "not_applicable"`; state-setting operations normally use `"not_required"`. Supported game actions can return `"pending"`, followed by later action-result events.

### Authentication and socket lifecycle

Proposed baseline: place the socket under a per-user runtime directory such as `$XDG_RUNTIME_DIR/compainion/`, create/check the directory as owned by the effective user with mode `0700`, and set the socket mode to `0600`. Reject unexpected ownership, type, or symlink state instead of blindly removing an existing path.

Authenticate the peer using Unix peer credentials (`SO_PEERCRED`) and require the expected UID. Whether peer credentials alone meet the authorized-agent requirement, or whether clients also need per-agent capability credentials and scopes, remains unresolved. Credentials, if added, must not appear in command-line arguments, environment dumps, or logs.

The socket should be created by the companion and removed only through safe lifecycle handling. A stale socket must be checked for ownership and type before cleanup. Socket path, instance naming, and stale-socket recovery behavior need to be settled before implementation.

### Validation and authorization

Validation has two layers:

- **Transport validation:** authentication, protocol version, frame size, JSON schema, operation allowlist, argument types/ranges, and request ID shape.
- **Controller validation:** state-dependent checks performed on the event-loop thread by the existing controller or thin adapter. A validly formed request can still be rejected because the companion is dead, busy, out of range, missing a target, or otherwise unable to perform it.

The adapter must use typed methods and registered command identifiers. It must never accept packet bytes or pass arbitrary caller-provided strings to a shell, interpreter, or unrestricted command parser.

## Event-loop integration

The narrow integration point in the repository copy is the `visit()` loop in `psms_ffxi_cast_retry_v3.py`. That loop receives game packets, updates `Controls`, calls `Controls.tick()`, wraps the returned payload, and sends it through the existing UDP connection. The terminal command path also calls `Controls.tick()` from that loop.

Proposed integration keeps the existing game event loop as the only owner of controller state:

1. A socket I/O worker authenticates clients and validates protocol shape and operation arguments. It has no reference to `Controls` or the FFXI socket.
2. It places typed requests into a bounded queue.
3. At a defined point in each existing loop iteration, the event-loop thread drains the queue, handles reads by building state snapshots, and handles writes through the FFXI adapter's explicit controller methods.
4. The event-loop thread returns the decision/result to the socket worker for the response. If an action awaits game confirmation, its request ID remains associated with a pending action and a later event records the result.
5. The existing controller continues to decide whether and how to act. The interface does not call the UDP socket or construct protocol packets.

The successor processes at most one queued request per map-loop iteration. With the existing 250 ms loop delay, the nominal upper rate is four requests per second and can be lower when map responses are delayed. Ordering is `receive()` events, poll/handle terminal input through `tick()`, then claim one external request. A write received in the same iteration as terminal input is explicitly rejected with terminal priority; reads snapshot state after `tick()`. Requests received before zone readiness or during logout are rejected. During transport shutdown, queued requests are cancelled, while already-claimed requests finish on the event-loop thread and keep their journal outcome.

The socket worker must not block the game loop. The queue is bounded; overload behavior is explicit rejection, not unbounded buffering. Request ordering is serialized by the event loop. State reads are snapshots made there, not direct reads from the socket worker.

## Controller changes needed

The repository `Controls` object retains source fields for vitals, party, target, and controller modes, and the current loop runs `Controls.receive()` and `Controls.tick()` on one thread. It does not expose a structured status read API: `self.state` is only the most recent deduplicated status string. It also has no retained event journal. Status must be synthesized from the current fields, and recent events require additive recording.

An additive controller API is needed for independently changing modes. In particular, the current `/follow` command sets follow movement and party acceptance together, while `/stop` disables following and party acceptance together. The new `set_follow` and `set_party_accept` capabilities must not implement these operations by changing the legacy command meanings or by invoking an alias with extra side effects.

Add explicit event-loop-only methods for the five independent capabilities. These methods should update the relevant existing mode state and any required bookkeeping, then let existing logic (`needs_cure`, `rest_tick`, invitation handling, following, and Raise handling) continue to determine behavior. They must not introduce new healing, movement, recovery, or Raise decision policies. The historical terminal command path remains unchanged.

For `supported_command`, define a finite registry of command identifiers and typed parameters. Each entry maps to a deliberately selected existing controller method/path. The first registry should remain small; commands that cannot report a reliable controller acceptance or game outcome should not be exposed until their result semantics are defined.

## Request and outcome logging

The audit log should distinguish at least these events:

1. `requested` — authenticated client submitted an operation.
2. `authorized` or `rejected` — credential and protocol/allowlist validation result.
3. `accepted` or `controller_rejected` — event-loop/controller decision, including a reason on rejection.
4. `executed` — the controller produced an action that the existing event loop sent through its FFXI connection.
5. `server_confirmed`, `server_failed`, or `confirmation_unknown` — a matching result observed from the server, or a defined timeout/unknown outcome.

Mode changes generally have no server confirmation requirement. The adapter must not label an accepted or transmitted action as server-confirmed. Correlation IDs link later results to the originating request. Autonomous controller actions can have internal event IDs without a client request ID.

Proposed log format is append-only JSON Lines with UTC and monotonic timestamps, operation and request ID, authenticated client identity, decision, rejection reason, safe state summary, and confirmation phase. Do not log credentials, raw packets, or unnecessary account secrets. Proposed permissions are `0600` in a user-private state directory. Retention and rotation remain unresolved.

## Proposed files

The current repository has standalone Python scripts and archived conversation documents, but no established application package or test suite. To keep historical implementation files intact, add a successor implementation and reusable transport modules rather than editing or overwriting `psms_ffxi_cast_retry_v3.py`:

```text
compainion_control/
  __init__.py
  protocol.py              # Versioned envelopes, schemas, bounds, errors
  auth.py                  # Peer credential checks and optional client credentials
  server.py                # Unix socket lifecycle and bounded request I/O
  adapter.py               # Game-neutral adapter contract and typed request/result types
  audit.py                 # Structured lifecycle events and recent-event buffer
psms_ffxi_control_adapter.py  # FFXI snapshots and typed operations over Controls
psms_ffxi_control_v1.py       # Explicit controlled successor entrypoint / event-loop hook
tests/control/
  test_protocol.py
  test_auth.py
  test_server.py
  test_ffxi_adapter.py
  test_event_loop_queue.py
```

`psms_ffxi_control_v1.py` must be created only after the implementation source is reviewed and chosen. The current repository copy is a design candidate, not proof of what the live Downloads-launched process contains. The successor must preserve the existing iteration files and make its source baseline explicit.

The game-neutral package owns framing, authentication, schemas, dispatch lifecycle, and audit structure. The FFXI adapter owns field-to-snapshot mapping, capability setters, command registry, and correlation to FFXI events. Other adapters can implement the same typed contract without importing FFXI packet or game concepts.

## Testing plan

Tests must not connect to LandSandBoat or start a second game session.

1. **Protocol unit tests:** supported version and operations; valid and invalid schemas; unknown fields/operations; malformed JSON; oversized frames; request IDs; missing or extra arguments.
2. **Authentication and filesystem tests:** peer UID acceptance/rejection; directory/socket modes; ownership checks; symlink and unexpected-path rejection; stale-socket policy; credentials excluded from logs.
3. **Transport tests:** local socket round trips with a fake adapter; concurrent clients; bounded-queue behavior; timeouts; one request receiving one correlated response; no shell or packet fields accepted.
4. **Adapter tests:** snapshots are copied and timestamped; vitals age is represented; each independent capability changes only its intended mode; existing `/follow` and `/stop` behavior remains unchanged; unsupported commands reject with a reason.
5. **Event-loop tests:** only the simulated owner thread touches the fake `Controls`; requests are processed in queue order; state-sensitive rejections are returned; read snapshots reflect the state after preceding queued writes.
6. **Outcome tests:** requested, accepted, executed, server-confirmed, failed, and timeout/unknown records remain distinct and correlated. Mode changes do not falsely claim server confirmation.
7. **Controlled launch validation:** only after a source baseline is explicitly selected, launch the successor separately under controlled conditions. Do not restart, attach to, or send requests to the current live process as part of initial development tests.

## Unresolved questions

- Is `SO_PEERCRED` plus same-user socket permissions sufficient, or are per-agent credentials and read/write scopes required from the first version?
- What socket instance name and client identity format should be used?
- Which exact `supported_command` identifiers and typed arguments belong in version 1?
- What state freshness limits should apply to status, party, target, and vitals snapshots?
- Which controller events reliably confirm each action, and what timeout makes the result `confirmation_unknown`?
- Where should the audit log live, how long should it be retained, and should it rotate?
- How should a client retrieve later action results: polling `recent_events`, a request-status operation, or server-pushed notifications? The first version can use `recent_events`, but this choice should be confirmed.
- The approved source baseline is `psms_ffxi_cast_retry_v3.py`; whether it matches the missing Downloads script used by the live process remains unknown.

## WHM capability diagnostics · 2026-12-20

The [offline job evaluator](job-capabilities.md) describes game mechanics,
progression and controller support. Protocol capability discovery continues to
describe control operations. The evaluator has no socket or runtime authority.
The existing event loop retains all control and send decisions. Accepting a
Raise offer is independent of the ability to cast Raise.

## Optional Hawtsforyou Cure capture

The successor exposes [local diagnostic capture](whm-shadow.md) through an
explicit launch option. The owner loop samples Cure lifecycle state and
enqueues detached observations without waiting on disk. The writer has no
control socket, gameplay reference or action callback. Only replay invokes
the resolver. The protocol, control operations and PSMS responsibilities
remain unchanged.
