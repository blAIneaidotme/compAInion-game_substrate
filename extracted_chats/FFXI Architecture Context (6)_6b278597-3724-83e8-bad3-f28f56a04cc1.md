# FFXI Architecture Context (6)

- Conversation ID: `6b278597-3724-83e8-bad3-f28f56a04cc1`
- Exported: 2026-12-20T21:27:27.235Z
- Scope: human-visible user/assistant messages on the active conversation branch
- Raw source: matching .raw.json archive containing the complete ChatGPT conversation endpoint response

---

## Assistant

Both corrections are appropriate.

### 1. Raise test — correct direction

Switching from `accept_raise()` to `tick()` is important because the test should exercise the actual policy:

- Raise offer exists.
- Character is dead.
- Automatic Raise acceptance is disabled.
- Controller does not generate an acceptance packet.
- Enabling automatic acceptance allows the next tick to generate it.

That tests the public controller behavior rather than bypassing the policy through a lower-level method.

One detail: verify that `tick()` has no unrelated time-dependent behavior that makes this test nondeterministic. If necessary, initialize the relevant timers and state explicitly.

### 2. Claim/cancel assertions — stronger

The added assertions establish both possible terminal states and prevent illegal transitions:

| Winner | Expected state | Completion event |
|---|---|---|
| Claim | `claimed` | Not set |
| Cancellation | `cancelled` | Set |

The checks against subsequent cancellation, claiming, and completion are particularly useful.

### 3. Unix-socket restriction

Requesting permission for isolated local-socket tests is reasonable. Those tests exercise functionality that ordinary unit tests cannot fully establish:

- Socket creation and permissions.
- Same-user authentication.
- Queue-full responses.
- Timeout cancellation.
- Client disconnect handling.
- Server shutdown.

Keep the test environment isolated with a temporary directory and socket path. It should never contact the FFXI server or interact with the live Hawtsforyou process.

**One thing I want verified:** the reported `exit 1` is not itself evidence that the socket restriction was the only failure. Inspect the complete unittest output and separate assertion failures from environmental errors before requesting additional permissions.

Otherwise, these are good corrections.

## User

```
• Edited tests/control/test_control_interface.py (+5 -4)
                 gate.wait()
-                outcome.append(item.claim())
+                outcome.append(("claim", item.claim()))
 
    ⋮
                 gate.wait()
-                outcome.append(item.cancel_if_queued())
+                outcome.append(("cancel", item.cancel_if_queued()))
 
    ⋮
             a.start(); b.start(); gate.wait(); a.join(); b.join()
-            self.assertEqual(sum(outcome), 1)
-            if outcome[0]:
+            winners = [name for name, won in outcome if won]
+            self.assertEqual(len(winners), 1)
+            if winners[0] == "claim":
                 self.assertEqual(item._state, "claimed")
      Read test_control_interface.py

```

One thing I want verified: the reported exit 1 is not itself evidence that the socket restriction was the only failure. Inspect the complete unittest output and separate assertion failures from environmental errors before requesting additional permissions.



The complete output had three failures: two `PermissionError` errors at Unix-socket `bind()`, plus one assertion failure in my race test. The assertion was a test bookkeeping bug: it assumed the claim result was always appended first. I’m fixing that and rerunning the full suite so any request for elevated local-socket testing is based only on the remaining environment error.

## Assistant

That diagnosis is correct. The race-test correction removes an ordering assumption that was never guaranteed by the thread scheduler.

The revised logic is better:

```python
winners = [name for name, won in outcome if won]
self.assertEqual(len(winners), 1)
if winners[0] == "claim":
```

It identifies the actual winner rather than assuming which thread appended first.

### What matters in the next run

There are now two separate questions:

1. **Does the corrected test suite pass all non-socket tests?**
2. **Do the Unix-socket tests fail exclusively because the sandbox denies `bind()`?**

