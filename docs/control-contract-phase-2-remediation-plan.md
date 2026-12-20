# CompAInion — Control Contract Validation
## Phase 2: Remediation Design (Inspection Only)

This document proposes a lifecycle remediation based on inspection of the current repository implementation. It is a design plan, not an implementation authorization. No source or test changes are included here.

## 1. Executive summary

The current implementation has a useful atomic race between `QueuedRequest.claim()` and `cancel_if_queued()`, but it does not yet satisfy the request lifecycle contract. The principal defects are:

1. **Shutdown/enqueue race:** `UnixControlServer.stop()` drains the queue separately from `_serve()` inserting into it, so a request can be inserted after the drain. See `stop()` and `_serve()` in [`compainion_control/server.py`](../compainion_control/server.py#L110-L146) and [lines 189–195](../compainion_control/server.py#L189-L195).
2. **Claimed work can be stranded:** `process_control_request()` catches `Exception`, not `BaseException`; failure before `item.complete()` leaves the item claimed. Adapter execution, response construction, and completion are nested in one expression at [`psms_ffxi_control_v1.py:1137–1146`](../psms_ffxi_control_v1.py#L1137-L1146).
3. **Mutation can be falsely reported as rejection:** the adapter invokes a setter and then builds a snapshot, journals, and encodes a response at [`compainion_control/ffxi.py:264–282`](../compainion_control/ffxi.py#L264-L282). A later failure can obscure an already committed state change.
4. **No request-ID deduplication:** IDs are syntax-checked in [`protocol.py:58–66`](../compainion_control/protocol.py#L58-L66), but no server-side identity table prevents same-ID retries from creating new queue items.
5. **Delivery is not independent:** send errors fall into a generic `rejected` event at [`server.py:218–231`](../compainion_control/server.py#L218-L231), even if the controller outcome already exists.

The proposed first implementation uses process-lifetime, in-memory deduplication; an admission lock that serializes enqueue with shutdown; one execution record per request ID; separate delivery-attempt records; and a setter commit boundary where an accepted setter result is captured before optional reporting work. It preserves the existing five setters and read operations and adds no capabilities.

The design does not promise exactly-once physical effects across process crashes. A permanently stalled owner loop cannot safely be forcibly cancelled while retaining owner-thread-only controller access. While stalled, the request remains claimed, visible as stalled/pending, and non-retryable under that ID.

## 2. Proposed execution, delivery, and journal state diagrams

### A. Request execution lifecycle

```mermaid
stateDiagram-v2
    [*] --> received
    received --> rejected: malformed / unauthorized / unsupported
    received --> validated: schema valid
    validated --> rejected: authorization or admission failure
    validated --> authorized: same-UID authorization succeeds
    authorized --> rejected: duplicate conflict / queue full / shutdown
    authorized --> queued: indexed and admitted
    queued --> rejected: owner-loop lifecycle check fails before claim
    queued --> claimed: event loop wins atomic claim
    queued --> cancelled: timeout or shutdown wins atomic cancel
    claimed --> completed: controller outcome captured
    claimed --> indeterminate: owner execution exits and outcome cannot be known
    completed --> [*]
    rejected --> [*]
    cancelled --> [*]
    indeterminate --> [*]
```

`received`, `validated`, and `authorized` are transient states. `completed`, `rejected`, `cancelled`, and `indeterminate` are terminal. A lifecycle rejection (not-ready, leaving, quit, or same-iteration terminal-write priority) is decided after dequeue but before claim, so it is `queued → rejected`; there is no `claimed → lifecycle_rejected` transition. Once claimed, cancellation and lifecycle rejection are illegal. A watchdog must not turn a possibly live operation into terminal `indeterminate`; it records a stall observation while execution remains claimed. `indeterminate` applies when owner execution has ended or the process has otherwise lost the ability to determine whether the operation committed.

### B. Response delivery lifecycle

This state machine is per **delivery attempt**, because a completed execution can be replayed to a retrying client.

```mermaid
stateDiagram-v2
    [*] --> pending
    pending --> delivered: sendall returns
    pending --> failed: definite send error
    pending --> unknown: close / shutdown prevents certainty
    delivered --> [*]
    failed --> [*]
    unknown --> [*]
```

`delivered` means the local socket’s `sendall()` returned; it does not prove that the client application consumed the response. Delivery state never changes execution state and never triggers execution again.

### C. Journal accounting lifecycle

The journal is an event stream describing transitions in the execution and delivery records, not a replacement for those records.

```mermaid
stateDiagram-v2
    [*] --> request_received
    request_received --> request_validated
    request_received --> transport_rejected
    request_validated --> request_authorized
    request_validated --> transport_rejected
    request_authorized --> queue_inserted
    queue_inserted --> request_claimed
    queue_inserted --> lifecycle_rejected
    queue_inserted --> preclaim_cancelled
    request_claimed --> execution_completed
    request_claimed --> execution_indeterminate
    execution_completed --> response_pending
    lifecycle_rejected --> response_pending
    preclaim_cancelled --> response_pending
    response_pending --> response_delivered
    response_pending --> response_delivery_failed
    response_pending --> response_delivery_unknown
```

## 3. Transition tables with lock/thread ownership

### Execution transitions

| Source → destination | Trigger | Responsible thread | Ownership / synchronization |
|---|---|---|---|
| Start → `received` | Complete frame received | Socket worker | Connection-local; no controller access |
| `received` → `validated` | `parse_request()` succeeds | Socket worker | Protocol validation only |
| `received`/`validated` → `rejected` | Parse, peer-authentication, schema, or admission failure | Socket worker | Admission lock if the request ID is known |
| `validated` → `authorized` | Same-UID authorization succeeds | Socket worker | Dedup/admission lock for identity registration |
| `authorized` → `queued` | Dedup record created and item inserted | Socket worker | Admission lock plus request state lock for ordered accounting |
| `queued` → `rejected` | Owner-loop lifecycle precondition fails before claim | Event-loop thread | Admission lock; per-request state lock; no controller call |
| `queued` → `claimed` | Lifecycle checks pass and owner loop wins claim | Event-loop thread | Admission lock, then per-request state lock; same state lock as cancellation |
| `queued` → `cancelled` | Timeout or shutdown wins cancellation | Socket worker or shutdown caller | Per-request state lock; cannot win after claim |
| `claimed` → `completed` | Owner loop captures controller outcome | Event-loop thread | Per-request state lock; one terminal transition |
| `claimed` → `indeterminate` | Owner execution ends without a knowable commit result | Event-loop thread / process recovery accounting | Per-request state lock; never used as a timeout cancellation |
| Terminal → terminal | Duplicate completion/cancel attempt | Any caller | Rejected as an illegal transition; no second terminal event |

The present `QueuedRequest` has states `queued`, `claimed`, `cancelled`, and `complete`; its lock makes claim and cancellation mutually exclusive ([`server.py:15–44`](../compainion_control/server.py#L15-L44)). It does not represent `received`, `authorized`, `rejected`, or `indeterminate` as a complete request lifecycle.

### Delivery transitions

| Source → destination | Trigger | Responsible thread | Ownership / synchronization |
|---|---|---|---|
| Start → `pending` | Response is available for a connection | Socket worker | New delivery-attempt record |
| `pending` → `delivered` | `sendall()` returns | Socket worker | Per-delivery lock or compare-and-set |
| `pending` → `failed` | Definite send exception | Socket worker | Per-delivery lock or compare-and-set |
| `pending` → `unknown` | Shutdown/disconnect races response write | Worker/shutdown coordination | Exactly one terminal delivery transition |

### Journal transitions

Journal append is performed by the thread that owns the underlying event, but it must not change that event’s execution classification if append fails. Controller events originate on the owner loop; transport and delivery events originate on the socket worker; shutdown cancellation is recorded by the thread that wins cancellation.

The current `EventJournal.append()` validates/copies details and appends under its own lock ([`journal.py:19–34`](../compainion_control/journal.py#L19-L34)). It has no vocabulary or terminal-cardinality enforcement.

## 4. Shutdown synchronization design

### Current lock and sequence

`stop()` sets `_stop`, cancels `_active_item`, releases `_active_lock`, then drains the queue and later closes the listener and joins the worker ([`server.py:110–146`](../compainion_control/server.py#L110-L146)). `_serve()` only holds `_active_lock` around the queue insertion and active-item assignment ([`server.py:189–195`](../compainion_control/server.py#L189-L195)); it does not check `_stop` in that critical section. Consequently, queue draining and insertion do not share a boundary. The worker also clears active references under `_active_lock` in its `finally` block ([`server.py:230–235`](../compainion_control/server.py#L230-L235)).

### Proposed exact boundary

Introduce an **admission lock** and an `accepting` boolean. The lock protects `accepting`, dedup lookup/creation, queue insertion/removal, active-item registration, and the shutdown queue-cancellation boundary. Every queue operation under this lock is nonblocking: producers use `put_nowait()` and consumers/drainers use `get_nowait()`. Handle `queue.Full` and `queue.Empty` explicitly; never call blocking `put()`, `get()`, or `join()` while holding this lock.

**Worker admission critical section:**

1. Acquire admission lock.
2. If `accepting` is false, reject with a correlated lifecycle event and do not enqueue.
3. Resolve the request ID in the dedup table. Existing same-fingerprint requests are replayed or reported in progress; conflicts are rejected.
4. For a new request, reserve its dedup record, call `put_nowait(item)`, and record insertion before releasing the boundary that permits the event loop to claim it. On `queue.Full`, retain the ID’s terminal rejected dedup record and do not leave a phantom queued entry; a same-ID retry replays that rejection rather than trying execution again.
5. Release admission lock.

**Event-loop claim critical section:**

1. Acquire the admission lock.
2. If admission is closed, do not dequeue; shutdown owns draining queued work.
3. Otherwise call `get_nowait()`. If it raises `queue.Empty`, release the lock and return without work.
4. While still holding admission lock, evaluate owner-loop lifecycle predicates (`ready`, `leaving`, `controls.quit`, and terminal-input precedence). If one fails, transition the dequeued item `queued → rejected` under its request state lock, record the lifecycle outcome, and do not call the adapter.
5. If lifecycle checks pass, call `item.claim()` under the request state lock while still holding admission lock. Then release admission lock before adapter/controller execution.

This prevents the event loop from dequeuing an item just before shutdown and then claiming it after shutdown’s drain. Lifecycle checks are explicitly before claim, so they cannot produce a claimed request that is later called a lifecycle rejection.

**Shutdown critical section:**

1. Acquire admission lock.
2. Set `accepting = false`.
3. Repeatedly call `get_nowait()` until `queue.Empty`. For each returned item call `cancel_if_queued()` under its request state lock. If cancellation wins, record `queued → cancelled`; an item already claimed cannot be in the queue under the prescribed event-loop critical section.
4. Capture active connection/listener references; do not wait or perform blocking I/O while holding the lock.
5. Release admission lock.
6. Close captured sockets, then join the transport worker outside every lock.

This creates the required race outcome: enqueue wins first and the item is subsequently either claimed or cancelled; shutdown wins first and enqueue is rejected. No request is inserted after the cancellation boundary.

**Lock order:** worker admission, event-loop dequeue/claim, and shutdown acquire locks in the same order: admission lock, then request state lock, then (only for short in-memory appends) journal lock. No path holding a request state or journal lock may acquire admission lock. Queue operations are strictly `put_nowait()`/`get_nowait()` under the admission lock. Do not perform socket I/O, wait for an event, or join threads while holding admission lock. If journaling later becomes slow or durable, use a reservation/commit mechanism rather than weakening event order.

### Disconnect before claim

The first implementation does **not** cancel a queued request merely because its client disconnects. The server does not monitor the client read side after receiving the complete request; while it waits for the event-loop item, it waits on `item.done` and `_stop` rather than polling for peer closure ([`server.py:202–221`](../compainion_control/server.py#L202-L221)). Therefore it cannot reliably distinguish an early disconnect from an idle client without adding a read-monitor mechanism. Under this plan, once authorized and queued, the operation proceeds unless queue timeout or shutdown wins cancellation. A later response write records delivery failed/unknown. This policy prevents an unobserved disconnect from silently changing execution. If cancellation-on-disconnect is desired later, it requires an explicit monitor (e.g. a dedicated connection reader or selector observing EOF) and a race test against `claim()`; it is not part of this remediation.

The current `stop()` already avoids holding `_active_lock` across `join()` ([`server.py:137–145`](../compainion_control/server.py#L137-L145)); retain that property.

## 5. Claimed-request failure and indeterminate-outcome policy

### `Exception` during adapter execution

Classify based on commit knowledge. A failure before setter invocation/commit can be recorded as a completed controller rejection or pre-commit execution failure. A failure after a known setter commit must preserve the accepted outcome. Do not treat every exception as `internal_controller_error` rejection, as the current catch does ([`psms_ffxi_control_v1.py:1137–1146`](../psms_ffxi_control_v1.py#L1137-L1146)).

### `BaseException` during execution

Use an owner-loop `try`/`except`/`finally` boundary. Before re-raising a fatal `BaseException`, first construct/capture an immutable outcome and call the request completion transition from that captured outcome. If commit status is known, capture the completed accepted/rejected result; if the fatal exception interrupted work before status can be known, capture `indeterminate`. Then call `item.complete(captured_outcome)` (or equivalent atomic terminal-record completion), attempt best-effort journal accounting, and only after completion re-raise the original fatal exception. Never re-raise first and leave a claimed request without completion. The completion operation must not depend on response encoding or socket I/O.

### Response construction fails after setter mutation

The setter’s accepted return is the local mutation commit point. Capture a minimal outcome immediately after that return, before full snapshot, journal detail generation, or JSON encoding. Failures after this capture affect reporting/delivery only; they cannot change execution to rejected. If a setter might mutate and then raise before returning, that operation’s outcome is indeterminate unless the setter contract is strengthened to make its result/commit explicit.

### Event-loop stall or indefinitely stalled operation

A watchdog may compare the last owner-loop heartbeat with a threshold and append `event_loop_stall_observed`. It must not take controller ownership, cancel the request, or mutate its execution state. While the owner loop might resume and act, keep the execution state claimed/stalled and prevent all retries from executing. Client-facing status can say `in_progress` or `outcome_pending`; delivery may independently become unknown.

There is no safe bounded cancellation of arbitrary owner-thread work without a cooperative cancellation point and proof that no later mutation can happen. If the event loop permanently stalls, the request can remain unresolved for the lifetime of that process. That is preferable to false cancellation or duplicate execution.

### Shutdown while claimed/executing

Transport shutdown closes the client and stops accepting requests; it does not cancel owner-thread work. If that work returns, record completion even though delivery is unknown. If the owner loop exits with unresolved commit status, record indeterminate. This retains the intent already documented by `stop()` at [`server.py:110–115`](../compainion_control/server.py#L110-L115), while making the terminal accounting explicit.

Indeterminate outcomes are surfaced on same-ID retry as the original indeterminate outcome. They are not retried and are not relabeled cancelled.

## 6. Request-ID and deduplication policy

Use **process-lifetime in-memory deduplication** for the initial remediation. It matches the requested scope and avoids introducing durable storage and crash-recovery semantics.

| Case | Required behavior |
|---|---|
| Identity scope | One server-process namespace shared by all same-UID clients; key by request ID. |
| Fingerprint | Canonical operation plus canonical JSON arguments. |
| Same ID, same fingerprint, queued | Return `already_in_progress`; do not insert another queue item. |
| Same ID, same fingerprint, claimed | Return `already_in_progress`; do not execute again. |
| Same ID, same fingerprint, completed/rejected/cancelled | Replay cached execution outcome using a new delivery attempt. |
| Same ID, same fingerprint, indeterminate | Replay indeterminate; never re-execute. |
| Same ID, different fingerprint | Reject `request_id_conflict`; retain original record and outcome. |
| Retry after successful execution and lost response | Replay stored result; controller call count remains one. |
| Capacity | Fixed maximum; never evict records during process lifetime. After capacity is reached, reject new unique IDs with `dedup_capacity_exhausted`; still resolve existing IDs first. |
| Expiration | No TTL expiry in this phase. Eviction would permit the same ID to execute again. |
| Process restart | Table is lost. Cross-restart exactly-once is not promised; an unacknowledged old request must be treated as potentially indeterminate and not blindly resubmitted. |

The protocol currently validates only request-ID format ([`protocol.py:58–66`](../compainion_control/protocol.py#L58-L66)). The server currently creates a new `QueuedRequest` for each parsed frame ([`server.py:183–195`](../compainion_control/server.py#L183-L195)). Add the dedup lookup before queue insertion and preserve terminal records for the process lifetime.

### Response envelope and correlation

Every response attempt uses one envelope shape:

```json
{
  "protocol": "compainion-control",
  "version": 1,
  "request_id": "client-id",
  "operation": "set_follow",
  "ingress_id": "server-unique-frame-id",
  "delivery_attempt_id": "server-unique-delivery-id",
  "execution": {"state": "queued", "outcome": null, "result": null},
  "duplicate": "in_progress",
  "reason": "already_in_progress"
}
```

`ingress_id` is generated for each parsed frame and correlates a response to the specific submission, including ID conflicts where two incoming payloads share a `request_id`. `delivery_attempt_id` identifies each independent send/replay. `request_id` correlates to the process-lifetime execution record. Do not use `request_id` alone to distinguish a conflicting incoming frame from the original.

- **Identical duplicate, original queued/claimed:** send `duplicate: "in_progress"`, `reason: "already_in_progress"`, and the original execution state. Do not enqueue or execute again.
- **Identical duplicate, original terminal:** send `duplicate: "replayed"` and copy the cached execution state/outcome/result exactly; use the new ingress and delivery IDs. Do not call the controller.
- **Same ID, different operation/arguments:** send `duplicate: "conflict"`, `execution.state: "rejected"`, `reason: "request_id_conflict"`, and `original_operation` where known. This is a rejection of the conflicting ingress attempt, not a new execution record and not a transition of the original request. Correlate to the conflicting frame with `ingress_id`; do not expose or echo original arguments and do not alter the original record.

`execution.state` is authoritative for execution status. Delivery status is journal/server-side metadata and is not inferred from the response envelope, because a response cannot report its own final send result.

## 7. Mutation/commit boundary

### Current setter behavior

The five setters can mutate more than one field:

- `Controls.set_follow()` clears preparation/hold fields, changes `follow`, and resets the trail ([`psms_ffxi_control_v1.py:351–368`](../psms_ffxi_control_v1.py#L351-L368)).
- `set_party_accept()` changes `accept` after precondition checks ([lines 370–382](../psms_ffxi_control_v1.py#L370-L382)).
- `set_autoheal(False)` calls `disable_auto()`; enabling changes `autoheal`, `watch_vitals`, `low_mp`, and `cure_wait_reason` ([lines 384–404](../psms_ffxi_control_v1.py#L384-L404)).
- `set_autorest()` changes `autorest`, `quiet_since`, and possibly `watch_vitals` ([lines 406–425](../psms_ffxi_control_v1.py#L406-L425)).
- `set_raise_accept()` changes `autoraise` ([lines 427–433](../psms_ffxi_control_v1.py#L427-L433)).

`FFXIAdapter.execute()` calls the setter, then obtains a mode snapshot, journals, and encodes the response ([`ffxi.py:264–282`](../compainion_control/ffxi.py#L264-L282)). Therefore a snapshot/journal/encoding exception after an accepted setter can currently escape after mutation.

### Proposed boundary

1. **Validation/preconditions:** protocol validates shape; controller setter remains authoritative for live prerequisites. No mutation occurs in this stage.
2. **Mutation/commit:** a setter’s `accepted=True` return marks the local mutation committed. A rejected setter is pre-commit. If setter semantics cannot establish this, strengthen the setter result contract before relying on it.
3. **Outcome capture:** immediately save a minimal immutable result: request ID, operation, requested boolean, accepted/rejected, reason, and the directly known resulting mode. This capture must not depend on a full snapshot.
4. **Outcome recording:** save the result in the in-memory execution/dedup record before best-effort enrichment. Journal failure raises an audit-health condition but cannot rewrite committed success as rejection.
5. **Response construction:** build a response from the captured result. Snapshot enrichment is optional and separately represented. Encoding failure cannot trigger controller execution again.
6. **Delivery:** the socket worker handles an independent delivery attempt and outcome.

Boolean mode setters are generally close to idempotent, but repeated `set_autoheal(False)` calls invoke `disable_auto()` each time ([`psms_ffxi_control_v1.py:389–391`](../psms_ffxi_control_v1.py#L389-L391)); this should be checked for side effects before claiming strict no-op idempotence. Future actions such as Cure, emotes, or packet-producing commands must be treated as non-idempotent unless they have action-level idempotency and correlation.

The in-memory journal cannot guarantee survival of process crash or `MemoryError`. The design can guarantee that an ordinary post-commit reporting exception does not produce a false rejection while the process remains alive; it cannot make the mutation and in-memory audit record crash-atomic.

## 8. Journal event schema

### Common fields

Each event should include:

- `cursor`, UTC timestamp, and monotonic timestamp
- `event_type`
- `request_id` and `operation` when known
- `execution_attempt` (one per deduplicated request)
- `delivery_attempt_id` for delivery events
- `connection_id` where helpful
- structured, JSON-compatible `details`; no credentials, tokens, or raw packet data

### Event vocabulary

| Event | Meaning / owner |
|---|---|
| `request_received` | Complete frame received; transport worker; ID may be unavailable. |
| `request_validated` | Protocol validation succeeded; transport worker. |
| `request_authorized` | Peer UID authorization succeeded; transport worker. |
| `transport_rejected` | Authentication, parse, protocol, overload, or admission failure; never a controller rejection. |
| `queue_inserted` | Request became visible to the event loop; transport worker under admission boundary. |
| `request_claimed` | Event loop won claim. |
| `preclaim_cancelled` | Timeout or shutdown won before claim. |
| `lifecycle_rejected` | Not-ready, shutdown, or terminal-priority rule rejected work without calling the adapter. |
| `controller_rejected` | Controller setter rejected the request before commit. |
| `execution_completed` | One final controller outcome was captured, including accepted or rejected sub-outcome. |
| `execution_indeterminate` | Claimed outcome cannot be known after owner execution/process loss. |
| `event_loop_stall_observed` | Watchdog observation only; does not terminate execution. |
| `response_pending` | A delivery attempt began. |
| `response_delivered` | `sendall()` returned locally. |
| `response_delivery_failed` | Definite send failure. |
| `response_delivery_unknown` | Disconnect/shutdown makes delivery unknowable. |
| `audit_recording_failed` | Best-effort diagnostic if an append failure can itself be recorded; otherwise increment a separate in-memory audit-failure counter because the journal cannot guarantee recording its own failure. Execution outcome remains separate. |

### Cardinality and reconstruction

For each admitted request, the **execution record** must have exactly one terminal outcome once it resolves: completed (including controller rejection), lifecycle-rejected, preclaim-cancelled, or indeterminate. The execution record’s atomic transition is authoritative and must not depend on journal success. The journal should append one corresponding execution-terminal event, but that append is best effort: an append exception can leave the journal without the terminal event even though the execution record is terminal. In that case, increment an out-of-band in-memory audit-failure counter/health flag and preserve the execution record; do not claim the missing event was recorded. Each response attempt similarly has one delivery-record terminal state, while its journal event is best effort. Ring truncation and journal append failure are distinct loss modes.

Current journal storage is a bounded deque of 512 events; `read()` reports `truncated` and cursors ([`journal.py:11–48`](../compainion_control/journal.py#L11-L48)). After truncation, clients can detect missing earlier events but cannot reconstruct them. After process restart, the in-memory journal and dedup table are gone. Durable audit and cross-restart replay require a separate design.

## 9. Complete test matrix

Use offline fake adapters/controllers, barriers/events, a fake response sender, and bounded waits. Never start `visit()` or a game connection. Existing lifecycle tests are in [`tests/control/test_control_interface.py:482–645`](../tests/control/test_control_interface.py#L482-L645); the rows below identify additions or stronger replacements.

| Test case | Expected assertion |
|---|---|
| Valid request lifecycle | Correlated transition order; exactly one execution-record terminal outcome. Journal terminal-event append is tested separately as best effort. |
| Malformed frame / unauthorized peer | `transport_rejected`; no queue item and no controller call. |
| Queue full | Correlated overload response/event; no execution. |
| Shutdown lock wins enqueue race | Rejected before insertion; queue unchanged. |
| Enqueue lock wins shutdown race | Request is visible and then claimed or cancelled; never stranded. |
| Repeated shutdown/enqueue race | Every request accounted; no post-boundary queue insertion. |
| Shutdown drains queued requests | Each queued request cancelled once; no executable cancelled item remains. |
| Cancellation races claim | Exactly one transition wins; cancelled request cannot execute. |
| Claim wins race | Cancellation fails; operation completes or becomes indeterminate, never cancelled. |
| Ordinary exception before commit | One completed rejection/pre-commit failure; no state mutation. |
| Ordinary exception after commit | Committed acceptance retained; no false rejection. |
| `BaseException` before commit | Claimed request gets the defined terminal classification; fatal exception is re-raised. |
| `BaseException` after commit | Captured commit remains accepted; otherwise indeterminate, never ordinary rejection. |
| Event-loop stall | Watchdog records stall; request remains claimed; no cancellation or second execution. |
| Event loop resumes after stall | Original request completes once. |
| Duplicate same ID while queued | One queue item; duplicate reports in progress. |
| Duplicate same ID while claimed | One controller invocation; duplicate reports in progress. |
| Duplicate same ID after completion | Cached execution result replayed with new delivery attempt; no second call. |
| Same ID, different arguments/operation | `request_id_conflict`; original result unchanged. |
| Retry after response loss | Replay cached outcome; setter call count remains one. |
| Retry after indeterminate | Indeterminate replay; no new queue item. |
| Response send failure | Correlated delivery failure/unknown; execution outcome unchanged. |
| Setter mutation then snapshot failure | Accepted committed result retained. |
| Setter mutation then journal failure | Dedup record retains commit; audit fault separate; no false rejection. |
| Not-ready / shutdown / terminal precedence | `lifecycle_rejected`; no `controller_rejected`; controller not called. |
| Disconnect before claim | Queued operation still executes under the selected policy; response delivery later records failure/unknown. Assert no implicit disconnect cancellation. |
| Disconnect after claim | Controller work proceeds once; delivery separately failed/unknown. |
| Disconnect after completion | Execution stays completed; retry replays. |
| Dedup capacity reached | New ID fails closed; existing IDs still replay or conflict. |
| Journal truncation | Cursor identifies truncation; retained sequence remains coherent. |
| Execution-record terminal cardinality | Exactly one terminal state per resolved admitted request, independent of journal behavior. |
| Journal append failure | Inject terminal-event append failure; execution record remains terminal and audit-failure health indicator increments, with no false claim that a journal event exists. |
| Delivery-record terminal cardinality | Exactly one delivery terminal state per attempt; journal event is best effort. |

## 10. Ordered implementation plan

| Stage | Files | Behavior and invariant | Tests | Dependency / risk |
|---|---|---|---|---|
| 1. Explicit records and vocabulary | `server.py`, `journal.py`, tests | Separate execution and delivery records; reject illegal transitions; define one execution-record terminal outcome and best-effort journal event. | State transition table, illegal transition, record cardinality, and journal append failure tests. | Foundation. Risk: event-name changes; no source compatibility contract is currently documented. |
| 2. Admission/shutdown gate | `server.py`, tests | One admission lock serializes dedup reservation, insertion, and shutdown drain boundary. | Deterministic enqueue/shutdown race; no-stranded-item tests. | Stage 1. Risk: deadlock; enforce lock order and no I/O/join while locked. |
| 3. Process-lifetime dedup | `server.py`, optionally a pure fingerprint helper in `protocol.py`, tests | Same ID never inserts a second executable request; store result or in-progress state. | Duplicate queued/claimed/completed/indeterminate, conflict, retry-after-loss, capacity. | Stage 1 records; coordinate admission with stage 2. Risk: memory use; fixed capacity and fail-closed new IDs. |
| 4. Owner-loop completion and lifecycle attribution | `psms_ffxi_control_v1.py`, `server.py`, tests | Every claimed path resolves completed/indeterminate; lifecycle rejects are not controller rejects; fatal `BaseException` is accounted then re-raised. | Exception, BaseException, stall and resume, logout/not-ready precedence. | Stage 1. Risk: fatal exceptions must not be swallowed. |
| 5. Setter commit boundary | `ffxi.py`, possibly successor setter result contract, tests | Accepted setter return captures minimal committed result before snapshot/reporting; later failures cannot become false rejection. | Setter mutation then snapshot/journal/encoding failure. | Stage 4. Risk: clarify whether each setter’s return reliably identifies commit. |
| 6. Independent delivery tracking | `server.py`, `protocol.py` if response metadata changes, tests | Each response attempt has its own outcome; delivery failure does not change execution or retry it. | Send failure, disconnect, shutdown race, replay. | Stages 1, 3, 5. Risk: `sendall()` is only local delivery evidence. |
| 7. Complete offline race suite | `tests/control/test_control_interface.py` | Exercise all transitions and interactions with controlled synchronization. | Full matrix in Section 9. | All prior stages. Risk: avoid sleep-driven nondeterminism; use events/barriers. |

Each stage should be reviewed before the next. No historical script changes are required. Keep the approved successor `psms_ffxi_control_v1.py` as the only controller integration target.

## 11. Remaining limitations and guarantees that cannot be made

Within one server process, the design can guarantee:

- A process-lifetime request ID executes at most once.
- A request cancelled before claim never executes.
- A claimed request is not labelled cancelled.
- Same-ID retry does not execute the controller again.
- Delivery failure cannot rewrite execution outcome or cause re-execution.
- Once a setter’s accepted result is captured, later reporting failure cannot become a false rejection.
- Every resolved admitted request has exactly one terminal execution-record outcome and each response attempt has exactly one terminal delivery-record outcome. Journal event recording remains best effort and can fail independently.

It cannot guarantee crash-safe exactly-once physical effects. A process may crash after mutating controller state but before persisting or communicating the outcome. Current state and event journal are in memory, and the state mutation is not transactional with durable storage. On restart, a prior request can only be considered potentially indeterminate; process-lifetime dedup cannot protect a retry against the new process.

A permanently stalled owner loop cannot be safely killed or preempted while preserving single-thread controller ownership. A watchdog can record suspected stall and prevent retries, but the request can remain claimed until the process exits or the loop resumes. Therefore a bounded terminal lifecycle cannot be guaranteed for a permanently stalled event loop; no false cancellation and no blind retry remain the governing rules. Persistent audit, restart recovery, and safe cooperative cancellation would require separate designs.

## 12. Safety confirmation

This remediation plan is based on inspection of the scoped repository files. **This Markdown plan is the only file changed for this review revision. No source or test files were modified; no tests were run; no commit or push was performed. No companion process, live Hawtsforyou process, terminal, socket, or FFXI server was contacted.**
