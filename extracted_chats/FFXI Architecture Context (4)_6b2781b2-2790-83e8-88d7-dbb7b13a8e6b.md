# FFXI Architecture Context (4)

- Conversation ID: `6b2781b2-2790-83e8-88d7-dbb7b13a8e6b`
- Exported: 2026-12-20T21:27:09.504Z
- Scope: human-visible user/assistant messages on the active conversation branch
- Raw source: matching .raw.json archive containing the complete ChatGPT conversation endpoint response

---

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

## User

you know what would also be cool, if the ai had access to the emotes of the game. and used them in appropriate circumstances

## Assistant

That would add an important layer to CompAInion: **nonverbal social behavior**. The companion wouldn't just communicate through chat or voice; it could communicate through the game's own body language.

I would treat emotes as a first-class capability, not just another terminal command.

## How I'd structure it

### 1. Emote capability registry

The FFXI integration exposes the emotes available to the companion, including:

- Emote identifier and display name.
- Whether it is supported by the current character/client.
- Any target requirements.
- Any contextual restrictions or cooldowns.
- Whether the action can be confirmed by observing a server response.

The AI should receive semantic descriptions, not just numeric IDs.

### 2. Situational behavior

The AI could select emotes based on context.

| Situation | Possible behavior |
|---|---|
| Meeting its player | Wave, greet |
| Player accomplishes something | Cheer, applaud |
| Player is defeated | Show concern, comfort |
| Party member joins | Welcome |
| Waiting for a party | Sit, idle |
| Player makes a joke | Laugh |
| Disagreement | Express frustration |
| Parting ways | Wave goodbye |

These should be possibilities, not rigid scripts. Personality should influence which emotes are chosen and how frequently.

### 3. Personality-driven expression

This is where it becomes particularly interesting.

Two companions could interpret the same situation identically but express themselves differently:

- A reserved companion might nod rather than cheer.
- An enthusiastic companion might celebrate every accomplishment.
- A sarcastic companion might use playful or exaggerated reactions.
- A shy companion might avoid initiating emotes.
- A protective companion might react quickly when a party member is in danger.

That creates observable personality rather than merely giving NPCs different dialogue.

### 4. Keep cognition separate from execution

I'd use this flow:

<box border radius="lg" padding={3} gap={2}>
  <box background="rgba(59,130,246,0.10)" radius="md" padding={3} align="center">
    **World observation**

    Player actions, party events, combat events, social interactions
  </box>
  <box align="center">
    <icon name="arrow-down" color="secondary" size="lg"/>
  </box>
  <box background="rgba(59,130,246,0.10)" radius="md" padding={3} align="center">
    **Social cognition**

    Interpret situation, personality, relationships, emotional state
  </box>
  <box align="center">
    <icon name="arrow-down" color="secondary" size="lg"/>
  </box>
  <box background="rgba(59,130,246,0.10)" radius="md" padding={3} align="center">
    **Typed intent**

    `perform_emote(emote_id, target, context)`
  </box>
  <box align="center">
    <icon name="arrow-down" color="secondary" size="lg"/>
  </box>
  <box background="rgba(16,185,129,0.10)" radius="md" padding={3} align="center">
    **Deterministic controller**

    Validate capability, target, range, cooldown, state and permissions
  </box>
  <box align="center">
    <icon name="arrow-down" color="secondary" size="lg"/>
  </box>
  <box background="rgba(16,185,129,0.10)" radius="md" padding={3} align="center">
    **Game execution and confirmation**

    Send through the existing game integration; record observed confirmation separately
  </box>
</box>

## One architectural distinction I'd preserve

An emote is not necessarily an emotion.

The companion might feel happy but choose not to express it. It might perform a sarcastic laugh while internally being annoyed. It might recognize that someone is grieving and choose silence rather than an emote.

That distinction gives us room for genuine personality modeling.

I'd also make this extensible beyond FFXI. Emotes are one implementation of a broader **expressive behavior capability**: gestures, facial expressions, animations, posture, voice inflection, and other forms of nonverbal communication in different game environments.

**My recommendation:** add emote discovery and execution to the FFXI capability roadmap, but don't interrupt the current control-interface implementation. The existing emote handling and confirmation logic provide a useful starting point for a later `perform_emote` operation.

## User