If the answers are yes, requesting permission for isolated socket tests is justified.

One additional detail: preserve the full traceback for each `PermissionError`. That establishes whether the restriction is specifically socket creation/binding rather than directory permissions or another setup problem.

<badge color="success">Review approved</badge>

No architectural changes are needed based on this update. The next meaningful checkpoint is the complete rerun output, with environmental failures separated from code or assertion failures.

## User

The complete output had three failures: two `PermissionError` errors at Unix-socket `bind()`, plus one assertion failure in my race test. The assertion was a test bookkeeping bug: it assumed the claim result was always appended first. I’m fixing that and rerunning the full suite so any request for elevated local-socket testing is based only on the remaining environment error.

## Assistant

That isolates the original failures cleanly:

- **Two environmental failures:** Unix-domain socket `bind()` denied by the sandbox.
- **One test defect:** nondeterministic result ordering incorrectly treated as deterministic.

The race-test fix addresses the third failure without changing production code.

For the rerun, I'd expect:

1. All non-socket tests pass.
2. The two socket tests fail only at `bind()` with `PermissionError`.
3. No new assertion failures or unexpected exceptions.

If that is what happens, requesting permission for the isolated socket tests is warranted. Keep the existing temporary-directory isolation and same-user checks.

The important distinction is that we should not weaken or skip the socket tests just to obtain a green suite. They cover real security and concurrency behavior that deserves direct verification.

## User

• Edited tests/control/test_control_interface.py (+44 -13)
         self.assertEqual(c.party_observation_state(100.0), "fresh")
+        adapter = FFXIAdapter(c, EventJournal(), monotonic=lambda: 100.0)
+        snapshot = adapter.snapshot("party", {})
+        self.assertEqual(snapshot["observed_age_seconds"], 60.0)
+        self.assertEqual(snapshot["observation_state"], "fresh")
         c.party_observed_at = 39.999
    ⋮
         self.assertEqual(c.party_observation_state(100.0), "stale")
+        snapshot = adapter.snapshot("party", {})
+        self.assertEqual(snapshot["observation_state"], "stale")
         c.party_observed_at = 101.0
    ⋮
         c.party_observed_at = 39.0
+        c.autorest = True
+        c.follow = True
         capabilities = adapter.snapshot("capabilities", {})["capabilities"]
-        heal = {cap["id"]: cap for cap in capabilities}["healing.automatic"]
+        by_id = {cap["id"]: cap for cap in capabilities}
+        heal = by_id["healing.automatic"]
         self.assertEqual(heal["effective"], "unknown")
         self.assertEqual(heal["effectiveness_reason"], "party_observation_stale")
+        self.assertEqual(by_id["recovery.automatic"]["effective"], "unknown")
+        self.assertEqual(by_id["movement.follow"]["effective"], "unknown")
         c.party_observed_at = 100.0
    ⋮
         capabilities = adapter.snapshot("capabilities", {})["capabilities"]
-        follow = {cap["id"]: cap for cap in capabilities}["movement.follow"]
+        by_id = {cap["id"]: cap for cap in capabilities}
+        follow = by_id["movement.follow"]
         self.assertEqual(follow["controllable"]["enable"], "unavailable")
+        self.assertEqual(by_id["healing.automatic"]["controllable"]["enable"], "unavailable")
+        c.party_observed_at = None
+        c.autoheal = c.autorest = True
+        by_id = {cap["id"]: cap for cap in adapter.snapshot("capabilities", {})["capabilities"]}
+        self.assertEqual(by_id["healing.automatic"]["controllable"]["enable"], "unknown")
+        self.assertEqual(by_id["recovery.automatic"]["controllable"]["enable"], "unknown")
         self.assertTrue(all("description" in cap for cap in capabilities))
    ⋮
             item = q.get(timeout=1)
