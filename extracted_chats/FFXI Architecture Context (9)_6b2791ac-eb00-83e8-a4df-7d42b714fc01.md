# FFXI Architecture Context (9)

- Conversation ID: `6b2791ac-eb00-83e8-a4df-7d42b714fc01`
- Exported: 2026-12-20T21:27:52.035Z
- Scope: human-visible user/assistant messages on the active conversation branch
- Raw source: matching .raw.json archive containing the complete ChatGPT conversation endpoint response

---

## Assistant

Give Codex this instruction:

```text
Push the revised Phase 2 remediation plan for remote review.

1. Inspect current Git status, branch, and upstream.
2. Confirm the only intended change is:
   docs/control-contract-phase-2-remediation-plan.md
3. Do not discard, reset, stash, or overwrite any work.
4. Commit only that documentation file.
5. Push the commit to the existing branch:
   review/control-contract-phase-2
6. Do not merge into main or push main.
7. Do not include unrelated staged, unstaged, or untracked files.
8. Verify the remote branch points to the new commit.

Do not modify the plan or implementation during this operation.
Do not run tests.
Do not contact, inspect, or interact with any live companion or game process.

Report:
- Commit SHA
- Branch
- Files committed
- Push result
- Remote verification result
```

Once Codex reports success, send me the commit SHA. I’ll review the updated plan directly from GitHub.

## User

- **Commit SHA:** `a2c215c3efd4ad36b0a958d24f26a6c3d4e812b0`
- **Branch:** `review/control-contract-phase-2`
- **File committed:** `docs/control-contract-phase-2-remediation-plan.md`
- **Push result:** Succeeded.
- **Remote verification:** `origin/review/control-contract-phase-2` points to the same SHA. Untracked files remain untouched and uncommitted.

## Assistant

I fetched and reviewed the revised document from `review/control-contract-phase-2`.

<row align="center" gap={2}>
  <badge color="success">Remote verified</badge>
  <text color="secondary" size="xs">Commit `a2c215c3efd4ad36b0a958d24f26a6c3d4e812b0`</text>
</row>

The revision addresses the major lifecycle problems from Phase 1. The admission/shutdown boundary is substantially clearer, claimed work is no longer casually cancelled, execution and delivery outcomes are separated, and the setter commit boundary is explicitly defined.

**My assessment: conditionally acceptable, but not implementation-ready yet.** I found five points to resolve.

## Required corrections

1. **Deduplication capacity — specify an actual limit.**

   The policy says fixed maximum, no eviction, and fail closed. That is the right approach. But it never defines the maximum. Specify a concrete initial capacity and make it configurable only within a bounded range. Also define what happens if the process reaches capacity while requests are still active.

2. **Protocol compatibility — explicitly decide the versioning policy.**

   The proposed response envelope adds `ingress_id`, `delivery_attempt_id`, `execution`, and `duplicate` to protocol version 1. That is a meaningful response-contract change. The plan needs to state whether:
   - existing v1 clients are guaranteed compatibility;
   - the protocol version is incremented; or
   - request and response versions are independently negotiated.

   Do not assume adding fields is backward-compatible without establishing how existing clients parse responses.

3. **Journal failure visibility — define an observable interface.**

   An out-of-band audit-failure counter and health flag are mentioned, but not where they live or how an authorized client or operator can inspect them. Define the owning component, counter semantics, and read path. The failure must remain visible even when the journal cannot record the failure itself.

4. **Heartbeat — define its owner and timing.**

   The plan says to compare the last owner-loop heartbeat against a threshold, but does not specify:
   - which exact event-loop location updates it;
   - whether it updates on every iteration or only successful iterations;
   - how the threshold relates to the nominal 250 ms loop interval;
   - how a stalled request is distinguished from a stalled loop.

   The watchdog must remain diagnostic. It must never change execution state or authorize retry.

5. **Conflicting request IDs — separate ingress rejection from execution state.**

   The conflict response currently uses `execution.state: "rejected"` even though the original request's execution record remains unchanged and no new execution record is created. That makes the response ambiguous.

   I recommend separate fields for the incoming submission's disposition and the original request's execution state. A conflicting ingress should not appear to create a second execution outcome for the same request ID.

## Two additional corrections

- **Admission journal failure:** Section 4 says queue insertion and insertion journaling happen inside the admission boundary. It should explicitly guarantee that a journal append exception cannot interrupt admission halfway through, strand a dedup reservation, or leave a queue item without a coherent execution record. Journal writes must be best-effort at this boundary too.
- **Safety confirmation:** Section 12 says no commit or push was performed. That is now factually stale: this revision was committed and pushed. Update the statement to describe the inspection and implementation status without contradicting the Git history.

## What I would preserve

These are sound design decisions and should not be weakened:

- Nonblocking queue operations under the admission lock.
- Consistent lock order: admission → request state → journal.
- Lifecycle checks before claim.
- No cancellation merely because a client disconnects.
- No forced cancellation of claimed owner-thread work.
- Same-ID retries never cause a second execution.
- A committed setter result cannot become a false rejection due to later reporting failure.
- Journal accounting is best-effort; execution records remain authoritative.
- Fatal exceptions are accounted for before being re-raised.

## Next Codex command

This remains a documentation-only review. Give Codex the following:

```text
Revise docs/control-contract-phase-2-remediation-plan.md to resolve the remaining design-review findings.

1. Specify a concrete initial deduplication capacity, bounded configuration policy, and fail-closed behavior at capacity.
2. Explicitly define protocol compatibility and versioning for the expanded response envelope. Do not assume v1 compatibility without establishing it.
3. Define where audit-health state lives, how append failures increment it, and how authorized operators/clients can inspect it.
4. Define the event-loop heartbeat source, update location, cadence, and stall threshold. Keep watchdog behavior diagnostic only.
5. Separate conflicting-ingress disposition from the original request's execution state in the response contract.
6. Ensure journal append failure during admission cannot leave partially registered dedup state, an incoherent queue entry, or a stranded request.
7. Correct Section 12's statement that no commit or push was performed, since this revision has been committed and pushed.

Preserve the existing architecture and all safety constraints.

Do not modify source or test files.
Do not run tests.
Do not implement any remediation.
Do not merge into main.
Do not contact, inspect, or interact with any live companion, terminal, socket, or FFXI server.

After editing, report the exact sections changed and any remaining unresolved design decisions. Leave the revision uncommitted for review.
```

**I would not authorize implementation yet.** Once those points are settled, we can perform the final Phase 2 review and then authorize the implementation stages individually.

## User

Updated only docs/control-contract-phase-2-remediation-plan.md. `git diff --check` is clean. The revision remains **uncommitted and unpushed**; no tests were run, and no source or test files were modified.



Sections changed:

- **§4:** Added the 4,096-entry dedup default and admission-failure consistency rules; defined process-local audit-health state and its same-UID `status` visibility; specified the event-loop heartbeat source, update point, observation cadence, and diagnostic-only 10-second stall threshold.
- **§6:** Defined the configurable dedup bounds and fail-closed capacity behavior; explicitly made the expanded response a breaking protocol v2 change; separated ingress disposition from the original execution record in duplicate and conflict responses.
- **§9:** Added tests for capacity bounds, protocol compatibility, audit-health visibility, heartbeat behavior, and journal failure during admission.
- **§10:** Updated the implementation stages to include the v2 envelope, audit health, capacity policy, and heartbeat.
- **§12:** Corrected the commit/push statement to say the prior revision was pushed and this revision remains uncommitted and unpushed.

Remaining review decisions are operational: when v1 clients must migrate to v2, and whether disconnect-triggered cancellation should ever be added. The plan explicitly excludes that cancellation for now.

## Assistant

The revision summary addresses all seven outstanding findings. The design is converging, and I agree with the direction of the changes.

Two distinctions matter before final approval:

- **Protocol v2 migration:** This is an operational deployment decision, not a reason to retain an ambiguous v1 contract. The design should establish v2 as the required contract for the revised server and document that existing v1 clients must migrate before using it.
- **Disconnect-triggered cancellation:** Keep it excluded. It is a separate future capability requiring connection monitoring and another race analysis, not a blocker for this remediation.

I want to verify the actual wording of the revised sections before approving the plan. In particular, the 4,096-entry limit, admission failure atomicity, audit-health visibility, and heartbeat semantics need to be precise.

**Next Codex command:**

```bash
git diff -- docs/control-contract-phase-2-remediation-plan.md
```

Have Codex provide the complete diff without committing or pushing anything.

Send me that diff. I'll perform the final design review against the original findings and the revised requirements. No implementation authorization yet.

## User

Updated only docs/control-contract-phase-2-remediation-plan.md. `git diff --check` is clean. The revision remains **uncommitted and unpushed**; no tests were run, and no source or test files were modified.



Sections changed:

- **§4:** Added the 4,096-entry dedup default and admission-failure consistency rules; defined process-local audit-health state and its same-UID `status` visibility; specified the event-loop heartbeat source, update point, observation cadence, and diagnostic-only 10-second stall threshold.
- **§6:** Defined the configurable dedup bounds and fail-closed capacity behavior; explicitly made the expanded response a breaking protocol v2 change; separated ingress disposition from the original execution record in duplicate and conflict responses.
- **§9:** Added tests for capacity bounds, protocol compatibility, audit-health visibility, heartbeat behavior, and journal failure during admission.
- **§10:** Updated the implementation stages to include the v2 envelope, audit health, capacity policy, and heartbeat.
- **§12:** Corrected the commit/push statement to say the prior revision was pushed and this revision remains uncommitted and unpushed.

Remaining review decisions are operational: when v1 clients must migrate to v2, and whether disconnect-triggered cancellation should ever be added. The plan explicitly excludes that cancellation for now.

## Assistant

This is the same change summary, not the actual diff. It tells me what Codex changed, but not whether the revised contract is internally consistent.

The revision remains uncommitted and unpushed, which is correct.

Run this in Codex:

```bash
git diff --no-ext-diff --unified=5 -- docs/control-contract-phase-2-remediation-plan.md
```

Have Codex return the complete output, without truncating it or making further edits.

I specifically need to inspect:
- Whether admission remains consistent if journal recording fails.
- Whether dedup capacity and configuration bounds are unambiguous.
- Whether protocol v2 cleanly separates ingress disposition from execution state.
- Whether the heartbeat can distinguish a slow operation from a stalled event loop.
- Whether audit-health state remains inspectable when the journal itself fails.

I won't approve implementation based on a change summary alone.

## User

Executed the requested `git diff --no-ext-diff --unified=5 -- docs/control-contract-phase-2-remediation-plan.md` command.

## Assistant

Paste the command's complete output here. I don't have access to Codex's terminal output unless you provide it in the conversation.

Keep the revision uncommitted and unpushed. I'll review the actual diff before making the Phase 2 approval decision.

## User