• Added compainion_control/ffxi.py (+144 -0)
+"""FFXI state projection and typed operations; called only by the owner loop."""
+
+from copy import deepcopy
+from datetime import datetime, timezone
+import time
+
+from .protocol import READ_OPERATIONS, SET_OPERATIONS, encode_response
+
+CAPABILITY_DEFINITIONS = (
+    ("movement.follow", "set_follow", "Independent follow movement."),
+    ("party.invite_acceptance", "set_party_accept", "Accept eligible party invitations."),
+    ("healing.automatic", "set_autoheal", "Existing automatic Cure policy."),
+    ("recovery.automatic", "set_autorest", "Existing automatic recovery policy."),
+    ("resurrection.raise_acceptance", "set_raise_accept", "Existing automatic Raise acceptance."),
+)
+
+
+class FFXIAdapter:
+    """Thin projection/dispatch layer. It contains no FFXI decision policy."""
+
+    def __init__(self, controls, journal, wall_clock=None, monotonic=None):
+        self.controls = controls
+        self.journal = journal
+        self.wall_clock = wall_clock or (lambda: datetime.now(timezone.utc).isoformat())
+        self.monotonic = monotonic or time.monotonic
+
+    def snapshot(self, operation, arguments):
+        now = self.monotonic()
+        c = self.controls
+        if operation == "status":
+            result = {
+                "snapshot_at": self.wall_clock(),
+                "dead": c.dead,
+                "position": list(c.pos) if c.pos is not None else None,
+                "position_age_seconds": self._age(now, getattr(c, "position_observed_at", None)),
+                "target_id": c.target,
+                "rest_state": c.rest,
+                "casting": c.casting is not None,
+                "quit_requested": c.quit,
+            }
+        elif operation == "vitals":
+            values = {}
+            for uid, (vitals, stamp) in c.vitals.items():
+                values[str(uid)] = {"hp": vitals[0], "mp": vitals[1],
+                                    "hp_percent": vitals[2], "mp_percent": vitals[3],
+                                    "observed_age_seconds": max(0.0, now - stamp),
+                                    "fresh": now - stamp <= 10.0}
+            result = {"snapshot_at": self.wall_clock(), "members": values,
+                      "freshness_limit_seconds": 10.0}
+        elif operation == "party":
+            result = {"snapshot_at": self.wall_clock(),
+                      "observed_age_seconds": self._age(now, getattr(c, "party_observed_at", None)),
+                      "members": [{"id": uid, "zone": zone, "name": self._name(c, uid),
+                                   "label": c.labels.get(uid)}
+                                  for uid, zone in sorted(c.party.items())]}
+        elif operation == "target":
+            uid = c.target
+            result = {"snapshot_at": self.wall_clock(), "id": uid,
+                      "name": self._name(c, uid) if uid is not None else None,
+                      "zone": c.party.get(uid) if uid is not None else None,
+                      "observed_age_seconds": self._age(now, getattr(c, "party_observed_at", None))}
+        elif operation == "controller_modes":
+            result = {"snapshot_at": self.wall_clock(), "follow": c.follow,
+                      "party_accept": c.accept, "autoheal": c.autoheal,
+                      "autorest": c.autorest, "raise_accept": c.autoraise,
+                      "dead": c.dead, "rest_state": c.rest,
+                      "pending_party_invite": c.invite,
+                      "raise_offer_pending": c.raise_offer is not None}
+        elif operation == "capabilities":
+            result = {"protocol_version": 1,
+                      "capabilities": [self._capability(c, ident, op, description)
+                                       for ident, op, description in CAPABILITY_DEFINITIONS]}
+        elif operation == "recent_events":
+            result = self.journal.read(arguments["after"], arguments["limit"])
+        else:
+            raise ValueError("unsupported read operation")
+        return deepcopy(result)
+
+    @staticmethod
+    def _name(c, uid):
+        raw = c.names.get(uid)
+        if raw is None:
+            return None
+        return raw.decode("ascii", "replace") if isinstance(raw, bytes) else str(raw)
+
+    @staticmethod
+    def _age(now, stamp):
+        return None if stamp is None else max(0.0, now - stamp)
+
+    @staticmethod
+    def _capability(c, ident, operation, description):
+        availability, restrictions = "available", []
+        if operation == "set_follow":
+            if c.dead is None:
+                availability = "unknown"
+                restrictions.append("alive_state_not_observed")
+            elif c.dead:
+                availability = "unavailable"
+                restrictions.append("character_dead")
+        elif operation == "set_party_accept" and c.target is not None:
+            restrictions.append("already_grouped_with_target")
+        elif operation in ("set_autoheal", "set_autorest") and c.target is None:
+            availability = "unavailable"
+            restrictions.append("target_required")
+        elif operation == "set_autoheal" and c.dead is None:
+            availability = "unknown"
+            restrictions.append("alive_state_not_observed")
+        elif operation == "set_autoheal" and c.dead:
+            availability = "unavailable"
+            restrictions.append("character_dead")
+        return {"id": ident, "description": description,
+                "operations": [{"name": operation, "classification": "write",
+                                "argument_schema": {"enabled": {"type": "boolean", "required": True}}}],
+                "availability": availability, "restrictions": restrictions}
+
+    def execute(self, request):
+        op, args, req_id = request.operation, request.arguments, request.request_id
+        if op in READ_OPERATIONS:
+            result = self.snapshot(op, args)
+            self.journal.append("read_completed", req_id, op)
+            return encode_response(req_id, op, accepted=True, result=result, phase="read_completed")
+        if op not in SET_OPERATIONS:
+            self.journal.append("controller_rejected", req_id, op, {"reason": "unsupported_operation"})
+            return encode_response(req_id, op, accepted=False, reason="unsupported_operation")
+        enabled = args["enabled"]
+        method = {
+            "set_follow": self.controls.set_follow,
+            "set_party_accept": self.controls.set_party_accept,
+            "set_autoheal": self.controls.set_autoheal,
+            "set_autorest": self.controls.set_autorest,
+            "set_raise_accept": self.controls.set_raise_accept,
+        }[op]
+        accepted, reason = method(enabled)
+        state = self.snapshot("controller_modes", {})
+        if accepted:
+            self.journal.append("controller_accepted", req_id, op,
+                                {"enabled": enabled, "state": state})
+            return encode_response(req_id, op, accepted=True, result=state,
+                                   phase="controller_accepted", server_confirmation="not_required")
+        self.journal.append("controller_rejected", req_id, op,
+                            {"reason": reason, "state": state})
+        return encode_response(req_id, op, accepted=False, reason=reason, result=state,
+                               phase="controller_rejected", server_confirmation="not_applicable")
+

## Assistant

This is a good separation of responsibilities. `FFXIAdapter` is becoming the boundary between the generic CompAInion control protocol and FFXI-specific state and operations.

There are several things I'd review before considering this integration complete.

## What is correct

- The adapter receives an existing `Controls` instance rather than creating another controller.
- State projection is read-only.
- Operations are explicitly dispatched through an allowlist.
- Read responses now distinguish `read_completed` from controller acceptance.
- Capability descriptions are separated from controller execution.
- Snapshot results are deep-copied.
- Controller acceptance is not misrepresented as server confirmation.

The generic transport remains game-neutral, which is important for supporting other games later.

## Issues to address

### 1. Missing observation timestamps

The adapter references:

```python
getattr(c, "position_observed_at", None)
getattr(c, "party_observed_at", None)
```

But these fields must actually be maintained by `Controls`.

Otherwise, position and party freshness will always be unknown. We need timestamps updated when the corresponding authoritative game observations arrive, not when a snapshot is requested.

### 2. Capability availability is incomplete

`_capability()` currently checks some prerequisites, but not all.

For example:
- `set_autorest` should also account for death.
- `set_raise_accept` should account for whether Raise acceptance is meaningful in the current state.
- `set_follow` should account for whether a valid follow target exists.
- `set_party_accept` should distinguish an existing party from an observed pending invitation.

I would avoid duplicating all controller policy in the adapter. Capability availability should describe known prerequisites, while the controller remains the final authority.

Also, distinguish `unavailable` from `unknown`. Missing observations should not be interpreted as proof that something is impossible.

### 3. Setter return contract

This line assumes every setter returns exactly two values:

```python
accepted, reason = method(enabled)
```

That is reasonable if all five methods implement the same contract. Verify that they do, including rejection reasons and state changes.

### 4. Snapshot consistency

The adapter reads multiple fields directly from `Controls`. Since the event loop owns those fields, this is safe provided `snapshot()` is only called on that thread.

That invariant should be explicitly enforced or tested. The transport must never call `snapshot()` directly.

### 5. Confirmation semantics

One distinction worth preserving:

`server_confirmation="not_required"` is appropriate only for operations that are purely local controller-mode changes.

For `set_follow`, changing the local mode may eventually generate movement packets. We should not imply that the game server has confirmed movement merely because the controller accepted the mode change.

I'd use a consistent distinction between:
- Local controller state accepted.
- Game packet generated.
- Packet transmitted.
- Server behavior observed or confirmed.
- Confirmation unavailable.

## One broader architectural opportunity

This adapter is also where our emote capability can eventually be exposed.

I'd envision a separate capability:

`social.expression.emote`

It would expose available emotes and their semantic descriptions, with an operation such as `perform_emote`. The AI would select an expression based on context and personality; the controller would validate and execute it.

That belongs in a later milestone, not this current control-interface implementation.

## My recommendation

Continue with the integration, but have Codex verify:

1. All five controller setters exist and share the expected return contract.
2. Position and party timestamps are genuinely maintained.
3. Snapshot and execution methods are only invoked on the owner thread.
4. Capability availability does not contradict controller validation.
5. Tests distinguish controller acceptance from actual game execution.

**The most important thing here is that we're building a reusable control substrate, not simply exposing Python methods over a socket.** This adapter is a meaningful step toward that architecture.

## User

The successor now has the five additive setters and source-event timestamps. I’m tightening the integration around them: the adapter will capture and enforce its owner thread, capability responses will distinguish “can change this mode” from “effective for the current game state,” and the event loop will atomically claim or skip each queued item before executing it.

## Assistant