-            self.assertTrue(item.claim())
+            claimed = threading.Event()
+            finish = threading.Event()
+            calls = []
+
+            def fake_event_loop():
+                self.assertTrue(item.claim())
+                claimed.set()
+                finish.wait(2)
+                calls.append("execute")
+                journal.append("controller_accepted", "claimed", "set_raise_accept",
+                               {"enabled": False})
+                item.complete(encode_response("claimed", "set_raise_accept", accepted=True,
+                                              result={"raise_accept": False},
+                                              phase="controller_accepted",
+                                              server_confirmation="not_required"))
+
+            loop = threading.Thread(target=fake_event_loop)
+            loop.start()
+            self.assertTrue(claimed.wait(1))
             client.close()
-            stop = threading.Thread(target=server.stop)
-            stop.start()
-            item.complete(encode_response("claimed", "set_raise_accept", accepted=True,
-                                          result={"raise_accept": False},
-                                          phase="controller_accepted",
-                                          server_confirmation="not_required"))
-            journal.append("controller_accepted", "claimed", "set_raise_accept",
-                           {"enabled": False})
-            stop.join(timeout=3)
-            self.assertFalse(stop.is_alive())
+            finish.set()
+            loop.join(timeout=2)
+            self.assertFalse(loop.is_alive())
+            server.stop()
             self.assertFalse(item.cancel_if_queued())
+            self.assertEqual(calls, ["execute"])
             self.assertEqual(item._state, "complete")
      Ran python3 -m unittest discover -s tests/control -v (exit 1)
      Running python3 -m unittest discover -s tests/control -v

## Assistant

These are meaningful improvements. The tests now verify more than isolated helper behavior.

### What improved

**1. Freshness is tested through the adapter.**

The exact 60-second boundary is now checked at both controller and snapshot levels. That verifies the adapter doesn't reinterpret the controller's policy.

**2. Capability effectiveness has broader coverage.**

You're now checking stale observations against follow, autoheal, and autorest, plus missing-target and never-observed cases. This is important because capability reporting must agree with setter authorization.

**3. Claimed-disconnect test now exercises concurrent processing.**

The fake event-loop thread claims the request, pauses while the client disconnects, then completes it exactly once. This is a substantially better test of the intended lifecycle.

One caveat: the test currently verifies that the fake event loop can finish after disconnect. It doesn't independently prove the production event loop's shutdown and queue-draining behavior. That remains a separate concern.

### Two things to inspect in the rerun

- Check that the `finish.wait(2)` result is asserted. Otherwise, a timeout could allow the test to continue without proving the intended synchronization.
- Check that `server.stop()` reliably joins its worker and doesn't leave a background thread behind.

Also, the final assertion:

```python
self.assertTrue(all("description" in cap for cap in capabilities))
```

uses the earlier capability snapshot. That's fine if intentional, but I'd make sure the assertion is testing the snapshot whose contents you're actually evaluating.

**Assessment:** The test suite is becoming materially stronger. The latest changes address real coverage gaps, not just test cosmetics. The rerun output will determine whether the only remaining blocker is sandbox socket permission.

## User

• Edited 2 files (+5 -1)
  └ compainion_control/ffxi.py (+2 -0)
                 reason = "no_eligible_invitation_now" if enabled else "party_acceptance_disabled"
+            elif effective == "yes":
+                reason = "eligible_invitation_pending_not_acceptance_confirmation"
         elif operation in ("set_autoheal", "set_autorest"):

  └ compainion_control/server.py (+3 -1)
         if self._thread:
-            self._thread.join(timeout=2)
+            # Closing the active client unblocks transport reads; queued work
+            # was cancelled above. Claimed work is allowed to complete by contract.
+            self._thread.join()
         self._unlink_owned_socket()

## Assistant

Both changes address legitimate issues, but I would distinguish the first as a semantic clarification and the second as a lifecycle change requiring closer scrutiny.

### 1. Party acceptance capability reason