**diff --git a/docs/control-contract-phase-2-remediation-plan.md b/docs/control-contract-phase-2-remediation-plan.md** \
**index dba753b..87d8fe7 100644** \
**--- a/docs/control-contract-phase-2-remediation-plan.md** \
**+++ b/docs/control-contract-phase-2-remediation-plan.md** \
@@ -133,11 +133,11 @@ Introduce an \*\*admission lock\*\* and an \`accepting\` boolean. The lock protects \`a \
&#x20;\*\*Worker admission critical section:\*\* \
&#x20; \
&#x20;1\. Acquire admission lock. \
&#x20;2\. If \`accepting\` is false, reject with a correlated lifecycle event and do not enqueue. \
&#x20;3\. Resolve the request ID in the dedup table. Existing same-fingerprint requests are replayed or reported in progre\
ss; conflicts are rejected. \
-4. For a new request, reserve its dedup record, call \`put_nowait(item)\`, and record insertion before releasing the \
boundary that permits the event loop to claim it. On \`queue.Full\`, retain the ID’s terminal rejected dedup record an\
d do not leave a phantom queued entry; a same-ID retry replays that rejection rather than trying execution again. \
+4. For a new request, allocate the execution record and item before insertion. Under the lock, reserve the ID as \`a\
dmitting\`, then call \`put_nowait(item)\`. If \`queue.Full\` occurs, change the reservation to terminal rejected (\`reque\
st_queue_full\`) and retain it; no item was inserted. If insertion succeeds, set the dedup record and item to \`queued\
\` before the event loop can acquire the lock. Then append \`queue_inserted\` through a best-effort wrapper. Ordinary j\
ournal exceptions increment audit health and are contained; they cannot undo insertion or escape while leaving the r\
ecord \`admitting\`. A fatal \`BaseException\` must run a \`finally\` path that leaves the record/item coherently queued b\
efore propagation; the owner loop may still claim and finish the request, while delivery may be lost. A same-ID retr\
y replays the recorded queue-full rejection rather than trying execution again. \
&#x20;5\. Release admission lock. \
&#x20; \
&#x20;\*\*Event-loop claim critical section:\*\* \
&#x20; \
&#x20;1\. Acquire the admission lock. \
@@ -157,18 +157,32 @@ This prevents the event loop from dequeuing an item just before shutdown and the \
&#x20;5\. Release admission lock. \
&#x20;6\. Close captured sockets, then join the transport worker outside every lock. \
&#x20; \
&#x20;This creates the required race outcome: enqueue wins first and the item is subsequently either claimed or cancelled\
; shutdown wins first and enqueue is rejected. No request is inserted after the cancellation boundary. \
&#x20; \
-\*\*Lock order:\*\* worker admission, event-loop dequeue/claim, and shutdown acquire locks in the same order: admission\
&#x20;lock, then request state lock, then (only for short in-memory appends) journal lock. No path holding a request stat\
e or journal lock may acquire admission lock. Queue operations are strictly \`put_nowait()\`/\`get_nowait()\` under the \
admission lock. Do not perform socket I/O, wait for an event, or join threads while holding admission lock. If journ\
aling later becomes slow or durable, use a reservation/commit mechanism rather than weakening event order. \
+\*\*Lock order:\*\* worker admission, event-loop dequeue/claim, and shutdown acquire locks in the same order: admission\
&#x20;lock → request state lock (when needed) → journal lock (for short in-memory append) → audit-health lock only on app\
end failure. No path holding request-state, journal, or audit-health lock may acquire admission lock. Queue operatio\
ns are strictly \`put_nowait()\`/\`get_nowait()\` under admission lock. Do not perform socket I/O, wait for an event, or\
&#x20;join threads while holding admission lock. If journaling later becomes slow or durable, use a reservation/commit me\
chanism rather than weakening event order. \
\+ \
+Admission consistency rule: queue insertion and the dedup record’s transition to \`queued\` are committed while the e\
vent loop and shutdown are excluded by admission lock. A journal append is observational only. Its failure never rol\
ls back the queue or leaves a dedup entry in \`admitting\`; normal exceptions are recorded in audit health and swallow\
ed by the append wrapper. A fatal exception propagates only after a \`finally\` block has left the request either term\
inally rejected (if not inserted) or coherently queued (if inserted). The latter remains executable by the owner loo\
p; if the transport worker then terminates, delivery is unknown, not execution-stranded. \
&#x20; \
&#x20;\### Disconnect before claim \
&#x20; \
&#x20;The first implementation does \*\*not\*\* cancel a queued request merely because its client disconnects. The server doe\
s not monitor the client read side after receiving the complete request; while it waits for the event-loop item, it \
waits on \`item.done\` and \`\_stop\` rather than polling for peer closure ([\`server.py:202–221\`]\(../compainion_control/s\
erver.py#L202-L221)). Therefore it cannot reliably distinguish an early disconnect from an idle client without addin\
g a read-monitor mechanism. Under this plan, once authorized and queued, the operation proceeds unless queue timeout\
:\
&#x20;\

## Assistant

The visible portion improves the admission design, particularly by making journal failure observational rather than transactional. The queue insertion and dedup record are now explicitly treated as one admission commit protected from event-loop and shutdown races.

There is, however, one important edge case still to resolve.

**The fatal-exception recovery guarantee is not yet proven.** A `BaseException` could occur after `put_nowait(item)` has inserted the item but before the worker records that insertion succeeded in its local state. The `finally` path could then classify the request as rejected even though it remains in the queue. That would create an executable item whose dedup record says terminal rejected.

The plan needs a precise reconciliation mechanism for that interruption window—not merely a statement that `finally` will leave the state coherent. This is especially important because the design explicitly promises accounting before fatal exceptions propagate.

Please paste the remainder of the diff. The excerpt ends partway through §4, so I cannot yet assess the protocol v2 envelope, dedup bounds, audit-health interface, heartbeat, or final test and implementation stages.

I'll review the remaining sections and then give you one consolidated list of required corrections—or final Phase 2 approval if the contract holds. Keep it uncommitted and unpushed.

## User

ya, I can't do that. it only displays what it displays buddy

## Assistant

That's fine. We can work around the output limit. No need to fight the terminal.

Have Codex run these **one at a time**, and paste each result.

**1. Deduplication and protocol contract (§6)**

```bash
sed -n '260,390p' docs/control-contract-phase-2-remediation-plan.md
```

**2. Audit health and heartbeat (§4)**

```bash
grep -n -A45 -B8 -E 'audit.health|heartbeat|stall threshold|4,096|4096' docs/control-contract-phase-2-remediation-plan.md
```

**3. Tests and implementation stages (§9–10)**

```bash
sed -n '430,570p' docs/control-contract-phase-2-remediation-plan.md
```

If a command produces more output than the terminal displays, split its line range in half.

One correction to my earlier review: the admission `BaseException` concern needs to be resolved explicitly, but we should not assume it is a defect until we see the complete proposed recovery logic.

We'll keep the document uncommitted and unpushed until the review is finished.

## User

\### Current setter behavior\
\
The five setters can mutate more than one field:\
\
\- \`Controls.set_follow()\` clears preparation/hold fields, changes \`follow\`, and resets the trail ([\`psms_ffxi_control_v1.py:351–368\`]\(../psms_ffxi_control_v1.py#L351-L368)).\
\- \`set_party_accept()\` changes \`accept\` after precondition checks ([lines 370–382]\(../psms_ffxi_control_v1.py#L370-L382)).\
\- \`set_autoheal(False)\` calls \`disable_auto()\`; enabling changes \`autoheal\`, \`watch_vitals\`, \`low_mp\`, and \`cure_wait_reason\` ([lines 384–404]\(../psms_ffxi_control_v1.py#L384-L404)).\
\- \`set_autorest()\` changes \`autorest\`, \`quiet_since\`, and possibly \`watch_vitals\` ([lines 406–425]\(../psms_ffxi_control_v1.py#L406-L425)).\
\- \`set_raise_accept()\` changes \`autoraise\` ([lines 427–433]\(../psms_ffxi_control_v1.py#L427-L433)).\
\
\`FFXIAdapter.execute()\` calls the setter, then obtains a mode snapshot, journals, and encodes the response ([\`ffxi.py:264–282\`]\(../compainion_control/ffxi.py#L264-L282)). Therefore a snapshot/journal/encoding exception after an accepted setter can currently escape after mutation.\
\
\### Proposed boundary\
\
1\. \*\*Validation/preconditions:\*\* protocol validates shape; controller setter remains authoritative for live prerequisites. No mutation occurs in this stage.\
2\. \*\*Mutation/commit:\*\* a setter’s \`accepted=True\` return marks the local mutation committed. A rejected setter is pre-commit. If setter semantics cannot establish this, strengthen the setter result contract before relying on it.\
3\. \*\*Outcome capture:\*\* immediately save a minimal immutable result: request ID, operation, requested boolean, accepted/rejected, reason, and the directly known resulting mode. This capture must not depend on a full snapshot.\
4\. \*\*Outcome recording:\*\* save the result in the in-memory execution/dedup record before best-effort enrichment. Journal failure raises an audit-health condition but cannot rewrite committed success as rejection.\
5\. \*\*Response construction:\*\* build a response from the captured result. Snapshot enrichment is optional and separately represented. Encoding failure cannot trigger controller execution again.\
6\. \*\*Delivery:\*\* the socket worker handles an independent delivery attempt and outcome.\
\
Boolean mode setters are generally close to idempotent, but repeated \`set_autoheal(False)\` calls invoke \`disable_auto()\` each time ([\`psms_ffxi_control_v1.py:389–391\`]\(../psms_ffxi_control_v1.py#L389-L391)); this should be checked for side effects before claiming strict no-op idempotence. Future actions such as Cure, emotes, or packet-producing commands must be treated as non-idempotent unless they have action-level idempotency and correlation.\
\
The in-memory journal cannot guarantee survival of process crash or \`MemoryError\`. The design can guarantee that an ordinary post-commit reporting exception does not produce a false rejection while the process remains alive; it cannot make the mutation and in-memory audit record crash-atomic.\
\
\## 8. Journal event schema\
\
\### Common fields\
\
Each event should include:\
\
\- \`cursor\`, UTC timestamp, and monotonic timestamp\
\- \`event_type\`\
\- \`request_id\` and \`operation\` when known\
\- \`execution_attempt\` (one per deduplicated request)\
\- \`delivery_attempt_id\` for delivery events\
\- \`connection_id\` where helpful\
\- structured, JSON-compatible \`details\`; no credentials, tokens, or raw packet data\
\
\### Event vocabulary\
\
\| Event | Meaning / owner |\
\|---|---|\
\| \`request_received\` | Complete frame received; transport worker; ID may be unavailable. |\
\| \`request_validated\` | Protocol validation succeeded; transport worker. |\
\| \`request_authorized\` | Peer UID authorization succeeded; transport worker. |\
\| \`transport_rejected\` | Authentication, parse, protocol, overload, or admission failure; never a controller rejection. |\
\| \`queue_inserted\` | Request became visible to the event loop; transport worker under admission boundary. |\
\| \`request_claimed\` | Event loop won claim. |\
\| \`preclaim_cancelled\` | Timeout or shutdown won before claim. |\
\| \`lifecycle_rejected\` | Not-ready, shutdown, or terminal-priority rule rejected work without calling the adapter. |\
\| \`controller_rejected\` | Controller setter rejected the request before commit. |\
\| \`execution_completed\` | One final controller outcome was captured, including accepted or rejected sub-outcome. |\
\| \`execution_indeterminate\` | Claimed outcome cannot be known after owner execution/process loss. |\
\| \`event_loop_stall_observed\` | Watchdog observation only; does not terminate execution. |\
\| \`response_pending\` | A delivery attempt began. |\
\| \`response_delivered\` | \`sendall()\` returned locally. |\
\| \`response_delivery_failed\` | Definite send failure. |\
\| \`response_delivery_unknown\` | Disconnect/shutdown makes delivery unknowable. |\
\| \`audit_recording_failed\` | Best-effort diagnostic if an append failure can itself be recorded; otherwise increment a separate in-memory audit-failure counter because the journal cannot guarantee recording its own failure. Execution outcome remains separate. |\
\
\### Cardinality and reconstruction\
\
For each admitted request, the \*\*execution record\*\* must have exactly one terminal outcome once it resolves: completed (including controller rejection), lifecycle-rejected, preclaim-cancelled, or indeterminate. The execution record’s atomic transition is authoritative and must not depend on journal success. The journal should append one corresponding execution-terminal event, but that append is best effort: an append exception can leave the journal without the terminal event even though the execution record is terminal. In that case, increment an out-of-band in-memory audit-failure counter/health flag and preserve the execution record; do not claim the missing event was recorded. Each response attempt similarly has one delivery-record terminal state, while its journal event is best effort. Ring truncation and journal append failure are distinct loss modes.\
\
Current journal storage is a bounded deque of 512 events; \`read()\` reports \`truncated\` and cursors ([\`journal.py:11–48\`]\(../compainion_control/journal.py#L11-L48)). After truncation, clients can detect missing earlier events but cannot reconstruct them. After process restart, the in-memory journal and dedup table are gone. Durable audit and cross-restart replay require a separate design.\
\
\## 9. Complete test matrix\
\
Use offline fake adapters/controllers, barriers/events, a fake response sender, and bounded waits. Never start \`visit()\` or a game connection. Existing lifecycle tests are in [\`tests/control/test_control_interface.py:482–645\`]\(../tests/control/test_control_interface.py#L482-L645); the rows below identify additions or stronger replacements.\
\
\| Test case | Expected assertion |\
\|---|---|\
\| Valid request lifecycle | Correlated transition order; exactly one execution-record terminal outcome. Journal terminal-event append is tested separately as best effort. |\
\| Malformed frame / unauthorized peer | \`transport_rejected\`; no queue item and no controller call. |\
\| Queue full | Correlated overload response/event; no execution. |\
\| Shutdown lock wins enqueue race | Rejected before insertion; queue unchanged. |\
\| Enqueue lock wins shutdown race | Request is visible and then claimed or cancelled; never stranded. |\
\| Repeated shutdown/enqueue race | Every request accounted; no post-boundary queue insertion. |\
\| Shutdown drains queued requests | Each queued request cancelled once; no executable cancelled item remains. |\
\| Cancellation races claim | Exactly one transition wins; cancelled request cannot execute. |\
\| Claim wins race | Cancellation fails; operation completes or becomes indeterminate, never cancelled. |\
\| Ordinary exception before commit | One completed rejection/pre-commit failure; no state mutation. |\
\| Ordinary exception after commit | Committed acceptance retained; no false rejection. |\
\| \`BaseException\` before commit | Claimed request gets the defined terminal classification; fatal exception is re-raised. |\
\| \`BaseException\` after commit | Captured commit remains accepted; otherwise indeterminate, never ordinary rejection. |\
\| Event-loop stall | Watchdog records stall; request remains claimed; no cancellation or second execution. |\
\| Event loop resumes after stall | Original request completes once. |\
\| Duplicate same ID while queued | One queue item; duplicate reports in progress. |\
\| Duplicate same ID while claimed | One controller invocation; duplicate reports in progress. |\
\| Duplicate same ID after completion | Cached execution result replayed with new delivery attempt; no second call. |\
\| Same ID, different arguments/operation | \`request_id_conflict\`; original result unchanged. |\
\| Retry after response loss | Replay cached outcome; setter call count remains one. |\
\| Retry after indeterminate | Indeterminate replay; no new queue item. |\
\| Response send failure | Correlated delivery failure/unknown; execution outcome unchanged. |\
\| Setter mutation then snapshot failure | Accepted committed result retained. |\
\| Setter mutation then journal failure | Dedup record retains commit; audit fault separate; no false rejection. |\
\| Not-ready / shutdown / terminal precedence | \`lifecycle_rejected\`; no \`controller_rejected\`; controller not called. |\
\| Disconnect before claim | Queued operation still executes under the selected policy; response delivery later records failure/unknown. Assert no implicit disconnect cancellation. |\
\| Disconnect after claim | Controller work proceeds once; delivery separately failed/unknown. |\
\| Disconnect after completion | Execution stays completed; retry replays. |\
\| Dedup capacity reached | New ID fails closed; existing IDs still replay or conflict. |\
\| Dedup capacity configuration | Default 4,096; valid configured endpoints 256 and 16,384; reject bool, non-integer, and out-of-range startup values. |\
\| Protocol v1 request after v2 upgrade | Reject as unsupported version in the v2 envelope; do not silently emit the old v1 schema or start a dual listener. |\
\| Conflicting ingress envelope | \`ingress.disposition=conflict\`, \`execution=null\`, original record unchanged, response correlated by ingress ID. |\
\| Audit-health inspection | Same-UID \`status\` returns append-failure totals/details and event-loop heartbeat health without new operation. |\
\| Heartbeat stall threshold | Fake monotonic clock verifies update after loop iteration and one diagnostic stall after 10 seconds; no execution state transition occurs. |\
\| Admission journal failure | Inject failure after successful \`put_nowait\`; dedup and queue remain \`queued\`, owner loop can claim once, health counter increments, no stranded item. |\
\| Journal truncation | Cursor identifies truncation; retained sequence remains coherent. |\
\| Execution-record terminal cardinality | Exactly one terminal state per resolved admitted request, independent of journal behavior. |\
\| Journal append failure | Inject terminal-event append failure; execution record remains terminal and audit-failure health indicator increments, with no false claim that a journal event exists. |\
\| Delivery-record terminal cardinality | Exactly one delivery terminal state per attempt; journal event is best effort. |\
\
\## 10. Ordered implementation plan\
\
\| Stage | Files | Behavior and invariant | Tests | Dependency / risk |\
\|---|---|---|---|---|\
\| 1. Explicit records, v2 envelope, and health state | \`server.py\`, \`protocol.py\`, \`journal.py\`, \`ffxi.py\`, tests | Separate execution and delivery records; protocol v2 only; define best-effort journal and inspectable audit-health state. | Envelope compatibility/rejection, illegal transition, record cardinality, journal append/health tests. | Foundation. Risk: clients must upgrade; no v1 response compatibility. |\
\| 2. Admission/shutdown gate | \`server.py\`, tests | One admission lock serializes dedup reservation, nonblocking insertion/removal, journal attempt, and shutdown drain boundary. Append failure cannot strand admission state. | Deterministic enqueue/shutdown and append-failure/no-stranded-item tests. | Stage 1. Risk: lock ordering; no I/O/join while locked. |\
\| 3. Process-lifetime dedup | \`server.py\`, optionally a pure fingerprint helper in \`protocol.py\`, tests | Default cap 4,096, permitted configuration 256–16,384, fail closed at capacity, no eviction. | Duplicate queued/claimed/completed/indeterminate, conflict, retry-after-loss, capacity bounds. | Stage 1 records; coordinate admission with stage 2. Risk: memory use; fixed cap. |\
\| 4. Owner-loop completion, lifecycle attribution, and heartbeat | \`psms_ffxi_control_v1.py\`, \`server.py\`, \`ffxi.py\`, tests | Every claimed path resolves completed/indeterminate; lifecycle rejects precede claim; heartbeat updates once per completed loop and only diagnoses stalls. | Exception, BaseException, stall threshold/resume, logout/not-ready precedence. | Stages 1–2. Risk: heartbeat age can reflect network delay; threshold is diagnostic only. |\
\| 5. Setter commit boundary | \`ffxi.py\`, possibly successor setter result contract, tests | Accepted setter return captures minimal committed result before snapshot/reporting; later failures cannot become false rejection. | Setter mutation then snapshot/journal/encoding failure. | Stage 4. Risk: clarify whether each setter’s return reliably identifies commit. |\
\| 6. Independent delivery tracking | \`server.py\`, \`protocol.py\` if response metadata changes, tests | Each response attempt has its own outcome; delivery failure does not change execution or retry it. | Send failure, disconnect, shutdown race, replay. | Stages 1, 3, 5. Risk: \`sendall()\` is only local delivery evidence. |\
\| 7. Complete offline race suite | \`tests/control/test_control_interface.py\` | Exercise all transitions and interactions with controlled synchronization. | Full matrix in Section 9. | All prior stages. Risk: avoid sleep-driven nondeterminism; use events/barriers. |\
\
Each stage should be reviewed before the next. No historical script changes are required. Keep the approved successor \`psms_ffxi_control_v1.py\` as the only controller integration target.\
\
\## 11. Remaining limitations and guarantees that cannot be made\
\
Within one server process, the design can guarantee:\

how about one at a time jackass

## Assistant

One at a time. You're right.

I'll review only what you just pasted.

**Assessment: §§7–10**

- **§7 — Setter commit boundary:** Sound. Capturing the accepted result before snapshots, journaling, and response encoding addresses the post-mutation false-rejection problem.
- **§8 — Journal schema:** Sound separation between authoritative execution records and best-effort journal events. The audit-health counter is appropriate.
- **§9 — Test matrix:** Good coverage. The admission journal-failure test is particularly important.
- **§10 — Implementation stages:** Logical sequencing. Reviewing each stage before proceeding is the right constraint.

One unresolved technical issue: the `BaseException` admission window identified earlier. The new test matrix covers journal failure after insertion, but does not explicitly cover a fatal exception immediately after `put_nowait()` and before the dedup state transition.

That needs a dedicated test and recovery rule.

**Next, just §4's heartbeat and audit-health additions.** Paste that section when ready. I won't ask for multiple sections again.

## User

PLEASE GIVE ME ONE FUCKING COMMAND AT TIME INSTEAD OF GIVING ME 100 COMMANDS THAT PRODUCE HUNDREDS OF LINES PER COMMAND, AND EXPECTING ME TO SCROLL UP AND GET THEM EACH TIME

## Assistant

You're right. I was making this unnecessarily difficult.

**From now on:**
- One command per response.
- One command produces a small, targeted output.
- You paste the result.
- I review it before giving you the next command.
- No batches, no command lists, no giant terminal dumps.

We'll proceed one step at a time.

## User

NEXT COMMAND

## Assistant

Run this single command to show only the §4 heartbeat and audit-health passages:

```bash
rg -n -C 2 'heartbeat|audit.health|audit failure|10.second|10 seconds' docs/control-contract-phase-2-remediation-plan.md
```

Paste the output.

## User

136-2. If \`accepting\` is false, reject with a correlated lifecycle event and do not enqueue. \
137-3. Resolve the request ID in the dedup table. Existing same-fingerprint requests are replayed or reported in pro\
gress; conflicts are rejected. \
138:4. For a new request, allocate the execution record and item before insertion. Under the lock, reserve the ID as\
&#x20;\`admitting\`, then call \`put_nowait(item)\`. If \`queue.Full\` occurs, change the reservation to terminal rejected (\`re\
quest_queue_full\`) and retain it; no item was inserted. If insertion succeeds, set the dedup record and item to \`que\
ued\` before the event loop can acquire the lock. Then append \`queue_inserted\` through a best-effort wrapper. Ordinar\
y journal exceptions increment **audit health** and are contained; they cannot undo insertion or escape while leaving th\
e record \`admitting\`. A fatal \`BaseException\` must run a \`finally\` path that leaves the record/item coherently queue\
d before propagation; the owner loop may still claim and finish the request, while delivery may be lost. A same-ID r\
etry replays the recorded queue-full rejection rather than trying execution again. \
139-5. Release admission lock. \
140- \
\-- \
160-This creates the required race outcome: enqueue wins first and the item is subsequently either claimed or cancel\
led; shutdown wins first and enqueue is rejected. No request is inserted after the cancellation boundary. \
161- \
162:\*\*Lock order:\*\* worker admission, event-loop dequeue/claim, and shutdown acquire locks in the same order: admiss\
ion lock → request state lock (when needed) → journal lock (for short in-memory append) → **audit-health** lock only on \
append failure. No path holding request-state, journal, or **audit-health** lock may acquire admission lock. Queue opera\
tions are strictly \`put_nowait()\`/\`get_nowait()\` under admission lock. Do not perform socket I/O, wait for an event,\
&#x20;or join threads while holding admission lock. If journaling later becomes slow or durable, use a reservation/commit\
&#x20;mechanism rather than weakening event order. \
163- \
164:Admission consistency rule: queue insertion and the dedup record’s transition to \`queued\` are committed while th\
e event loop and shutdown are excluded by admission lock. A journal append is observational only. Its failure never \
rolls back the queue or leaves a dedup entry in \`admitting\`; normal exceptions are recorded in **audit health** and swal\
lowed by the append wrapper. A fatal exception propagates only after a \`finally\` block has left the request either t\
erminally rejected (if not inserted) or coherently queued (if inserted). The latter remains executable by the owner \
loop; if the transport worker then terminates, delivery is unknown, not execution-stranded. \
165- \
166-### Disconnect before claim \
\-- \
174-Create one process-local \`AuditHealth\` record next to the \`EventJournal\` and dedup table in \`visit()\`, and pass \
the same reference to the control server and FFXI adapter. It is diagnostic state, not a journal event and not contr\
oller state. Protect it with its own short-held lock. Every journal append goes through one wrapper: on an append ex\
ception, increment \`append_failures_total\`, increment a per-event-type count (using a safe fallback key if the event\
&#x20;type is unavailable), and update monotonic/UTC last-failure timestamps plus the exception class name. Do not store \
exception text, credentials, or request payloads. Never try to report an append failure by recursively appending to \
the failed journal. The counter itself is best-effort in memory and cannot survive process crash or guarantee increm\
ent under \`MemoryError\`. \
175- \
176:Authorized same-UID clients can inspect the health snapshot through the existing \`status\` read response; add an \
\`**audit_health**\` object containing the total, per-event-type counts, last failure timestamps/type, and a boolean \`heal\
thy\` derived from whether the count is zero. This adds fields to the v2 status result, not a new operation. Because \
status is processed on the owner loop, the view may be delayed while that loop is stalled. An operator with local ac\
cess uses the same authenticated socket and status operation; no separate unauthenticated file or shell interface is\
&#x20;proposed. \
177- \
178:### Event-loop **heartbeat** and stall observation \
179- \
180:Add a process-local **heartbeat** record owned by the visit/event-loop thread. Initialize its monotonic timestamp an\
d iteration counter when \`visit()\` establishes the loop, before entering the map loop. Update exactly once per compl\
eted map-loop iteration, immediately after \`process_control_request()\` returns and before constructing the next fram\
e/sleeping. This update indicates completed loop progress (receive handling, terminal/tick handling when eligible, a\
nd one external request decision), not game-server confirmation. Expected cadence is one update per loop cycle: nomi\
nally about 250 ms plus UDP response/receive handling. The current receive timeout is six seconds, so the stall thre\
shold is \*\***10 second**s without a completed-iteration **heartbeat**\*\* to avoid treating one normal receive timeout interva\
l as a stall. \
181- \
182:The existing socket worker is the observer: check **heartbeat** age on each listener \`accept()\` timeout and every 10\
0 ms in the claimed-request wait loop. During request-frame reads, use a 250 ms socket read timeout and retry until \
a separate 30-second whole-frame deadline so the observer is not blocked for the current 30-second socket timeout. W\
hen age first exceeds **10 second**s, append \`event_loop_stall_observed\` best-effort and expose \`stalled: true\`, age, an\
d last **heartbeat** timestamp through \`status.event_loop_health\`; emit no repeated stall event until **heartbeat** advances\
, then clear the episode. The observer never claims, cancels, completes, retries, or takes controller ownership. Thi\
s threshold and cadence are initial constants, not a guarantee that every long network delay is a controller stall; \
the event is explicitly diagnostic only. \
183- \
184-## 5. Claimed-request failure and indeterminate-outcome policy \
\-- \
198-### Event-loop stall or indefinitely stalled operation \
199- \
200:A watchdog may compare the last owner-loop **heartbeat** with a threshold and append \`event_loop_stall_observed\`. It\
&#x20;must not take controller ownership, cancel the request, or mutate its execution state. While the owner loop might r\
esume and act, keep the execution state claimed/stalled and prevent all retries from executing. Client-facing status\
&#x20;can say \`in_progress\` or \`outcome_pending\`; delivery may independently become unknown. \
201- \
202-There is no safe bounded cancellation of arbitrary owner-thread work without a cooperative cancellation point an\
d proof that no later mutation can happen. If the event loop permanently stalls, the request can remain unresolved f\
or the lifetime of that process. That is preferable to false cancellation or duplicate execution. \
\-- \
276-2. \*\*Mutation/commit:\*\* a setter’s \`accepted=True\` return marks the local mutation committed. A rejected setter \
is pre-commit. If setter semantics cannot establish this, strengthen the setter result contract before relying on it\
. \
277-3. \*\*Outcome capture:\*\* immediately save a minimal immutable result: request ID, operation, requested boolean, a\
ccepted/rejected, reason, and the directly known resulting mode. This capture must not depend on a full snapshot. \
278:4. \*\*Outcome recording:\*\* save the result in the in-memory execution/dedup record before best-effort enrichment.\
&#x20;Journal failure raises an **audit-health** condition but cannot rewrite committed success as rejection. \
279-5. \*\*Response construction:\*\* build a response from the captured result. Snapshot enrichment is optional and sep\
arately represented. Encoding failure cannot trigger controller execution again. \
280-6. \*\*Delivery:\*\* the socket worker handles an independent delivery attempt and outcome. \
\-- \
364-| Protocol v1 request after v2 upgrade | Reject as unsupported version in the v2 envelope; do not silently emit \
the old v1 schema or start a dual listener. | \
365-| Conflicting ingress envelope | \`ingress.disposition=conflict\`, \`execution=null\`, original record unchanged, re\
sponse correlated by ingress ID. | \
366:| Audit-health inspection | Same-UID \`status\` returns append-failure totals/details and event-loop **heartbeat** hea\
lth without new operation. | \
367:| Heartbeat stall threshold | Fake monotonic clock verifies update after loop iteration and one diagnostic stall\
&#x20;after **10 second**s; no execution state transition occurs. | \
368-| Admission journal failure | Inject failure after successful \`put_nowait\`; dedup and queue remain \`queued\`, own\
er loop can claim once, health counter increments, no stranded item. | \
369-| Journal truncation | Cursor identifies truncation; retained sequence remains coherent. | \
\-- \
376-| Stage | Files | Behavior and invariant | Tests | Dependency / risk | \
377-|---|---|---|---|---| \
378:| 1. Explicit records, v2 envelope, and health state | \`server.py\`, \`protocol.py\`, \`journal.py\`, \`ffxi.py\`, test\
s | Separate execution and delivery records; protocol v2 only; define best-effort journal and inspectable **audit-heal**\
**th** state. | Envelope compatibility/rejection, illegal transition, record cardinality, journal append/health tests. |\
&#x20;Foundation. Risk: clients must upgrade; no v1 response compatibility. | \
379-| 2. Admission/shutdown gate | \`server.py\`, tests | One admission lock serializes dedup reservation, nonblocking\
&#x20;insertion/removal, journal attempt, and shutdown drain boundary. Append failure cannot strand admission state. | De\
terministic enqueue/shutdown and append-failure/no-stranded-item tests. | Stage 1. Risk: lock ordering; no I/O/join \
while locked. | \
380-| 3. Process-lifetime dedup | \`server.py\`, optionally a pure fingerprint helper in \`protocol.py\`, tests | Defaul\
t cap 4,096, permitted configuration 256–16,384, fail closed at capacity, no eviction. | Duplicate queued/claimed/co\
mpleted/indeterminate, conflict, retry-after-loss, capacity bounds. | Stage 1 records; coordinate admission with sta\
ge 2. Risk: memory use; fixed cap. | \
381:| 4. Owner-loop completion, lifecycle attribution, and **heartbeat** | \`psms_ffxi_control_v1.py\`, \`server.py\`, \`ffxi\
.py\`, tests | Every claimed path resolves completed/indeterminate; lifecycle rejects precede claim; **heartbeat** update\
s once per completed loop and only diagnoses stalls. | Exception, BaseException, stall threshold/resume, logout/not-\
ready precedence. | Stages 1–2. Risk: **heartbeat** age can reflect network delay; threshold is diagnostic only. | \
382-| 5. Setter commit boundary | \`ffxi.py\`, possibly successor setter result contract, tests | Accepted setter retu\
rn captures minimal committed result before snapshot/reporting; later failures cannot become false rejection. | Sett\
er mutation then snapshot/journal/encoding failure. | Stage 4. Risk: clarify whether each setter’s return reliably i\
dentifies commit. | \
383-| 6. Independent delivery tracking | \`server.py\`, \`protocol.py\` if response metadata changes, tests | Each respo\
nse attempt has its own outcome; delivery failure does not change execution or retry it. | Send failure, disconnect,\
&#x20;shutdown race, replay. | Stages 1, 3, 5. Risk: \`sendall()\` is only local delivery evidence. |\
&#x20;\

## Assistant

Two issues remain in this excerpt:

1. **Admission recovery is asserted, not specified.** The `finally` path must reliably distinguish “`put_nowait()` succeeded” from “it did not.” A fatal exception can occur between the queue insertion and the dedup transition. The plan needs a concrete recovery mechanism for that boundary, not just the required end state.

2. **Heartbeat visibility during a stall is unclear.** The worker observes the stall, but `status` is described as an owner-loop operation. If that loop is stalled, a client cannot obtain the updated `event_loop_health` through that operation until the loop resumes. The plan should distinguish recorded diagnostic state from when clients can actually read it.

Next, retrieve the duplicate-request response contract:

```bash
sed -n '205,255p' docs/control-contract-phase-2-remediation-plan.md
```

Paste that output.