This is the right direction. Both changes address important architectural boundaries.

**1. Owner-thread enforcement**

Capturing the adapter's owner thread and enforcing it is stronger than relying on an architectural convention. It makes accidental cross-thread state access fail explicitly.

I'd expect this invariant:

- `FFXIAdapter` is initialized on the game-loop thread.
- `snapshot()` and `execute()` reject calls from any other thread.
- The socket worker only validates, authenticates, queues, and returns responses.
- Only the owner loop claims and executes queued requests.

**2. Capability semantics**

Separating these concepts is particularly important:

- **Mode controllability:** Can the controller change this setting?
- **Current effectiveness:** Will enabling it actually produce behavior under the current game conditions?

For example, automatic healing might be controllable while ineffective because no valid target is available. That is different from the operation itself being unsupported.

I'd favor explicit fields such as:

```python
{
    "controllable": True,
    "enabled": True,
    "effective": False,
    "effectiveness_reason": "target_required"
}
```

That gives the AI enough information to reason about what it can request versus what the game state currently permits.

**3. Atomic queue claiming**

This is essential. The loop should claim each request before execution, skip cancelled requests, and complete claimed requests with their actual controller result.

One additional test matters: a request cancelled immediately before the loop drains the queue must never execute.

### What I want to see in the next update

- The actual owner-thread enforcement.
- The revised capability schema.
- Queue drain and claim implementation.
- Tests for cross-thread rejection, cancellation races, and capability effectiveness.

This is also a useful foundation for future social capabilities. Emotes, dialogue, gestures, and other expressive actions can eventually use the same capability-discovery and intent-validation model without introducing separate execution architectures.

Continue with this integration. No interaction with the live Hawtsforyou process or game server.

## User

• Edited compainion_control/server.py (+20 -0)
         self._socket_identity = None
+        self._active_client = None
+        self._active_item = None
+        self._active_lock = threading.Lock()
 
    ⋮
         self._stop.set()
+        with self._active_lock:
+            if self._active_item is not None:
+                self._active_item.cancel_if_queued()
+            if self._active_client is not None:
+                try:
+                    self._active_client.shutdown(socket.SHUT_RDWR)
+                except OSError:
+                    pass
+                self._active_client.close()
         if self._socket:
    ⋮
                 continue
+            with self._active_lock:
+                self._active_client = client
             with client:
    ⋮
                     item = QueuedRequest(request)
+                    with self._active_lock:
+                        self._active_item = item
                     try:
    ⋮
                     self.journal.append("rejected", details={"reason": "transport_error"})
+                finally:
+                    with self._active_lock:
+                        self._active_item = None
+                        self._active_client = None

## Assistant

This addresses the shutdown issue I identified, but there is one important concurrency concern to resolve.

### What this improves

- Tracks the active client connection.
- Tracks the active queued request.
- Attempts to cancel an unclaimed request during shutdown.
- Closes the active client to interrupt blocking socket operations.
- Clears active references in `finally`, including on exceptions.

The shutdown path is now explicitly managed rather than relying entirely on socket timeouts.

### Race condition to check

Consider this sequence:

1. The event loop claims a request.
2. The server begins shutting down.
3. `cancel_if_queued()` returns `False` because the request is already claimed.
4. The active client is closed.
5. The event loop executes the request anyway.

That behavior may be acceptable, but it must be intentional. Closing the connection does not cancel a claimed operation.

I recommend documenting the contract:

- **Queued:** shutdown may cancel it.
- **Claimed:** execution proceeds to completion; disconnecting the client does not reverse it.
- **Completed:** result remains in the event journal.

Also verify that `stop()` cannot deadlock against the socket worker's cleanup lock. The active lock should only protect references and short state transitions, never be held while waiting for the event loop.

### One additional concern

`_active_item` is assigned before queue insertion. If insertion fails because the queue is full, shutdown may attempt to cancel an item that was never queued. That is harmless if cancellation is idempotent, but the state should remain clear.

**Verdict:** Good shutdown refinement. Keep it, but make the claimed-request behavior explicit and test it. The next meaningful milestone is the complete queue integration with its race-condition tests.

## User

• Edited compainion_control/server.py (+10 -3)
     def stop(self):
+        """Cancel queued work; claimed work finishes even if its client disconnects.
+
+        Completed outcomes are retained by the journal. The active lock protects
+        only references and is never held while joining or waiting for the loop.
+        """
         self._stop.set()
    ⋮
                     item = QueuedRequest(request)
-                    with self._active_lock:
-                        self._active_item = item
                     try:
-                        self.requests.put_nowait(item)
+                        # Serialize queue insertion with shutdown so an item is
+                        # either not inserted, or visible to stop() for cancel.
+                        with self._active_lock:
+                            self.requests.put_nowait(item)
+                            self._active_item = item
                     except queue.Full:
• Edited compainion_control/ffxi.py (+51 -15)
 import time
+import threading
 
    ⋮
         self.journal = journal
+        self.owner_thread = threading.get_ident()
         self.wall_clock = wall_clock or (lambda: datetime.now(timezone.utc).isoformat())
    ⋮
     def snapshot(self, operation, arguments):
+        self._assert_owner()
         now = self.monotonic()
    ⋮
     def _capability(c, ident, operation, description):
-        availability, restrictions = "available", []
+        enable, effective, restrictions = "available", "no", []
         if operation == "set_follow":
             if c.dead is None:
-                availability = "unknown"
+                enable = "unknown"
+                restrictions.append("alive_state_not_observed")
+            elif c.dead:
+                enable = "unavailable"
+                restrictions.append("character_dead")
+            if getattr(c, "party_observed_at", None) is None:
+                restrictions.append("party_target_not_observed")
+                effective = "unknown"
+            elif c.target is None:
+                enable = "unavailable"
+                restrictions.append("follow_target_unavailable")
+            elif c.visible.get(c.target):
+                effective = "yes"
+            else:
+                restrictions.append("target_position_not_observed")
+        elif operation == "set_party_accept":
+            if c.target is not None:
+                enable = "unavailable"
+                restrictions.append("already_grouped_with_target")
+            effective = "yes" if c.reply_due and c.invite and c.target is None else "no"
+            if effective == "no":
+                restrictions.append("no_observed_pending_invitation")
+        elif operation in ("set_autoheal", "set_autorest"):
+            if c.target is None:
+                enable = "unavailable" if getattr(c, "party_observed_at", None) is not None else "unknown"
+                restrictions.append("target_required" if enable == "unavailable" else "party_target_not_observed")
+            if c.dead is None:
+                enable = "unknown" if enable != "unavailable" else enable
                 restrictions.append("alive_state_not_observed")
             elif c.dead:
-                availability = "unavailable"
+                enable = "unavailable"
                 restrictions.append("character_dead")