```python
elif effective == "yes":
    reason = "eligible_invitation_pending_not_acceptance_confirmation"
```

<badge color="success">Approved</badge>

This is a useful distinction. An eligible pending invitation means the controller can act on it; it does not mean the game server has confirmed acceptance or party membership.

That preserves the separation between:
- Invitation eligibility.
- Controller acceptance policy.
- Packet transmission.
- Confirmed party membership.

### 2. Server shutdown now waits indefinitely

```python
self._thread.join()
```

<badge color="warning">Needs verification</badge>

The reasoning is understandable: closing the active client should unblock transport reads, while claimed requests are allowed to complete.

However, an unconditional join introduces a potential shutdown hang if:
- The worker is blocked somewhere other than socket I/O.
- A claimed request never completes.
- A future transport change introduces another blocking operation.

Before approving this, verify:

1. `stop()` prevents new requests from being accepted.
2. Queued requests are cancelled.
3. Closing the active connection reliably unblocks the worker.
4. Claimed requests have a bounded completion guarantee.
5. The worker cannot remain blocked indefinitely waiting for a claimed request.

The key distinction: **allowing claimed work to complete is not the same as waiting forever for it.**

I would retain the stronger shutdown contract only if the worker's blocking paths are demonstrably bounded or interruptible.

### Overall

The party-acceptance change is good. The shutdown change deserves a focused lifecycle test before acceptance. No need to expand the architecture scope.

## User

• Edited tests/control/test_control_interface.py (+4 -2)
         c.autoheal = c.autorest = True
-        by_id = {cap["id"]: cap for cap in adapter.snapshot("capabilities", {})["capabilities"]}
+        capabilities = adapter.snapshot("capabilities", {})["capabilities"]
+        by_id = {cap["id"]: cap for cap in capabilities}
         self.assertEqual(by_id["healing.automatic"]["controllable"]["enable"], "unknown")
    ⋮
         self.assertTrue(all("description" in cap for cap in capabilities))
+        self.assertTrue(all("description" in cap for cap in capabilities))
 
    ⋮
                 claimed.set()
-                finish.wait(2)
+                self.assertTrue(finish.wait(2))
                 calls.append("execute")
      Read test_control_interface.py
• Edited tests/control/test_control_interface.py (+4 -1)
             server.stop()
+            self.assertFalse(server._thread.is_alive())
             self.assertFalse(item.cancel_if_queued())
    ⋮
             self.assertEqual(item._state, "complete")
-            self.assertEqual(journal.read()["events"][0]["type"], "controller_accepted")
+            self.assertTrue(any(event["type"] == "controller_accepted"
+                                and event["request_id"] == "claimed"
+                                for event in journal.read()["events"]))
 
      Ran python3 -m unittest discover -s tests/control -v (exit 1)

## Assistant

The synchronization and shutdown assertions are improvements.

### Review

- `self.assertTrue(finish.wait(2))` now ensures the fake event loop actually receives its release signal. Good.
- `self.assertFalse(server._thread.is_alive())` verifies the transport worker terminates after `stop()`. Good.
- Searching the journal by event type and request ID is more robust than assuming the relevant event is first.
- Capturing the latest capability snapshot before building `by_id` is correct.

One minor cleanup: the description assertion now appears twice:

```python
self.assertTrue(all("description" in cap for cap in capabilities))
self.assertTrue(all("description" in cap for cap in capabilities))
```

Remove the duplicate.

### The important remaining question

The test now checks that shutdown completes, but it does not establish that shutdown completes when a claimed request stalls. That is the unresolved risk from the unconditional `join()`.

I would add a bounded-shutdown test or otherwise establish that every claimed-request completion path is guaranteed to terminate.

**What I need from the latest run:** the actual failure tracebacks. We have made enough test changes that we should stop inferring from the exit code and identify exactly what still fails.

## User

Ran rg -n 'description.*capabilities|all\("description"' tests/control/test_control_interface.py && rg -n 'da…
• Edited 2 files (+12 -6)
  └ compainion_control/server.py (+12 -5)
             self._socket = listener
-            self._thread = threading.Thread(target=self._serve, name="compainion-control-socket", daemon=True)
+            self._thread = threading.Thread(target=self._serve, name="compainion-control-socket")
             self._thread.start()
    ⋮
         if self._thread:
-            # Closing the active client unblocks transport reads; queued work
-            # was cancelled above. Claimed work is allowed to complete by contract.
-            self._thread.join()
+            # The worker polls claimed completion and shutdown independently.
+            # Claimed controller work continues on the event loop, but the
+            # transport worker can exit after disconnecting the client.
+            self._thread.join(timeout=2)
+            if self._thread.is_alive():
+                raise RuntimeError("control socket worker did not stop")
         self._unlink_owned_socket()
    ⋮
                         # the client the operation timed out and then execute it.
-                        item.done.wait()
+                        while not item.done.wait(0.1):
+                            if self._stop.is_set():
+                                break
+                        if self._stop.is_set():
+                            continue
                     if item.response is not None:

  └ tests/control/test_control_interface.py (+0 -1)
         self.assertTrue(all("description" in cap for cap in capabilities))
-        self.assertTrue(all("description" in cap for cap in capabilities))
 
• Edited tests/control/test_control_interface.py (+26 -0)
 
+    def test_shutdown_is_bounded_while_claimed_request_finishes_on_event_loop(self):
+        with tempfile.TemporaryDirectory() as directory:
+            os.chmod(directory, 0o700)
+            journal = EventJournal()
+            q = queue.Queue(maxsize=1)
+            server = UnixControlServer(Path(directory) / "control.sock", q, journal,
+                                       request_timeout=5).start()
+            client = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
+            client.connect(server.path)
+            client.sendall(request_frame("stalled", "set_raise_accept", {"enabled": False}))
+            item = q.get(timeout=1)
+            self.assertTrue(item.claim())
+            started = time.monotonic()
+            server.stop()
+            self.assertLess(time.monotonic() - started, 2.5)
+            self.assertFalse(server._thread.is_alive())
+            self.assertEqual(item._state, "claimed")
+            # A later owner-loop completion remains valid after transport stop.
+            journal.append("controller_accepted", "stalled", "set_raise_accept",
+                           {"enabled": False})
+            item.complete(encode_response("stalled", "set_raise_accept", accepted=True,
+                                          phase="controller_accepted",
+                                          server_confirmation="not_required"))
+            self.assertEqual(item._state, "complete")
+            client.close()
+
     def test_mode_response_distinguishes_local_acceptance_from_server_confirmation(self):

## Assistant

This is a better shutdown design. It separates **controller-operation lifetime** from **socket-transport lifetime**, which is the distinction we wanted.

### What changed

1. The socket worker is no longer a daemon thread. Its lifecycle must be managed explicitly.
2. Shutdown waits up to two seconds for the worker and raises an error if it remains alive.
3. A worker waiting on a claimed request now polls completion and can exit when shutdown begins.
4. The claimed request remains valid and can still complete on the controller's owner thread.
5. The new test verifies transport shutdown while a claimed request remains unfinished, followed by successful completion.

<badge color="success">Design direction approved</badge>

### One concurrency detail to inspect

This section deserves particular attention:

```python
while not item.done.wait(0.1):
    if self._stop.is_set():
        break
if self._stop.is_set():
    continue
```

The `continue` must lead to a loop that cannot accidentally process another request or retain a stale client reference. Verify the surrounding `_serve()` structure.

Also verify that shutdown closes the active client before joining the worker, and that the worker cannot accept another connection after `_stop` is set.

### One test limitation

The new test proves the claimed request can complete after transport shutdown. It does not prove the real controller event loop will always complete claimed work. That remains a separate owner-loop responsibility.