-        elif operation == "set_party_accept" and c.target is not None:
-            restrictions.append("already_grouped_with_target")
-        elif operation in ("set_autoheal", "set_autorest") and c.target is None:
-            availability = "unavailable"
-            restrictions.append("target_required")
-        elif operation == "set_autoheal" and c.dead is None:
-            availability = "unknown"
-            restrictions.append("alive_state_not_observed")
-        elif operation == "set_autoheal" and c.dead:
-            availability = "unavailable"
-            restrictions.append("character_dead")
+            if enable == "available":
+                effective = "unknown"  # Existing policy checks run in Controls.tick().
+                restrictions.append("controller_policy_checks_pending")
+        elif operation == "set_raise_accept":
+            if c.dead is None:
+                effective = "unknown"
+                restrictions.append("alive_state_not_observed")
+            elif c.dead is True and c.raise_offer is not None and not c.raise_sent:
+                effective = "yes"
+            else:
+                restrictions.append("no_eligible_pending_raise_offer")
         return {"id": ident, "description": description,
    ⋮
                                 "argument_schema": {"enabled": {"type": "boolean", "required": True}}}],
-                "availability": availability, "restrictions": restrictions}
+                "availability": {"enable": enable, "disable": "available"},
+                "effective_now": effective, "restrictions": list(dict.fromkeys(restrictions))}
 
     def execute(self, request):
+        self._assert_owner()
         op, args, req_id = request.operation, request.arguments, request.request_id
    ⋮
 
+    def _assert_owner(self):
+        if threading.get_ident() != self.owner_thread:
+            raise RuntimeError("FFXI controller access is restricted to its event-loop thread")
+
• Edited psms_ffxi_control_v1.py (+4 -0)
             return False, 'alive_state_not_confirmed'
+        if enabled and not self.target:
+            return False, 'follow_target_unavailable'
         self.preparing = self.hold_for = None
    ⋮
             return False, 'target_required'
+        if enabled and self.dead is not False:
+            return False, 'alive_state_not_confirmed'
         self.autorest = enabled
      Read psms_ffxi_control_v1.py
• Edited psms_ffxi_control_v1.py (+83 -52)
         controls.labels[cid] = name
+        # The socket worker is the sole producer. This visit loop is the sole
+        # consumer and the only thread permitted to access Controls via adapter.
+        control_requests = queue.Queue(maxsize=32)
+        event_journal = EventJournal(capacity=512)
+        control_adapter = FFXIAdapter(controls, event_journal)
+        control_server = UnixControlServer(default_socket_path(), control_requests,
+                                           event_journal).start()
         logged = ready = leaving = False
     ⋮
         print('Waiting for a verified map login…', flush=True)
-        while True:
-            udp.send(request)
-            try:
-                packet = udp.recv(8192)
-            except TimeoutError:
-                raise Failure('No map reply. Check the published UDP port. Session may need to time out.')
-            require(len(packet) >= 49, 'Short map response.')
-            server, seen = struct.unpack_from('<HH', packet)
-            require(seen == seq and server == ((ack+1) & 65535), 'Map sequences out of sync.')
-            raw = unpack_map(codec.transform(packet[28:], True), codes)
-            ack = server
-            seq = (seq + 1) & 65535
-            payload = b''
-            for kind, body in messages(raw):
-                if not leaving:
-                    controls.receive(kind, body, time.monotonic())
-                if kind == 10 and not logged:
-                    require(body[:4] == struct.pack('<I', cid), 'Wrong map character.')
-                    print('MAP LOGIN PASS —', name, flush=True)
-                    logged = True
-                    payload = struct.pack('<BBH8x', 12, 6, seq)
-                elif kind == 8 and logged and not ready and not leaving:
-                    ready = True
-                    deadline = time.monotonic() + seconds if seconds else math.inf
-                    say('ZONE PASS —', name, f'• {seconds}s limit' if seconds else '• no session timer')
-                    if controls.accept:
-                        say('PARTY READY — Exotaru only. Standing still.')
-                    say('Automatic Raise acceptance enabled. KO locks movement.')
-                    say('Autoheal and autorest off. /heal rests. After PARTY PASS use /autorest on for OOM party chat and recovery. /vitals watches HP and MP. /help lists commands. /logout ends the session.')
-                elif kind == 11:
-                    require(body and body[0] == 1, 'Map requested another transition. Stopping.')
-                    udp.send(frame(seq, ack, struct.pack('<BBHHH', 13, 4, seq, 1, 0), codec))
-                    print('LOGOUT reply received and acknowledged.')
-                    require(ready, 'Zone entry unconfirmed.')
-                    return
-            if ready and not leaving and not payload and time.monotonic() < deadline:
-                line = None
-                if sys.stdin.isatty() and select.select([sys.stdin], [], [], 0)[0]:
-                    line = sys.stdin.readline() or '/logout'
-                payload = controls.tick(seq, time.monotonic(), line)
-                if controls.quit:
-                    deadline = 0
-            if time.monotonic() >= deadline:
-                controls.disable_auto()
-                if leaving or not logged:
-                    raise Failure('No confirmed departure. Allow server timeout before reconnecting.')
-                leaving = True
-                deadline = time.monotonic() + 45
-                print('Requesting normal logout…', flush=True)
-                payload = struct.pack('<BBHHH', 0xe7, 4, seq, 1, 1)
-            request = frame(seq, ack, payload, codec)
-            time.sleep(0.25)
+        try:
+            while True:
+                udp.send(request)
+                try:
+                    packet = udp.recv(8192)
+                except TimeoutError:
+                    raise Failure('No map reply. Check the published UDP port. Session may need to time out.')
+                require(len(packet) >= 49, 'Short map response.')
+                server, seen = struct.unpack_from('<HH', packet)
+                require(seen == seq and server == ((ack+1) & 65535), 'Map sequences out of sync.')
+                raw = unpack_map(codec.transform(packet[28:], True), codes)
+                ack = server
+                seq = (seq + 1) & 65535
+                payload = b''
+                for kind, body in messages(raw):
+                    if not leaving:
+                        controls.receive(kind, body, time.monotonic())
+                    if kind == 10 and not logged:
+                        require(body[:4] == struct.pack('<I', cid), 'Wrong map character.')
+                        print('MAP LOGIN PASS —', name, flush=True)
+                        logged = True
+                        payload = struct.pack('<BBH8x', 12, 6, seq)
+                    elif kind == 8 and logged and not ready and not leaving:
+                        ready = True
+                        deadline = time.monotonic() + seconds if seconds else math.inf
+                        say('ZONE PASS —', name, f'• {seconds}s limit' if seconds else '• no session timer')
+                        if controls.accept:
+                            say('PARTY READY — Exotaru only. Standing still.')
+                        say('Automatic Raise acceptance enabled. KO locks movement.')
+                        say('Autoheal and autorest off. /heal rests. After PARTY PASS use /autorest on for OOM party chat and recovery. /vitals watches HP and MP. /help lists commands. /logout ends the session.')
+                    elif kind == 11:
+                        require(body and body[0] == 1, 'Map requested another transition. Stopping.')
+                        udp.send(frame(seq, ack, struct.pack('<BBHHH', 13, 4, seq, 1, 0), codec))
+                        print('LOGOUT reply received and acknowledged.')
+                        require(ready, 'Zone entry unconfirmed.')
+                        return
+                if ready and not leaving and not payload and time.monotonic() < deadline:
+                    # Deterministic tick order: receive() for every server event;
+                    # poll one terminal line; atomically claim/process at most one
+                    # external request; then tick() handles terminal input before
+                    # the existing autonomous controller policies.
+                    line = None
+                    if sys.stdin.isatty() and select.select([sys.stdin], [], [], 0)[0]:
+                        line = sys.stdin.readline() or '/logout'
+                    try:
+                        queued = control_requests.get_nowait()
+                    except queue.Empty:
+                        queued = None
+                    if queued is not None and queued.claim():
+                        try:
+                            queued.complete(control_adapter.execute(queued.request))
+                        except Exception:
+                            event_journal.append('controller_rejected', queued.request.request_id,
+                                                 queued.request.operation,
+                                                 {'reason': 'internal_controller_error'})
+                            from compainion_control.protocol import encode_response
+                            queued.complete(encode_response(queued.request.request_id,
+                                                            queued.request.operation,
+                                                            accepted=False,
+                                                            reason='internal_controller_error',
+                                                            phase='controller_rejected'))
+                    payload = controls.tick(seq, time.monotonic(), line)
+                    if controls.quit:
+                        deadline = 0
+                if time.monotonic() >= deadline:
+                    controls.disable_auto()
+                    if leaving or not logged:
+                        raise Failure('No confirmed departure. Allow server timeout before reconnecting.')
+                    leaving = True
+                    deadline = time.monotonic() + 45
+                    print('Requesting normal logout…', flush=True)
+                    payload = struct.pack('<BBHHH', 0xe7, 4, seq, 1, 1)
+                request = frame(seq, ack, payload, codec)
+                time.sleep(0.25)
+        finally:
+            control_server.stop()
 