The architectural principle is now sound:

- Transport shutdown does not cancel already-claimed controller work.
- Transport shutdown does not wait indefinitely for controller work.
- The event loop retains exclusive ownership of controller state.

I'd inspect the full `_serve()` loop and run the suite again before making further changes. This is a meaningful improvement over the unconditional join.

## User

```
Edited compainion_control/server.py (+16 -13)
                         continue
-                    if not item.done.wait(self.request_timeout):
-                        if item.cancel_if_queued():
-                            self.journal.append("rejected", request.request_id, request.operation,
-                                                {"reason": "event_loop_queue_timeout"})
-                            client.sendall(encode_response(request.request_id, request.operation,
-                                                           accepted=False, reason="event_loop_queue_timeout"))
-                            continue
-                        # Claim and cancellation share the request lock. If the
-                        # loop won, wait for its synchronous result; never tell
-                        # the client the operation timed out and then execute it.
-                        while not item.done.wait(0.1):
-                            if self._stop.is_set():
+                    deadline = time.monotonic() + self.request_timeout
+                    while not item.done.is_set() and not self._stop.is_set():
+                        remaining = deadline - time.monotonic()
+                        if remaining <= 0:
+                            if item.cancel_if_queued():
+                                self.journal.append("rejected", request.request_id, request.operation,
+                                                    {"reason": "event_loop_queue_timeout"})
+                                client.sendall(encode_response(request.request_id, request.operation,
+                                                               accepted=False,
+                                                               reason="event_loop_queue_timeout"))
                                 break
-                        if self._stop.is_set():
+                            # Claim won the same atomic state transition. Do not
+                            # report timeout; wait until completion or shutdown.
+                            deadline = float("inf")
                             continue
+                        item.done.wait(min(0.1, remaining))
+                    if self._stop.is_set():
+                        continue
                     if item.response is not None:
      Read server.py

```

One concurrency detail to inspect This section deserves particular attention: while not item.done.wait(0.1):    if self.\_stop.is_set():        breakif self.\_stop.is_set():    continue



The continue must lead to a loop that cannot accidentally process another request or retain a stale client reference. Verify the surrounding \_serve() structure.



Also verify that shutdown closes the active client before joining the worker, and that the worker cannot accept another connection after \_stop is set. One test limitation The new test proves the claimed request can complete after transport shutdown. It does not prove the real controller event loop will always complete claimed work. That remains a separate owner-loop responsibility.



The architectural principle is now sound:

- Transport shutdown does not cancel already-claimed controller work.
- Transport shutdown does not wait indefinitely for controller work.
- The event loop retains exclusive ownership of controller state. I'd inspect the full \_serve() loop and run the suite again before making further changes. This is a meaningful improvement over the unconditional join.

## Assistant

This revision fixes an important weakness in the previous timeout handling: it now uses an explicit deadline and distinguishes queued cancellation from an already-claimed operation.

### What is improved

The new logic has three outcomes:

| Request state at timeout | Behavior |
|---|---|
| Still queued | Cancel atomically and return timeout rejection |
| Already claimed | Do not report timeout; wait for completion |
| Shutdown begins | Stop waiting and exit the transport path |

The `deadline = float("inf")` assignment is reasonable here: once claiming wins, the original queue timeout no longer applies.

### Two things I would inspect in `server.py`

**1. The timeout rejection path**

After successfully cancelling a queued request, the code sends the rejection and breaks out of the inner loop. Verify that it cannot subsequently fall through and send a second response.

**2. Shutdown and connection ownership**

The `continue` after detecting `_stop` must exit the current client-processing path and return to a loop that checks shutdown before accepting another client.

Also confirm that `stop()` closes the active client before joining the worker.

### One subtle concurrency issue

This condition:

```python
while not item.done.is_set() and not self._stop.is_set():
```

is safe only if the final response handling checks the request state consistently. A request could complete concurrently with shutdown. The transport worker must not accidentally send a response through a connection that shutdown has already closed.

That is not necessarily a controller correctness problem, but it should be handled cleanly.

**My assessment:** The state model is sound, and this is a better implementation than the unconditional wait. I would now review the complete `_serve()` function as a unit rather than continue reviewing isolated diffs. Then rerun the tests and inspect the actual tracebacks.

## User

• Edited 2 files (+4 -0)
  └ tests/__init__.py (+2 -0)
+"""Offline CompAInion tests."""
+

  └ tests/control/__init__.py (+2 -0)
+"""Local control interface unit tests."""
+
You approved codex to run python3 -m unittest discover -v this time
      Ran python3 -m unittest discover -v (exit 1)

## Assistant

The test package initializers are appropriate. They make `tests` and `tests/control` importable packages and should allow unittest discovery to recurse into them more reliably.

However, **exit 1 still doesn't tell us what failed**.

I'd have Codex inspect the complete output and classify failures into:

1. Assertion failures — implementation or test defects.
2. `PermissionError` at Unix-socket `bind()` — sandbox restriction.
3. Import or discovery errors — test packaging or module issues.
4. Thread cleanup failures — transport lifecycle defects.

One important distinction: the full discovery run may now include tests outside `tests/control`. We want to know whether those existing tests pass too.

If the only remaining failures are the two socket-binding restrictions, the next permission request has a clear justification.

And keep the live FFXI process completely untouched.

## User

• Edited docs/control-interface-architecture.md (+5 -1)
 
-The initial read operations are `status`, `vitals`, `party`, `target`, `controller_modes`, and `recent_events`.
+The initial read operations are `status`, `vitals`, `party`, `target`, `controller_modes`, `capabilities`, and `recent_events`.
 
    ⋮
 
+For the first controlled successor, `supported_command` and Cure execution are deferred. No game action is exposed until its request/result correlation is implemented. The five mode setters are local controller-state operations; their responses do not claim movement, invitation, or Raise server confirmation.
+
 ## Proposed protocol and security details
    ⋮
 
+The successor processes at most one queued request per map-loop iteration. With the existing 250 ms loop delay, the nominal upper rate is four requests per second and can be lower when map responses are delayed. Ordering is `receive()` events, poll/handle terminal input through `tick()`, then claim one external request. A write received in the same iteration as terminal input is explicitly rejected with terminal priority; reads snapshot state after `tick()`. Requests received before zone readiness or during logout are rejected. During transport shutdown, queued requests are cancelled, while already-claimed requests finish on the event-loop thread and keep their journal outcome.
+
 The socket worker must not block the game loop. The queue is bounded; overload behavior is explicit rejection, not unbounded buffering. Request ordering is serialized by the event loop. State reads are snapshots made there, not direct reads from the socket worker.
• Edited docs/control-interface-architecture.md (+1 -1)
 
-For the first controlled successor, `supported_command` and Cure execution are deferred. No game action is exposed until its request/result correlation is implemented. The five mode setters are local controller-state operations; their responses do not claim movement, invitation, or Raise server confirmation.
+For the first controlled successor, `supported_command` and direct Cure execution are deferred. The five mode setters change local controller state and may allow the existing autonomous controller to act on a later tick. Their responses do not claim movement, invitation acceptance, or Raise server confirmation; no per-request action correlation is implemented yet.

## Assistant

These documentation changes are directionally correct. The second revision is an important improvement over the first because it distinguishes **changing controller policy** from **performing and confirming a game action**.

A few points worth preserving:

1. **Capabilities is now explicitly part of the initial read API.** This matches the implementation and makes capability discovery available to external orchestration.

2. **The five setters are policy controls, not direct game commands.** Enabling follow, autoheal, autorest, party acceptance, or Raise acceptance changes local controller state. Existing controller logic may subsequently generate game actions. The API does not claim those actions succeeded.