• Edited compainion_control/server.py (+3 -2)
-    def __init__(self, path, requests, journal, expected_uid=None):
+    def __init__(self, path, requests, journal, expected_uid=None, request_timeout=30):
    ⋮

## Assistant

This is the first substantial end-to-end integration: the successor now has a transport, adapter, bounded request queue, owner-thread enforcement, and a place in the actual FFXI event loop.

The overall direction is correct, but I see several issues in this diff that should be resolved before testing or considering the interface ready.

## 1. Critical: request processing is conditional on the game loop

The queue is drained only inside:

```python
if ready and not leaving and not payload and time.monotonic() < deadline:
```

That means external requests are not necessarily processed on every loop iteration. In particular, an existing nonempty payload can defer processing, and requests stop being processed during logout.

That may be intentional for some states, but the API should have explicit lifecycle behavior for those conditions. At minimum, process or reject queued requests predictably rather than leaving clients waiting.

## 2. Critical: only one request is processed per iteration

This is a reasonable rate-limiting decision, but it needs to be deliberate.

The game loop sleeps for 250 ms, so the maximum external request throughput is approximately four requests per second, assuming no additional delays.

For v1, that is probably sufficient. Document the limit and test queue saturation.

## 3. Potential shutdown and logout issue

The `finally` block correctly stops the control server when `visit()` exits.

However, requests already claimed by the event loop must finish, while queued requests must be cancelled. The server's shutdown behavior needs to ensure no client is left waiting indefinitely and no queued item can execute after shutdown.

Also, the adapter's owner-thread identity is captured during construction. Confirm that construction occurs on the exact thread executing `visit()`.

## 4. Terminal/API arbitration needs a defined rule

There is a subtle ordering issue:

1. The API request executes.
2. The terminal command is passed to `controls.tick()`.
3. The terminal command may immediately override the API change.

For example, an API `set_follow(true)` can be accepted, then `/stop` can disable follow in the same iteration.

That isn't necessarily wrong. Terminal precedence is a reasonable policy. But the response should not imply that the requested state remains active after the iteration.

I'd explicitly define precedence and test conflicting commands. My preference is to preserve terminal commands as the higher-priority control source.

## 5. Setter validation needs consistency

Two new checks were added:

```python
if enabled and not self.target:
    return False, 'follow_target_unavailable'
```

and:

```python
if enabled and self.dead is not False:
    return False, 'alive_state_not_confirmed'
```

These are sensible safeguards. However, verify all five setters use consistent rules for:
- Enabling versus disabling.
- Unknown character state.
- Missing target or party observations.
- Existing pending operations.
- Repeated requests for the current setting.

Disabling a mode should generally remain possible even when its enabling prerequisites are unavailable.

## 6. Capability schema needs one clarification

The distinction between `availability.enable` and `effective_now` is useful.

But `effective_now` should describe the actual current state, not merely whether an operation is theoretically useful.

For example, automatic healing disabled with a valid target should not be described as currently effective. Consider exposing:

- `enabled`
- `controllable.enable`
- `controllable.disable`
- `effective`
- `effectiveness_reason`

That avoids making the AI infer whether a mode is active from separate fields.

## 7. Important tests before completion

I'd have Codex cover these cases:

| Test | Expected behavior |
|---|---|
| Request from wrong thread | Rejected before controller access |
| Cancelled queue item | Never executed |
| Claimed request during shutdown | Finishes; disconnect does not reverse it |
| Queue full | Explicit rejection |
| Terminal `/stop` conflicts with API follow | Terminal precedence |
| Request during logout | Explicit rejection or cancellation |
| Stale party observation | Capability reports unknown |
| Disable while dead | Allowed where safe |
| Repeated setter request | Predictable idempotent result |

**One particularly important test:** prove that the live process is never contacted by the test suite. Use fake controller instances, fake events, and a fake send boundary.

---

## Overall assessment

<badge color="success">Architecture progressing</badge>

The integration now has the right major components:

- Generic local transport.
- FFXI-specific adapter.
- Event-loop-owned controller access.
- Bounded external request queue.
- Structured event journal.
- Explicit capability descriptions.

I would not add emote execution or additional game actions yet. First get this control interface stable and tested. Once it is, emotes become a straightforward extension of the capability model rather than a separate mechanism.

**Next step:** finish the queue lifecycle and arbitration tests, then inspect the complete diff and run the offline test suite. Do not launch the successor or interact with the existing Hawtsforyou session.

## User

```
• Edited compainion_control/server.py (+3 -2)
 class UnixControlServer:
-    def __init__(self, path, requests, journal, expected_uid=None):
+    def __init__(self, path, requests, journal, expected_uid=None, request_timeout=30):
         self.path = os.fspath(path)
    ⋮
         self.expected_uid = os.getuid() if expected_uid is None else expected_uid
+        self.request_timeout = request_timeout
         self._socket = None
    ⋮
                         continue
-                    if not item.done.wait(30):
+                    if not item.done.wait(self.request_timeout):
                         if item.cancel_if_queued():

```

1. Critical: request processing is conditional on the game loop The queue is drained only inside: if ready and not leaving and not payload and time.monotonic() < deadline:

That means external requests are not necessarily processed on every loop iteration. In particular, an existing nonempty payload can defer processing, and requests stop being processed during logout.



That may be intentional for some states, but the API should have explicit lifecycle behavior for those conditions. At minimum, process or reject queued requests predictably rather than leaving clients waiting. 2. Critical: only one request is processed per iteration This is a reasonable rate-limiting decision, but it needs to be deliberate.



The game loop sleeps for 250 ms, so the maximum external request throughput is approximately four requests per second, assuming no additional delays.



For v1, that is probably sufficient. Document the limit and test queue saturation. 3. Potential shutdown and logout issue The finally block correctly stops the control server when visit() exits.



However, requests already claimed by the event loop must finish, while queued requests must be cancelled. The server's shutdown behavior needs to ensure no client is left waiting indefinitely and no queued item can execute after shutdown.



Also, the adapter's owner-thread identity is captured during construction. Confirm that construction occurs on the exact thread executing visit(). 4. Terminal/API arbitration needs a defined rule There is a subtle ordering issue:

1. The API request executes.
2. The terminal command is passed to controls.tick().
3. The terminal command may immediately override the API change. For example, an API set_follow(true) can be accepted, then /stop can disable follow in the same iteration.

That isn't necessarily wrong. Terminal precedence is a reasonable policy. But the response should not imply that the requested state remains active after the iteration.



I'd explicitly define precedence and test conflicting commands. My preference is to preserve terminal commands as the higher-priority control source. 5. Setter validation needs consistency Two new checks were added: if enabled and not self.target:    return False, 'follow_target_unavailable'



and: if enabled and self.dead is not False:    return False, 'alive_state_not_confirmed'



These are sensible safeguards. However, verify all five setters use consistent rules for:

- Enabling versus disabling.
- Unknown character state.
- Missing target or party observations.
- Existing pending operations.
- Repeated requests for the current setting. Disabling a mode should generally remain possible even when its enabling prerequisites are unavailable.

6. Capability schema needs one clarification The distinction between availability.enable and effective_now is useful.

But effective_now should describe the actual current state, not merely whether an operation is theoretically useful.



For example, automatic healing disabled with a valid target should not be described as currently effective. Consider exposing:

- enabled
- controllable.enable
- controllable.disable
- effective
- effectiveness_reason That avoids making the AI infer whether a mode is active from separate fields.

7. Important tests before completion I'd have Codex cover these cases: Test	Expected behavior Request from wrong thread	Rejected before controller access Cancelled queue item	Never executed Claimed request during shutdown	Finishes; disconnect does not reverse it Queue full	Explicit rejection Terminal /stop conflicts with API follow	Terminal precedence Request during logout	Explicit rejection or cancellation Stale party observation	Capability reports unknown Disable while dead	Allowed where safe Repeated setter request	Predictable idempotent result One particularly important test: prove that the live process is never contacted by the test suite. Use fake controller instances, fake events, and a fake send boundary. Overall assessment Architecture progressing The integration now has the right major components:

- Generic local transport.
- FFXI-specific adapter.
- Event-loop-owned controller access.
- Bounded external request queue.
- Structured event journal.
- Explicit capability descriptions. I would not add emote execution or additional game actions yet. First get this control interface stable and tested. Once it is, emotes become a straightforward extension of the capability model rather than a separate mechanism.

Next step: finish the queue lifecycle and arbitration tests, then inspect the complete diff and run the offline test suite. Do not launch the successor or interact with the existing Hawtsforyou session.





I just wanted to show you what it did before I sent the update

## Assistant

Understood. The `request_timeout` change is a configurable version of the existing 30-second wait. It doesn't change the queue's execution or cancellation semantics.

I'll treat the rest of your message as the review feedback you supplied to Codex, not as a new request to implement those changes.

The next thing I'll evaluate is Codex's response to that feedback, particularly whether it fixes the event-loop processing conditions and clarifies terminal/API precedence.

## User

Edited compainion_control/ffxi.py (+49 -17)
 CAPABILITY_DEFINITIONS = (
-    ("movement.follow", "set_follow", "Independent follow movement."),
-    ("party.invite_acceptance", "set_party_accept", "Accept eligible party invitations."),
-    ("healing.automatic", "set_autoheal", "Existing automatic Cure policy."),
-    ("recovery.automatic", "set_autorest", "Existing automatic recovery policy."),
-    ("resurrection.raise_acceptance", "set_raise_accept", "Existing automatic Raise acceptance."),
+    ("companion.status", "status", "Read current companion status.", "read"),
+    ("companion.vitals", "vitals", "Read observed party vitals.", "read"),
+    ("party.roster", "party", "Read the observed party roster.", "read"),
+    ("party.target", "target", "Read the configured party target.", "read"),
+    ("controller.modes", "controller_modes", "Read controller mode state.", "read"),
+    ("companion.capabilities", "capabilities", "Discover supported operations.", "read"),
+    ("diagnostics.recent_events", "recent_events", "Read retained structured events.", "read"),
+    ("movement.follow", "set_follow", "Independent follow movement.", "write"),
+    ("party.invite_acceptance", "set_party_accept", "Accept eligible party invitations.", "write"),
+    ("healing.automatic", "set_autoheal", "Existing automatic Cure policy.", "write"),
+    ("recovery.automatic", "set_autorest", "Existing automatic recovery policy.", "write"),
+    ("resurrection.raise_acceptance", "set_raise_accept", "Existing automatic Raise acceptance.", "write"),
 )
    ⋮
                       "capabilities": [self._capability(c, ident, op, description)
-                                       for ident, op, description in CAPABILITY_DEFINITIONS]}
+                                       for ident, op, description, _ in CAPABILITY_DEFINITIONS]}
         elif operation == "recent_events":
    ⋮
     def _capability(c, ident, operation, description):
-        enable, effective, restrictions = "available", "no", []
+        enabled, enable, effective, reason = None, "available", "no", None
+        restrictions = []
+        if operation in ("status", "vitals", "party", "target", "controller_modes",
+                         "capabilities", "recent_events"):
+            return {"id": ident, "operations": [{"name": operation,
+                    "classification": "read", "argument_schema": {}}],
+                    "availability": {"read": "available"}, "effective": "yes",
+                    "effectiveness_reason": "read_only_operation", "restrictions": []}
         if operation == "set_follow":
+            enabled = c.follow
             if c.dead is None:
    ⋮
                 restrictions.append("party_target_not_observed")
-                effective = "unknown"
+                if enabled:
+                    effective = "unknown"
+                    reason = "target_observation_missing"
             elif c.target is None:
    ⋮
                 restrictions.append("follow_target_unavailable")
+                reason = "follow_target_unavailable"
             elif c.visible.get(c.target):
-                effective = "yes"
+                effective = "yes" if enabled and c.dead is False else "no"
+                reason = None if effective == "yes" else "follow_disabled_or_character_dead"
             else:
                 restrictions.append("target_position_not_observed")
+                effective = "unknown" if enabled else "no"
+                reason = "target_position_not_observed" if enabled else "follow_disabled"
         elif operation == "set_party_accept":
+            enabled = c.accept
             if c.target is not None:
    ⋮
                 restrictions.append("already_grouped_with_target")
-            effective = "yes" if c.reply_due and c.invite and c.target is None else "no"
+            effective = "yes" if enabled and c.reply_due and c.invite and c.target is None else "no"
             if effective == "no":
                 restrictions.append("no_observed_pending_invitation")
+                reason = "no_eligible_invitation_now" if enabled else "party_acceptance_disabled"
         elif operation in ("set_autoheal", "set_autorest"):
+            enabled = c.autoheal if operation == "set_autoheal" else c.autorest
             if c.target is None:
    ⋮
                 restrictions.append("character_dead")