3. **The event-loop ordering is documented accurately.** Receiving game events, processing terminal input, and then claiming one external request establishes a deterministic precedence rule. Reads observe state after terminal processing; conflicting writes are rejected.

4. **The four-requests-per-second figure is a nominal ceiling, not a throughput guarantee.** The qualification about delayed map responses is appropriate.

One subtle point to verify against the implementation: the sentence saying already-claimed requests "finish on the event-loop thread and keep their journal outcome" should mean the controller operation is allowed to complete even if the socket transport has shut down. The transport worker stopping must not imply the claimed operation was cancelled or falsely reported as rejected.

The revised wording also correctly avoids saying that *no game action is exposed*—the autonomous controller can still act as a consequence of changing its modes.

**I would accept this documentation revision.** It describes the intended first milestone without implying that request-level action confirmation or Cure execution already exists.

## User

• Edited compainion_control/ffxi.py (+20 -10)
                 reason = "follow_target_unavailable"
-                if enabled and c.dead is None:
-                    effective, reason = "unknown", "alive_state_not_observed"
-            elif c.visible.get(c.target):
-                if enabled and c.dead is None:
+            else:
+                if not enabled:
+                    effective, reason = "no", "follow_disabled"
+                elif c.dead is True:
+                    effective, reason = "no", "character_dead"
+                elif c.dead is None:
                     effective, reason = "unknown", "alive_state_not_observed"
+                elif c.lock or c.pos is None:
+                    effective, reason = "no", "controller_locked_or_position_missing"
                 else:
-                    effective = "yes" if enabled and c.dead is False else "no"
-                    reason = None if effective == "yes" else "follow_disabled_or_character_dead"
-            else:
-                restrictions.append("target_position_not_observed")
-                effective = "unknown" if enabled else "no"
-                reason = "target_position_not_observed" if enabled else "follow_disabled"
+                    point, stamp = c.visible.get(c.target, (None, None))
+                    age = None if stamp is None else now - stamp
+                    if point is None:
+                        effective, reason = "no", "target_position_not_observed"
+                        restrictions.append("target_position_not_observed")
+                    elif age is not None and 0 <= age <= 3:
+                        effective, reason = "yes", None
+                    elif age is not None and age < 0:
+                        effective, reason = "unknown", "target_position_clock_regression"
+                    else:
+                        effective, reason = "no", "target_position_stale"
+                        restrictions.append("target_position_stale")
         elif operation == "set_party_accept":

## Assistant

This is a meaningful correction to capability reporting. The previous logic could report follow as effective simply because the character was alive and a target existed, without checking whether the target's position was actually usable.

The revised logic now distinguishes:

| Condition | Effective | Reason |
|---|---|---|
| Follow disabled | `no` | `follow_disabled` |
| Character dead | `no` | `character_dead` |
| Alive state unknown | `unknown` | `alive_state_not_observed` |
| Controller locked or own position missing | `no` | `controller_locked_or_position_missing` |
| Target position never observed | `no` | `target_position_not_observed` |
| Target position fresh (0–3 seconds) | `yes` | None |
| Clock regression | `unknown` | `target_position_clock_regression` |
| Target position stale | `no` | `target_position_stale` |

**Two things I'd check in the tests:**

1. The three-second freshness boundary is inclusive: exactly 3 seconds should report `yes`; anything greater should report `no`.
2. `c.visible.get(c.target, (None, None))` must match the actual structure populated by the receive handler. Confirm that the timestamp is monotonic and that a missing entry cannot accidentally be interpreted as a valid position.

One semantic distinction: `effective: yes` means the follow controller currently has the prerequisites to operate. It does not mean the character is already moving toward the target or that the server has confirmed movement.

I'd keep this change. It makes capability discovery substantially more useful to an external AI orchestrator because it reports operational readiness rather than merely whether a mode is enabled.