-            if enable == "available":
-                effective = "unknown"  # Existing policy checks run in Controls.tick().
-                restrictions.append("controller_policy_checks_pending")
+            if not enabled:
+                effective, reason = "no", "mode_disabled"
+            elif c.dead is True or c.target is None:
+                effective, reason = "no", "required_prerequisite_missing"
+            else:
+                effective, reason = "unknown", "controller_policy_checks_owned_by_controls"
+                restrictions.append("controller_policy_checks_owned_by_controls")
         elif operation == "set_raise_accept":
+            enabled = c.autoraise
             if c.dead is None:
    ⋮
                 restrictions.append("alive_state_not_observed")
-            elif c.dead is True and c.raise_offer is not None and not c.raise_sent:
+                reason = "alive_state_not_observed"
+            elif enabled and c.dead is True and c.raise_offer is not None and not c.raise_sent:
                 effective = "yes"
    ⋮
                 restrictions.append("no_eligible_pending_raise_offer")
-        return {"id": ident, "description": description,
+                reason = "raise_acceptance_disabled" if not enabled else "no_eligible_pending_raise_offer"
+        return {"id": ident, "description": description, "enabled": enabled,
                 "operations": [{"name": operation, "classification": "write",
                                 "argument_schema": {"enabled": {"type": "boolean", "required": True}}}],
-                "availability": {"enable": enable, "disable": "available"},
-                "effective_now": effective, "restrictions": list(dict.fromkeys(restrictions))}
+                "controllable": {"enable": enable, "disable": "available"},
+                "effective": effective, "effectiveness_reason": reason,
+                "restrictions": list(dict.fromkeys(restrictions))}

## Assistant

This is a meaningful improvement. Codex has addressed the capability-schema concern by making read operations discoverable alongside write operations and separating mode state from current effectiveness.

### What improved

**1. Complete capability discovery**

The registry now describes all 12 operations:

- Seven read operations.
- Five write operations.

This is important because an AI agent can discover what it can observe as well as what it can control.

**2. Enabled versus effective**

The new fields are much clearer:

| Field | Meaning |
|---|---|
| `enabled` | Whether the controller mode is switched on |
| `controllable.enable` | Whether enabling is currently permitted |
| `controllable.disable` | Whether disabling is permitted |
| `effective` | Whether the mode is currently producing useful behavior |
| `effectiveness_reason` | Why it is or isn't effective |

This is the right conceptual model.

### Issues I'd still flag

**1. Follow capability has a possible inconsistency.**

When `c.dead is None`, the code marks enabling as unknown, but doesn't necessarily make effectiveness unknown when follow is already enabled and the target is visible.

The effective state should not imply certainty about behavior when the character's alive state is unobserved.

**2. Party acceptance needs careful semantics.**

`effective` currently means an eligible invitation is pending and acceptance is enabled. That's reasonable, but it describes an opportunity to act, not necessarily successful acceptance.

I'd document that distinction. The actual invitation response and subsequent roster confirmation remain separate events.

**3. Autoheal and autorest correctly report uncertainty.**

This is a good decision:

```python
effective, reason = "unknown", "controller_policy_checks_owned_by_controls"
```

The adapter should not pretend to know whether the existing controller policy will act without evaluating all its conditions.

**4. Capability metadata should remain consistent.**

The read capabilities have `description`, but the early return currently omits it. Add it so consumers receive the same descriptive field across read and write capabilities.

Also, the fourth tuple field (`read` or `write`) is currently unused except during tuple unpacking. Either use it to drive classification or remove it.

### Overall assessment

<badge color="success">Good architectural refinement</badge>

The capability model is becoming suitable for a general-purpose agent interface rather than a collection of FFXI-specific commands.

One future benefit: an AI could discover that it can observe party membership, change follow behavior, inspect vitals, and eventually express itself through emotes—all through the same discovery mechanism.

For now, I'd keep the scope fixed and finish the current integration. The next update I particularly want to inspect is the event-loop queue lifecycle correction and its tests.

## User

Read ffxi.py
• Edited compainion_control/ffxi.py (+11 -7)
             result = {"protocol_version": 1,
-                      "capabilities": [self._capability(c, ident, op, description)
-                                       for ident, op, description, _ in CAPABILITY_DEFINITIONS]}
+                      "capabilities": [self._capability(c, ident, op, description, classification)
+                                       for ident, op, description, classification in CAPABILITY_DEFINITIONS]}
         elif operation == "recent_events":
    ⋮
     @staticmethod
-    def _capability(c, ident, operation, description):
+    def _capability(c, ident, operation, description, classification):
         enabled, enable, effective, reason = None, "available", "no", None
         restrictions = []
-        if operation in ("status", "vitals", "party", "target", "controller_modes",
-                         "capabilities", "recent_events"):
+        if classification == "read":
             return {"id": ident, "operations": [{"name": operation,
    ⋮
                 reason = "follow_target_unavailable"
+                if enabled and c.dead is None:
+                    effective, reason = "unknown", "alive_state_not_observed"
             elif c.visible.get(c.target):
-                effective = "yes" if enabled and c.dead is False else "no"
-                reason = None if effective == "yes" else "follow_disabled_or_character_dead"
+                if enabled and c.dead is None:
+                    effective, reason = "unknown", "alive_state_not_observed"
+                else:
+                    effective = "yes" if enabled and c.dead is False else "no"
+                    reason = None if effective == "yes" else "follow_disabled_or_character_dead"
             else:

## Assistant

This addresses two of the issues from the previous review.

- **Classification is now data-driven.** The fourth tuple field actually determines whether a capability is read or write.
- **Follow effectiveness accounts for unknown life state.** When follow is enabled but `c.dead is None`, it reports `unknown` rather than incorrectly claiming follow is effective.

One remaining detail: in the `c.target is None` branch, check whether `c.dead is None` should also take precedence over `follow_target_unavailable`. If the target is genuinely absent, that may be the more useful reason; if target availability itself depends on unobserved state, uncertainty should be preserved.

Also, the read-capability early return should include `description`, as noted previously.

**Assessment:** Good incremental correction. No architectural objection. I'd review the resulting complete `_capability()` function and its tests before considering this part finished.

## User

Edited psms_ffxi_control_v1.py (+4 -2)
         if enabled and not self.target:
-            return False, 'follow_target_unavailable'
+            reason = 'follow_target_unavailable' if self.party_observed_at is not None else 'follow_target_not_observed'
+            return False, reason
         self.preparing = self.hold_for = None
    ⋮
         if enabled and not self.target:
-            return False, 'target_required'
+            reason = 'target_required' if self.party_observed_at is not None else 'target_not_observed'
+            return False, reason
         if enabled and self.dead is not False:
      Read psms_ffxi_control_v1.py

One remaining detail: in the c.target is None branch, check whether c.dead is None should also take precedence over follow_target_unavailable. If the target is genuinely absent, that may be the more useful reason; if target availability itself depends on unobserved state, uncertainty should be preserved.

Also, the read-capability early return should include description, as noted previously.

Assessment: Good incremental correction. No architectural objection. I'd review the resulting complete _capability() function and its tests before considering this part finished.

      Ran rg -n "from compainion_control|def visit|queued =|if ready and not leaving" psms_ffxi_control_v1.py && se

## Assistant

This is a useful correction in the controller itself, not just the capability description.

### What changed

Both `set_follow()` and `set_autorest()` now distinguish between:

- `*_unavailable` / `target_required`: party state has been observed, but the target isn't available.
- `*_not_observed`: party state hasn't been observed, so the controller cannot establish whether a target exists.

That distinction matters for an AI agent. **Unknown state should not be silently interpreted as absent state.**

### One thing to verify

`party_observed_at is not None` establishes that an observation occurred, but not that it is still fresh.

Eventually, the controller should distinguish:

- Never observed.
- Recently observed.
- Stale observation.
- Freshly observed target absent.
- Freshly observed target present.

For this milestone, the existing timestamp may be sufficient if freshness is enforced elsewhere. Make sure the adapter and setters use consistent freshness rules.

### Review status

<badge color="success">Good change</badge>

This improves rejection reasons without changing the underlying follow or recovery policies.

The next important evidence is the output from the `rg` inspection and the associated tests. I would specifically check whether external requests can still become stranded when `ready`, `payload`, or `leaving` prevents queue processing.

## User

```
 Edited psms_ffxi_control_v1.py (+42 -18)
 from compainion_control.journal import EventJournal
+from compainion_control.protocol import SET_OPERATIONS, encode_response
 from compainion_control.server import UnixControlServer, default_socket_path
     ⋮
 
+def process_control_request(requests, adapter, journal, *, ready, leaving,
+                            controls_quit, terminal_line):
+    """Claim and finish at most one request; call only on the visit owner thread."""
+    try:
+        item = requests.get_nowait()
+    except queue.Empty:
+        return False
+    # claim() and cancel_if_queued() use the same request lock. A cancelled
+    # queue item is consumed but can never reach adapter/controller execution.
+    if not item.claim():
+        return False
+    request = item.request
+    if not ready:
+        reason = 'companion_not_ready'
+    elif leaving or controls_quit:
+        reason = 'companion_shutting_down'
+    elif terminal_line is not None and request.operation in SET_OPERATIONS:
+        # tick() processes terminal input first. Terminal commands take priority;
+        # reject same-tick API writes so the response cannot describe stale state.
+        reason = 'terminal_command_priority'
+    else:
+        try:
+            item.complete(adapter.execute(request))
+            return True
+        except Exception:
+            reason = 'internal_controller_error'
+    journal.append('controller_rejected', request.request_id, request.operation,
+                   {'reason': reason})
+    item.complete(encode_response(request.request_id, request.operation,
+                                  accepted=False, reason=reason,
+                                  phase='controller_rejected'))
+    return True
+
+
 def visit(port, cid, name, codec, codes, seconds, party_ready=False):
     ⋮
                         return
+                line = None
                 if ready and not leaving and not payload and time.monotonic() < deadline:
     ⋮
                     # the existing autonomous controller policies.
-                    line = None
                     if sys.stdin.isatty() and select.select([sys.stdin], [], [], 0)[0]:
                         line = sys.stdin.readline() or '/logout'
-                    try:
-                        queued = control_requests.get_nowait()
-                    except queue.Empty:
-                        queued = None
-                    if queued is not None and queued.claim():
-                        try:
-                            queued.complete(control_adapter.execute(queued.request))
-                        except Exception:
-                            event_journal.append('controller_rejected', queued.request.request_id,
-                                                 queued.request.operation,
-                                                 {'reason': 'internal_controller_error'})
-                            from compainion_control.protocol import encode_response
-                            queued.complete(encode_response(queued.request.request_id,
-                                                            queued.request.operation,
-                                                            accepted=False,
-                                                            reason='internal_controller_error',
-                                                            phase='controller_rejected'))
                     payload = controls.tick(seq, time.monotonic(), line)
     ⋮
                     payload = struct.pack('<BBHHH', 0xe7, 4, seq, 1, 1)
+                # One request is drained every map-loop iteration, including
+                # iterations carrying output or performing normal logout.
+                process_control_request(control_requests, control_adapter, event_journal,
+                                        ready=ready, leaving=leaving,
+                                        controls_quit=controls.quit,
+                                        terminal_line=line)
                 request = frame(seq, ack, payload, codec)

```

One thing to verify party_observed_at is not None establishes that an observation occurred, but not that it is still fresh.



Eventually, the controller should distinguish:

- Never observed.
- Recently observed.
- Stale observation.
- Freshly observed target absent.
- Freshly observed target present. For this milestone, the existing timestamp may be sufficient if freshness is enforced elsewhere. Make sure the adapter and setters use consistent freshness rules.

## Assistant

This is a substantial improvement. Codex has addressed the most important event-loop issue: external requests are no longer processed only when the loop happens to have no outgoing payload.

### What this fixes

**1. Requests are drained independently of outgoing game traffic.**

Previously, queue processing was conditional on:

```python
ready and not leaving and not payload
```

Now `process_control_request()` runs once per map-loop iteration, including iterations with outgoing payloads and normal logout.

**2. Terminal commands take priority over API writes.**

This is particularly important:

```python
elif terminal_line is not None and request.operation in SET_OPERATIONS:
    reason = 'terminal_command_priority'
```

It prevents an external request from overriding a terminal command in the same iteration. Reads can still execute, which is reasonable.

**3. Cancelled queue entries cannot execute.**

The shared lock between `claim()` and `cancel_if_queued()` preserves the atomic transition. A cancelled item is consumed without reaching the adapter.

**4. Rejections are explicit.**

The new reasons distinguish:

- `companion_not_ready`
- `companion_shutting_down`
- `terminal_command_priority`
- `internal_controller_error`

That gives API clients actionable results instead of ambiguous timeouts.

### Remaining concerns

I see four things worth checking before approving this integration.

1. **Terminal command ordering:** The code calls `controls.tick()` before `process_control_request()`. The comment says terminal input takes priority, and the explicit rejection enforces that for writes. Verify that `controls.quit` is updated by `tick()` before the request is processed. Otherwise, a `/logout` request might not be rejected until the next iteration.

2. **Read requests during shutdown:** All requests are rejected when `leaving` or `controls_quit` is true. That's defensible, but document it as an intentional lifecycle rule.

3. **Queue throughput:** One request per map-loop iteration is a reasonable initial limit. Ensure the queue-full response is explicit and tested. A bounded queue of 32 prevents unbounded accumulation.

4. **Exception handling:** If `adapter.execute()` raises after partially changing controller state, the API reports an internal rejection even though a state change may have occurred. Ideally, setters should validate before mutation and avoid exceptions after committing changes. This is especially important for future operations with side effects.

### Tests I would require

| Test | Expected result |
|---|---|
| Outgoing payload present | Request still processed |
| Companion not ready | Explicit rejection |
| Normal logout | Explicit rejection |
| Terminal `/stop` + API follow enable | Terminal command wins |
| Terminal `/logout` + API write | Shutdown rejection |
| Cancelled queue item | Never executed |
| Queue full | Explicit overload response |
| Claimed request during disconnect | Execution is not silently reversed |
| Wrong-thread execution | Rejected before controller access |

**Assessment:** The event-loop integration is much closer to the intended architecture. The most important invariant remains intact: the socket worker transports requests, but only the controller's owner thread accesses or modifies game state.

I'd next review the complete loop ordering and tests, particularly the `/logout` case and whether the new helper is exercised independently with a fake adapter.
