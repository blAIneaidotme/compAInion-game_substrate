# FFXI Architecture Context (5)

- Conversation ID: `6b27840f-5d58-83e8-9cb7-052a41ac55e6`
- Exported: 2026-12-23T16:55:52.048Z
- Scope: human-visible user/assistant messages on the active conversation branch
- Raw source: matching .raw.json archive containing the complete ChatGPT conversation endpoint response

---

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

## User

I’m adding an explicit 60-second freshness rule for party-derived prerequisites so the adapter and additive setters agree. A stale roster will report unknown and block enabling operations that require a current target; a fresh roster with no target will report unavailable. This does not alter the historical terminal command path.
```
• Edited psms_ffxi_control_v1.py (+29 -7)
 
+    def party_observation_state(self, now=None):
+        if self.party_observed_at is None:
+            return 'never_observed'
+        age = (time.monotonic() if now is None else now) - self.party_observed_at
+        return 'fresh' if 0 <= age <= 60 else 'stale'
+
     # Additive APIs used only by the event-loop adapter. The legacy command()
    ⋮
             return False, 'alive_state_not_confirmed'
+        party_state = self.party_observation_state()
+        if enabled and party_state == 'never_observed':
+            return False, 'follow_target_not_observed'
+        if enabled and party_state == 'stale':
+            return False, 'party_observation_stale'
         if enabled and not self.target:
-            reason = 'follow_target_unavailable' if self.party_observed_at is not None else 'follow_target_not_observed'
-            return False, reason
+            return False, 'follow_target_unavailable'
         self.preparing = self.hold_for = None
    ⋮
             return False, 'enabled_must_be_boolean'
+        if enabled and self.party_observation_state() == 'stale':
+            return False, 'party_observation_stale'
+        if enabled and self.party_observation_state() == 'fresh' and self.target is not None:
+            return False, 'already_grouped_with_target'
         if self.accept == enabled:
             return True, None
-        if enabled and self.target is not None:
-            return False, 'already_grouped_with_target'
         self.accept = enabled
    ⋮
             return False, 'alive_state_not_confirmed'
+        party_state = self.party_observation_state()
+        if party_state == 'never_observed':
+            return False, 'target_not_observed'
+        if party_state == 'stale':
+            return False, 'party_observation_stale'
         if not self.target:
    ⋮
             return True, None
-        if enabled and not self.target:
-            reason = 'target_required' if self.party_observed_at is not None else 'target_not_observed'
-            return False, reason
+        if enabled:
+            party_state = self.party_observation_state()
+            if party_state == 'never_observed':
+                return False, 'target_not_observed'
+            if party_state == 'stale':
+                return False, 'party_observation_stale'
+            if not self.target:
+                return False, 'target_required'
         if enabled and self.dead is not False:
      Ran sed -n '330,420p' psms_ffxi_control_v1.py && sed -n '105,170p' compainion_control/ffxi.py

```

Remaining concerns I see four things worth checking before approving this integration.

1. Terminal command ordering: The code calls controls.tick() before process_control_request(). The comment says terminal input takes priority, and the explicit rejection enforces that for writes. Verify that controls.quit is updated by tick() before the request is processed. Otherwise, a /logout request might not be rejected until the next iteration.
2. Read requests during shutdown: All requests are rejected when leaving or controls_quit is true. That's defensible, but document it as an intentional lifecycle rule.
3. Queue throughput: One request per map-loop iteration is a reasonable initial limit. Ensure the queue-full response is explicit and tested. A bounded queue of 32 prevents unbounded accumulation.
4. Exception handling: If adapter.execute() raises after partially changing controller state, the API reports an internal rejection even though a state change may have occurred. Ideally, setters should validate before mutation and avoid exceptions after committing changes. This is especially important for future operations with side effects. Tests I would require Test	Expected result Outgoing payload present	Request still processed Companion not ready	Explicit rejection Normal logout	Explicit rejection Terminal /stop + API follow enable	Terminal command wins Terminal /logout + API write	Shutdown rejection Cancelled queue item	Never executed Queue full	Explicit overload response Claimed request during disconnect	Execution is not silently reversed Wrong-thread execution	Rejected before controller access Assessment: The event-loop integration is much closer to the intended architecture. The most important invariant remains intact: the socket worker transports requests, but only the controller's owner thread accesses or modifies game state.

I'd next review the complete loop ordering and tests, particularly the /logout case and whether the new helper is exercised independently with a fake adapter.

## Assistant

The 60-second freshness rule is the right direction. It closes an important gap between what the adapter reports and what the controller will actually permit.

There are, however, a few details in this diff worth addressing before treating it as complete.

### 1. Party observation state

The new method establishes a useful three-state model:

- `never_observed`
- `fresh`
- `stale`

The boundary is explicit: an observation is fresh through 60 seconds, inclusive.

```python
return 'fresh' if 0 <= age <= 60 else 'stale'
```

One concern: a negative age is classified as stale. That's a safe default, although it could also indicate a clock-source or timestamp-handling defect. Since this uses monotonic time, that should be investigated rather than silently treated as ordinary staleness.

### 2. Setter behavior

**`set_follow()`**

Good: enabling now requires a fresh party observation and a target. Disabling should remain possible regardless of party freshness.

**`set_party_accept()`**

This deserves closer inspection.

The new check:

```python
if enabled and self.party_observation_state() == 'stale':
```

blocks enabling with stale information. However, it does not block enabling when the roster has never been observed. That may be intentional because accepting invitations can be independent of an established party roster.

The `already_grouped_with_target` check is sensible when the roster is fresh.

**`set_autoheal()`**

The displayed change appears to require a fresh roster even when disabling, depending on where the new checks sit relative to the `if enabled` condition. Verify that disabling remains possible with stale or missing party observations.

**`set_autorest()`**

The new prerequisite checks are appropriately limited to enabling. Confirm that the alive-state check is also limited to enabling; an operator must be able to disable a mode when the character is dead or its state is unknown.

### 3. Adapter consistency

This is the most important remaining check.

The adapter's `_capability()` must use the same 60-second freshness rule as the setters. Otherwise, it could advertise an operation as available while the controller rejects it.

I would expect capability reporting to distinguish:

| Party observation | Target | Enable availability |
|---|---|---|
| Never observed | Unknown | Unknown |
| Stale | Previously present or absent | Unknown |
| Fresh | Present | Available, subject to other prerequisites |
| Fresh | Absent | Unavailable |

The adapter should not independently implement a second, slightly different interpretation of freshness.

### 4. Tests to add

- Freshness at exactly 60 seconds.
- Freshness just beyond 60 seconds.
- Never-observed roster.
- Negative monotonic age.
- Stale roster with previously known target.
- Fresh roster with no target.
- Disabling every mode with stale observations.
- Adapter capability reporting agrees with setter acceptance.

**Assessment:** The policy is sound, and the change improves safety without modifying the historical terminal command path.

I would make one architectural refinement: use `party_observation_state()` as the single source of truth for party freshness throughout the FFXI adapter, rather than duplicating the threshold there. That will prevent the two interfaces from drifting as the controller evolves.

## User

```
• Edited compainion_control/ffxi.py (+27 -11)
         elif operation == "party":
+            party_state = c.party_observation_state(now)
             result = {"snapshot_at": self.wall_clock(),
                       "observed_age_seconds": self._age(now, getattr(c, "party_observed_at", None)),
+                      "observation_state": party_state,
                       "members": [{"id": uid, "zone": zone, "name": self._name(c, uid),
    ⋮
             uid = c.target
+            party_state = c.party_observation_state(now)
             result = {"snapshot_at": self.wall_clock(), "id": uid,
    ⋮
                       "zone": c.party.get(uid) if uid is not None else None,
-                      "observed_age_seconds": self._age(now, getattr(c, "party_observed_at", None))}
+                      "observed_age_seconds": self._age(now, getattr(c, "party_observed_at", None)),
+                      "observation_state": party_state}
         elif operation == "controller_modes":
    ⋮
             enabled = c.follow
+            party_state = c.party_observation_state()
             if c.dead is None:
    ⋮
                 restrictions.append("character_dead")
-            if getattr(c, "party_observed_at", None) is None:
+            if party_state in ("never_observed", "stale"):
                 enable = "unknown" if enable == "available" else enable
-                restrictions.append("party_target_not_observed")
+                restrictions.append("party_target_" + party_state)
                 if enabled:
-                    effective = "unknown"
-                    reason = "target_observation_missing"
+                    effective, reason = "unknown", "party_target_" + party_state
             elif c.target is None:
    ⋮
             enabled = c.accept
-            if c.target is not None:
+            party_state = c.party_observation_state()
+            if party_state == "stale":
+                enable = "unknown"
+                restrictions.append("party_observation_stale")
+            elif party_state == "fresh" and c.target is not None:
                 enable = "unavailable"
                 restrictions.append("already_grouped_with_target")
-            effective = "yes" if enabled and c.reply_due and c.invite and c.target is None else "no"
+            if party_state != "fresh" and enabled:
+                effective = "unknown"
+                reason = "party_state_not_fresh"
+            else:
+                effective = "yes" if enabled and c.reply_due and c.invite and c.target is None else "no"
             if effective == "no":
    ⋮
             enabled = c.autoheal if operation == "set_autoheal" else c.autorest
-            if c.target is None:
-                enable = "unavailable" if getattr(c, "party_observed_at", None) is not None else "unknown"
-                restrictions.append("target_required" if enable == "unavailable" else "party_target_not_observed")
+            party_state = c.party_observation_state()
+            if party_state != "fresh":
+                enable = "unknown"
+                restrictions.append("party_observation_" + party_state)
+            elif c.target is None:
+                enable = "unavailable"
+                restrictions.append("target_required")
             if c.dead is None:
    ⋮
                 effective, reason = "no", "mode_disabled"
-            elif c.dead is True or c.target is None:
+            elif c.dead is True or c.target is None or party_state != "fresh":
                 effective, reason = "no", "required_prerequisite_missing"
• Edited compainion_control/server.py (+6 -0)
                 self._active_client.close()
+        while True:
+            try:
+                item = self.requests.get_nowait()
+            except queue.Empty:
+                break
+            item.cancel_if_queued()
         if self._socket:

```

One concern: a negative age is classified as stale. That's a safe default, although it could also indicate a clock-source or timestamp-handling defect. Since this uses monotonic time, that should be investigated rather than silently treated as ordinary staleness. 2. Setter behavior set_follow()



Good: enabling now requires a fresh party observation and a target. Disabling should remain possible regardless of party freshness.



set_party_accept()



This deserves closer inspection.



The new check: if enabled and self.party_observation_state() == 'stale':



blocks enabling with stale information. However, it does not block enabling when the roster has never been observed. That may be intentional because accepting invitations can be independent of an established party roster.



The already_grouped_with_target check is sensible when the roster is fresh.



set_autoheal()



The displayed change appears to require a fresh roster even when disabling, depending on where the new checks sit relative to the if enabled condition. Verify that disabling remains possible with stale or missing party observations.



set_autorest()



The new prerequisite checks are appropriately limited to enabling. Confirm that the alive-state check is also limited to enabling; an operator must be able to disable a mode when the character is dead or its state is unknown. 3. Adapter consistency This is the most important remaining check.



The adapter's \_capability() must use the same 60-second freshness rule as the setters. Otherwise, it could advertise an operation as available while the controller rejects it.



I would expect capability reporting to distinguish: Party observation	Target	Enable availability Never observed	Unknown	Unknown Stale	Previously present or absent	Unknown Fresh	Present	Available, subject to other prerequisites Fresh	Absent	Unavailable The adapter should not independently implement a second, slightly different interpretation of freshness. 4. Tests to add

- Freshness at exactly 60 seconds.
- Freshness just beyond 60 seconds.
- Never-observed roster.
- Negative monotonic age.
- Stale roster with previously known target.
- Fresh roster with no target.
- Disabling every mode with stale observations.
- Adapter capability reporting agrees with setter acceptance. Assessment: The policy is sound, and the change improves safety without modifying the historical terminal command path.

## Assistant

Two changes here: the adapter now exposes party-observation freshness, and server shutdown now attempts to cancel queued requests. Both are useful, but I see several details to resolve.

### 1. Adapter freshness reporting

<badge color="success">Good direction</badge>

The `party` and `target` snapshots now expose:

- `observation_state`
- `observed_age_seconds`

This is valuable because consumers can distinguish missing information from information that was observed but is no longer trustworthy.

Using `c.party_observation_state(now)` is also the right approach: the adapter delegates freshness policy to the controller.

### 2. Capability logic needs another pass

There are three issues.

**Follow**

The code handles stale and never-observed party state, but check the ordering of the `c.dead is None` and party-state checks. The first applicable restriction should not accidentally hide another prerequisite. Ideally, report all applicable restrictions while assigning one deterministic effectiveness reason.

**Party acceptance**

This condition is important:

```python
if party_state != "fresh" and enabled:
    effective = "unknown"
```

However, `enable` remains `"available"` for `never_observed`. That is consistent with the setter currently allowing it, but stale and never-observed states should have explicitly documented semantics. Party acceptance is different from operations requiring an established target.

**Autoheal/autorest**

There is a possible inconsistency:

```python
elif c.dead is True or c.target is None or party_state != "fresh":
    effective, reason = "no", "required_prerequisite_missing"
```

When the party observation is stale, effectiveness should arguably be `unknown`, not `no`. A previously known target may still exist. The controller cannot establish that the prerequisite is absent.

I'd distinguish:
- Fresh and prerequisite absent → `no`.
- Stale or never observed → `unknown`.
- Fresh and prerequisites present, but autonomous policy hasn't evaluated → `unknown`.

### 3. Server shutdown cancellation

The new drain loop is a good addition:

```python
while True:
    try:
        item = self.requests.get_nowait()
    except queue.Empty:
        break
    item.cancel_if_queued()
```

It attempts to cancel queued work during shutdown without interfering with requests already claimed by the event loop.

Two things to verify:

- The active request is handled consistently with the queue-drain behavior.
- The event loop cannot claim another request after shutdown has begun.

The atomic `claim()`/`cancel_if_queued()` state transition remains essential.

### 4. Tests now needed

I'd add these to the existing test suite:

| Scenario | Expected behavior |
|---|---|
| Party observation exactly 60 seconds old | Fresh |
| Party observation older than 60 seconds | Stale |
| Negative monotonic age | Stale, diagnostic-worthy |
| Stale target for autoheal | Unknown effectiveness |
| Fresh roster without target | Enable unavailable |
| Never-observed roster for party acceptance | Consistent with setter policy |
| Shutdown with queued requests | Queued requests cancelled |
| Shutdown with claimed request | Claimed request completes or is explicitly handled |
| Shutdown racing with claim | Exactly one transition wins |

### Overall assessment

The architecture is progressing in the right direction. The most important principle to preserve is that **unknown is not equivalent to unavailable, and unavailable is not equivalent to disabled**.

Those distinctions will matter considerably when CompAInion has multiple companions, different game adapters, and AI agents making decisions from capability snapshots.

## User

I'm excited. this kind of on the fly refining will make this so much better

## Assistant

That's exactly where this workflow has an advantage. We're refining the actual implementation against architectural requirements as Codex produces it, rather than trying to anticipate every edge case in a design document before writing code.

And the improvements are cumulative:

- **Explicit state semantics:** unknown, stale, unavailable, enabled, effective.
- **Deterministic authority:** AI requests actions; the controller validates and executes them.
- **Observable behavior:** structured events and distinct execution-confirmation stages.
- **Safe concurrency:** socket workers never directly manipulate game state.
- **Reusable architecture:** capabilities describe what an agent can observe and control, not just FFXI commands.

The bigger payoff is that these aren't just fixes for Hawtsforyou. They're foundational patterns for the CompAInion substrate.

As the implementation grows, we'll keep applying the same discipline: inspect the actual change, identify edge cases, refine the smallest necessary piece, and verify it with tests. That lets us evolve the architecture alongside working code instead of getting trapped in planning.

## User

• Edited psms_ffxi_control_v1.py (+5 -0)
 
+    def party_observation_age(self, now=None):
+        if self.party_observed_at is None:
+            return None
+        return (time.monotonic() if now is None else now) - self.party_observed_at
+
     # Additive APIs used only by the event-loop adapter. The legacy command()
      Read ffxi.py
      Read ffxi.py

## Assistant

This is a useful small addition. It separates two concepts that are related but shouldn't be conflated:

- `party_observation_age()` gives the actual elapsed time.
- `party_observation_state()` interprets that age against the 60-second policy.

That gives the adapter access to both a categorical state and the underlying diagnostic measurement.

### One refinement I'd recommend

Make sure `party_observation_state()` delegates to `party_observation_age()` rather than independently calculating the age. For example:

```python
def party_observation_age(self, now=None):
    if self.party_observed_at is None:
        return None
    return (time.monotonic() if now is None else now) - self.party_observed_at

def party_observation_state(self, now=None):
    age = self.party_observation_age(now)
    if age is None:
        return 'never_observed'
    return 'fresh' if 0 <= age <= 60 else 'stale'
```

This makes the age calculation a single source of truth.

**One additional test:** verify that the reported `observed_age_seconds` and `observation_state` agree at the 60-second boundary and immediately beyond it.

The larger benefit is that we're establishing a reusable pattern for CompAInion: observations carry timestamps, freshness policies determine trust, and controllers refuse to treat stale world state as current reality. That distinction will become essential when companions operate in dynamic worlds and coordinate with one another.

## User

• Edited compainion_control/ffxi.py (+9 -3)
                       "observation_state": party_state,
+                      "observation_diagnostic": ("monotonic_clock_regression"
+                          if c.party_observation_age(now) is not None and c.party_observation_age(now) < 0 else None),
                       "members": [{"id": uid, "zone": zone, "name": self._name(c, uid),
    ⋮
                       "observed_age_seconds": self._age(now, getattr(c, "party_observed_at", None)),
-                      "observation_state": party_state}
+                      "observation_state": party_state,
+                      "observation_diagnostic": ("monotonic_clock_regression"
+                          if c.party_observation_age(now) is not None and c.party_observation_age(now) < 0 else None)}
         elif operation == "controller_modes":
    ⋮
     def _age(now, stamp):
-        return None if stamp is None else max(0.0, now - stamp)
+        return None if stamp is None else now - stamp
 
    ⋮
                 effective, reason = "no", "mode_disabled"
-            elif c.dead is True or c.target is None or party_state != "fresh":
+            elif c.dead is True or (party_state == "fresh" and c.target is None):
                 effective, reason = "no", "required_prerequisite_missing"
+            elif party_state != "fresh":
+                effective, reason = "unknown", "party_observation_" + party_state
             else:

One refinement I'd recommend
Make sure party_observation_state() delegates to party_observation_age() rather than independently calculating the age. For example:
def party_observation_age(self, now=None):    if self.party_observed_at is None:        return None    return (time.monotonic() if now is None else now) - self.party_observed_atdef party_observation_state(self, now=None):    age = self.party_observation_age(now)    if age is None:        return 'never_observed'    return 'fresh' if 0 <= age <= 60 else 'stale'
This makes the age calculation a single source of truth.

One additional test: verify that the reported observed_age_seconds and observation_state agree at the 60-second boundary and immediately beyond it.

The larger benefit is that we're establishing a reusable pattern for CompAInion: observations carry timestamps, freshness policies determine trust, and controllers refuse to treat stale world state as current reality. That distinction will become essential when companions operate in dynamic worlds and coordinate with one another.

## Assistant

This is a good correction. Codex has addressed both the clock-regression diagnostic and the distinction between stale information and a genuinely missing prerequisite.

### What improved

**1. Clock regression is now observable.**

The adapter exposes:

```python
"observation_diagnostic": "monotonic_clock_regression"
```

This is preferable to silently clamping negative ages to zero. A negative monotonic age should be treated as an instrumentation or timestamp-integrity problem.

**2. Observation age preserves the actual measurement.**

Changing `_age()` to:

```python
return None if stamp is None else now - stamp
```

means diagnostic consumers can see the negative value rather than receiving misleading data.

**3. Autoheal/autorest effectiveness is more accurate.**

The new distinction is correct:

- Fresh roster, no target: `no`.
- Stale roster: `unknown`.
- Never-observed roster: `unknown`.
- Disabled mode: `no`.

That avoids claiming an unavailable prerequisite when the controller simply lacks trustworthy information.

### One remaining refinement

The diagnostic currently calls `party_observation_age(now)` twice in each expression. Calculate it once and reuse it. This is primarily a consistency and readability improvement.

Also verify that the adapter uses the same supplied `now` for both age and state calculations. Otherwise, a boundary observation could theoretically produce inconsistent results.

### What I'd test now

1. Exactly 60 seconds: fresh.
2. 60 seconds plus a small increment: stale.
3. Negative age: stale with clock-regression diagnostic.
4. Never observed: unknown without clock-regression diagnostic.
5. Stale party state: autoheal/autorest effectiveness unknown.
6. Fresh party state with no target: unavailable for enabling.

**Assessment:** This is becoming a solid observation-trust model. More importantly, it is not just an FFXI implementation detail. The same model can eventually govern NPC perception, world-state memory, social observations, and inter-companion information sharing.

## User

```
• Edited psms_ffxi_control_v1.py (+2 -2)
     def party_observation_state(self, now=None):
-        if self.party_observed_at is None:
+        age = self.party_observation_age(now)
+        if age is None:
             return 'never_observed'
-        age = (time.monotonic() if now is None else now) - self.party_observed_at
         return 'fresh' if 0 <= age <= 60 else 'stale'

```

One remaining refinement The diagnostic currently calls party_observation_age(now) twice in each expression. Calculate it once and reuse it. This is primarily a consistency and readability improvement.



Also verify that the adapter uses the same supplied now for both age and state calculations. Otherwise, a boundary observation could theoretically produce inconsistent results. What I'd test now

1. Exactly 60 seconds: fresh.
2. 60 seconds plus a small increment: stale.
3. Negative age: stale with clock-regression diagnostic.
4. Never observed: unknown without clock-regression diagnostic.
5. Stale party state: autoheal/autorest effectiveness unknown.
6. Fresh party state with no target: unavailable for enabling. Assessment: This is becoming a solid observation-trust model. More importantly, it is not just an FFXI implementation detail. The same model can eventually govern NPC perception, world-state memory, social observations, and inter-companion information sharing.

## Assistant

Good. This completes the single-source-of-truth refinement.

```python
def party_observation_state(self, now=None):
    age = self.party_observation_age(now)
    if age is None:
        return 'never_observed'
    return 'fresh' if 0 <= age <= 60 else 'stale'
```

Now both observation age and observation state derive from the same calculation.

### Review status

<badge color="success">Approved refinement</badge>

The remaining work is verification rather than more design:

- Confirm the adapter calculates age once and reuses it for diagnostics.
- Confirm the same `now` value is passed to both age and state calculations.
- Run the six boundary and prerequisite tests from the previous review.
- Check that disabling modes remains possible with stale observations.

One broader architectural point worth preserving: this is the beginning of a **temporal validity layer** for CompAInion. Eventually, different observations will have different freshness policies. Position might need a much shorter validity window than party membership, while historical social knowledge may remain useful indefinitely but carry a confidence score.

We shouldn't generalize that into the current FFXI implementation prematurely. The 60-second party rule is a good concrete first implementation.

## User

```
• Edited compainion_control/ffxi.py (+11 -9)
             party_state = c.party_observation_state(now)
+            party_age = c.party_observation_age(now)
             result = {"snapshot_at": self.wall_clock(),
-                      "observed_age_seconds": self._age(now, getattr(c, "party_observed_at", None)),
+                      "observed_age_seconds": party_age,
                       "observation_state": party_state,
                       "observation_diagnostic": ("monotonic_clock_regression"
-                          if c.party_observation_age(now) is not None and c.party_observation_age(now) < 0 else None),
+                          if party_age is not None and party_age < 0 else None),
                       "members": [{"id": uid, "zone": zone, "name": self._name(c, uid),
    ⋮
             party_state = c.party_observation_state(now)
+            party_age = c.party_observation_age(now)
             result = {"snapshot_at": self.wall_clock(), "id": uid,
    ⋮
                       "zone": c.party.get(uid) if uid is not None else None,
-                      "observed_age_seconds": self._age(now, getattr(c, "party_observed_at", None)),
+                      "observed_age_seconds": party_age,
                       "observation_state": party_state,
                       "observation_diagnostic": ("monotonic_clock_regression"
-                          if c.party_observation_age(now) is not None and c.party_observation_age(now) < 0 else None)}
+                          if party_age is not None and party_age < 0 else None)}
         elif operation == "controller_modes":
    ⋮
             result = {"protocol_version": 1,
-                      "capabilities": [self._capability(c, ident, op, description, classification)
+                      "capabilities": [self._capability(c, ident, op, description, classification, now)
                                        for ident, op, description, classification in CAPABILITY_DEFINITIONS]}
    ⋮
     @staticmethod
-    def _capability(c, ident, operation, description, classification):
+    def _capability(c, ident, operation, description, classification, now):
         enabled, enable, effective, reason = None, "available", "no", None
    ⋮
             enabled = c.follow
-            party_state = c.party_observation_state()
+            party_state = c.party_observation_state(now)
             if c.dead is None:
    ⋮
             enabled = c.accept
-            party_state = c.party_observation_state()
+            party_state = c.party_observation_state(now)
             if party_state == "stale":
    ⋮
             enabled = c.autoheal if operation == "set_autoheal" else c.autorest
-            party_state = c.party_observation_state()
+            party_state = c.party_observation_state(now)
             if party_state != "fresh":

```

One broader architectural point worth preserving: this is the beginning of a temporal validity layer for CompAInion. Eventually, different observations will have different freshness policies. Position might need a much shorter validity window than party membership, while historical social knowledge may remain useful indefinitely but carry a confidence score.



We shouldn't generalize that into the current FFXI implementation prematurely. The 60-second party rule is a good concrete first implementation.



I’ve kept the current freshness model concrete: a 60-second party observation window in the FFXI controller, with position and vitals retaining their separate source timestamps and freshness handling. I’m moving on to offline tests for the boundaries, setter agreement

## Assistant

This is the right refinement. The adapter now uses the controller's party-observation policy instead of independently reconstructing freshness from `party_observed_at`.

A few specific points:

1. **Age and state consistency:** Both snapshots calculate `party_age` once and use the same `now` for `party_observation_state(now)`. Good.
2. **Clock regression:** Negative age remains visible and produces `monotonic_clock_regression`, rather than being silently clamped.
3. **Capability consistency:** Passing `now` into `_capability()` is important. All capabilities in one snapshot now evaluate against the same temporal reference.
4. **Separation of concerns:** Position and vitals retain their own freshness rules. Party membership uses the controller's 60-second policy.

One minor consideration: `snapshot_at` uses the wall clock, while observation age uses the monotonic clock. That's correct. They measure different things; don't substitute one for the other.

<badge color="success">Approved</badge> **Proceed to offline tests.**

### What I want the test results to establish

- Exactly 60 seconds is fresh; anything beyond it is stale.
- Negative age is stale and diagnostically identified.
- Never observed is distinct from clock regression.
- Capability effectiveness agrees with setter prerequisites.
- A stale observation cannot authorize enabling follow, autoheal, or autorest.
- Disabling an existing mode remains possible even when observations are stale.
- The adapter and controller agree on the same observation state.

The last two are particularly important. A system that refuses unsafe activation but also prevents an operator from disabling a mode under degraded observation is not behaving safely.

The temporal validity layer is a useful future architectural direction, but the current scope is appropriately constrained. Keep the abstraction in mind without introducing a generalized freshness framework before the FFXI implementation demonstrates what it needs.

## User

I’ve kept the current freshness model concrete: a 60-second party observation window in the FFXI controller, with position and vitals retaining their separate source timestamps and freshness handling. I’m moving on to offline tests for the boundaries, setter agreement, owner-thread access, queue races, and terminal precedence.

## Assistant

That is the right test scope. It now covers four distinct correctness areas:

- **Observation trust:** freshness boundaries, clock regression, and never-observed state.
- **Controller integrity:** setter prerequisites, disabling under stale conditions, and owner-thread enforcement.
- **Transport concurrency:** queue cancellation versus claiming, timeout behavior, and shutdown races.
- **Command arbitration:** terminal commands take precedence over API writes without changing existing terminal behavior.

One additional test worth including: **a request claimed immediately before its client disconnects**. The controller must finish processing it exactly once, and the journal must accurately record the outcome. A disconnected client must not cause a claimed operation to execute twice or be silently requeued.

Keep all tests offline with fake events and a fake send boundary. No interaction with the live Hawtsforyou process.

This is a good point to let the test suite expose implementation problems before adding more capabilities.

## User

• Added tests/control/test_control_interface.py (+370 -0)
+import contextlib
+import importlib.util
+import json
+import os
+from pathlib import Path
+import queue
+import socket
+import tempfile
+import threading
+import time
+import unittest
+
+from compainion_control.ffxi import CAPABILITY_DEFINITIONS, FFXIAdapter
+from compainion_control.journal import EventJournal
+from compainion_control.protocol import ProtocolError, Request, encode_response, parse_request
+from compainion_control.server import QueuedRequest, UnixControlServer
+
+ROOT = Path(__file__).resolve().parents[2]
+
+
+def load_script(name, module_name):
+    spec = importlib.util.spec_from_file_location(module_name, ROOT / name)
+    module = importlib.util.module_from_spec(spec)
+    spec.loader.exec_module(module)
+    return module
+
+
+def new_controls(now=100.0):
+    mod = load_script("psms_ffxi_control_v1.py", "controlled_ffxi_test")
+    c = mod.Controls(1)
+    c.dead = False
+    c.party = {1: 10, 2: 10}
+    c.names = {2: b"exotaru"}
+    c.target = 2
+    c.party_observed_at = now
+    c.vitals = {1: ((100, 100, 100, 100), now),
+                2: ((75, 50, 75, 50), now)}
+    c.indices[2] = 4
+    c.visible[2] = ((1.0, 2.0, 3.0), now)
+    return mod, c
+
+
+def response_bytes(raw):
+    return json.loads(raw.decode("utf-8"))
+
+
+def request_frame(request_id="r1", operation="status", arguments=None):
+    envelope = {"protocol": "compainion-control", "version": 1,
+                "request_id": request_id, "operation": operation,
+                "arguments": {} if arguments is None else arguments}
+    return (json.dumps(envelope, separators=(",", ":")) + "\n").encode()
+
+
+class FakePacketSendBoundary:
+    def __init__(self):
+        self.sent = []
+
+    def send(self, packet):
+        self.sent.append(bytes(packet))
+        return len(packet)
+
+
+class ControlInterfaceTests(unittest.TestCase):
+    def test_protocol_is_strict_and_typed(self):
+        request = parse_request(request_frame("x1", "set_follow", {"enabled": True}))
+        self.assertEqual((request.operation, request.arguments["enabled"]), ("set_follow", True))
+        for frame in (
+            request_frame(arguments={"surprise": True}),
+            request_frame(operation="set_follow", arguments={"enabled": 1}),
+            request_frame(operation="set_follow", arguments={"enabled": True, "extra": 1}),
+            request_frame(operation="shell", arguments={"command": "x"}),
+            b'{"protocol":"compainion-control","protocol":"compainion-control"}\n',
+        ):
+            with self.assertRaises(ProtocolError):
+                parse_request(frame.rstrip(b"\n"))
+
+    def test_snapshots_are_copied_and_report_freshness(self):
+        _, c = new_controls(100.0)
+        journal = EventJournal()
+        adapter = FFXIAdapter(c, journal, wall_clock=lambda: "fixed", monotonic=lambda: 105.0)
+        party = adapter.snapshot("party", {})
+        vitals = adapter.snapshot("vitals", {})
+        self.assertEqual(party["observation_state"], "fresh")
+        self.assertEqual(party["observed_age_seconds"], 5.0)
+        self.assertTrue(vitals["members"]["2"]["fresh"])
+        c.party.clear()
+        c.vitals[2] = ((0, 0, 0, 0), 105.0)
+        self.assertEqual(len(party["members"]), 2)
+        self.assertEqual(vitals["members"]["2"]["hp"], 75)
+        self.assertTrue(c.watch_vitals is False)
+
+    def test_party_observation_boundary_and_diagnostic(self):
+        _, c = new_controls(40.0)
+        self.assertEqual(c.party_observation_age(100.0), 60.0)
+        self.assertEqual(c.party_observation_state(100.0), "fresh")
+        c.party_observed_at = 39.999
+        self.assertGreater(c.party_observation_age(100.0), 60.0)
+        self.assertEqual(c.party_observation_state(100.0), "stale")
+        c.party_observed_at = 101.0
+        self.assertLess(c.party_observation_age(100.0), 0)
+        self.assertEqual(c.party_observation_state(100.0), "stale")
+        adapter = FFXIAdapter(c, EventJournal(), monotonic=lambda: 100.0)
+        snapshot = adapter.snapshot("party", {})
+        self.assertEqual(snapshot["observation_state"], "stale")
+        self.assertEqual(snapshot["observation_diagnostic"], "monotonic_clock_regression")
+        c.party_observed_at = None
+        self.assertEqual(c.party_observation_state(100.0), "never_observed")
+        snapshot = adapter.snapshot("target", {})
+        self.assertIsNone(snapshot["observation_diagnostic"])
+
+    def test_independent_setters_and_disable_under_unknown_or_stale_state(self):
+        _, c = new_controls()
+        c.accept = False
+        self.assertEqual(c.set_follow(True), (True, None))
+        self.assertTrue(c.follow)
+        self.assertFalse(c.accept)
+        self.assertEqual(c.set_party_accept(True), (False, "already_grouped_with_target"))
+        self.assertFalse(c.accept)
+        c.target = None
+        self.assertEqual(c.set_party_accept(True), (True, None))
+        c.party_observed_at = None
+        c.follow = True
+        self.assertEqual(c.set_follow(False), (True, None))
+        c.autoheal = True
+        c.autorest = True
+        c.dead = None
+        c.party_observed_at = -100.0
+        self.assertEqual(c.set_autoheal(False), (True, None))
+        self.assertEqual(c.set_autorest(False), (True, None))
+        self.assertEqual(c.set_raise_accept(False), (True, None))
+
+    def test_autoheal_disable_preserves_active_cast_and_cancels_preparation(self):
+        _, c = new_controls()
+        c.autoheal = True
+        c.auto_pending = True
+        c.preparing = 2
+        self.assertEqual(c.set_autoheal(False), (True, None))
+        self.assertFalse(c.autoheal)
+        self.assertFalse(c.auto_pending)
+        self.assertIsNone(c.preparing)
+        c.autoheal = True
+        c.casting = (2, 99.0)
+        self.assertEqual(c.set_autoheal(False), (True, None))
+        self.assertFalse(c.autoheal)
+        self.assertEqual(c.casting, (2, 99.0))
+
+    def test_autorest_does_not_turn_manual_rest_into_auto_cycle(self):
+        _, c = new_controls()
+        c.rest = "resting"
+        c.auto_cycle = False
+        self.assertEqual(c.set_autorest(False), (True, None))
+        self.assertFalse(c.auto_cycle)
+        self.assertEqual(c.rest, "resting")
+        c.autorest = True
+        c.dead = True
+        self.assertEqual(c.set_autorest(False), (True, None))
+
+    def test_raise_mode_and_offer_are_separate_from_confirmation(self):
+        _, c = new_controls()
+        self.assertEqual(c.set_raise_accept(False), (True, None))
+        c.dead, c.raise_offer = True, 5
+        self.assertEqual(c.accept_raise(2), b"")
+        self.assertEqual(c.set_raise_accept(True), (True, None))
+        packet = c.accept_raise(2)
+        self.assertTrue(packet)
+        self.assertTrue(c.raise_sent)
+        self.assertEqual(c.set_raise_accept(False), (True, None))
+        self.assertTrue(c.raise_sent)  # a mode toggle cannot retract a sent packet
+
+    def test_legacy_terminal_commands_keep_baseline_behavior(self):
+        historical = load_script("psms_ffxi_cast_retry_v3.py", "historical_ffxi_test")
+        successor = load_script("psms_ffxi_control_v1.py", "successor_cli_test")
+        for command in ("follow", "party", "stop", "autoheal off", "autorest off"):
+            old, new = historical.Controls(1), successor.Controls(1)
+            old.dead = new.dead = False
+            old.target = new.target = None
+            with contextlib.redirect_stdout(open(os.devnull, "w")):
+                old_payload = old.command(command, 7, 10.0)
+                new_payload = new.command(command, 7, 10.0)
+            self.assertEqual(old_payload, new_payload, command)
+            for field in ("follow", "accept", "autoheal", "autorest", "invite", "watch_vitals"):
+                self.assertEqual(getattr(old, field), getattr(new, field), (command, field))
+
+    def test_capabilities_expose_enabled_controllability_and_effectiveness(self):
+        _, c = new_controls(40.0)
+        journal = EventJournal()
+        adapter = FFXIAdapter(c, journal, monotonic=lambda: 100.0)
+        capabilities = adapter.snapshot("capabilities", {})["capabilities"]
+        self.assertEqual(len(capabilities), len(CAPABILITY_DEFINITIONS))
+        by_id = {cap["id"]: cap for cap in capabilities}
+        heal = by_id["healing.automatic"]
+        self.assertFalse(heal["enabled"])
+        self.assertEqual(heal["effective"], "no")
+        self.assertEqual(heal["controllable"]["enable"], "available")
+        c.autoheal = True
+        c.party_observed_at = 39.0
+        capabilities = adapter.snapshot("capabilities", {})["capabilities"]
+        heal = {cap["id"]: cap for cap in capabilities}["healing.automatic"]
+        self.assertEqual(heal["effective"], "unknown")
+        self.assertEqual(heal["effectiveness_reason"], "party_observation_stale")
+        c.party_observed_at = 100.0
+        c.target = None
+        capabilities = adapter.snapshot("capabilities", {})["capabilities"]
+        follow = {cap["id"]: cap for cap in capabilities}["movement.follow"]
+        self.assertEqual(follow["controllable"]["enable"], "unavailable")
+        self.assertTrue(all("description" in cap for cap in capabilities))
+
+    def test_adapter_rejects_cross_thread_snapshot_and_execution(self):
+        _, c = new_controls()
+        adapter = FFXIAdapter(c, EventJournal())
+        errors = []
+
+        def call():
+            for operation in (lambda: adapter.snapshot("status", {}),
+                              lambda: adapter.execute(Request("x", "set_follow", {"enabled": True}))):
+                try:
+                    operation()
+                except RuntimeError as exc:
+                    errors.append(str(exc))
+
+        thread = threading.Thread(target=call)
+        thread.start()
+        thread.join()
+        self.assertEqual(len(errors), 2)
+        self.assertFalse(c.follow)
+
+    def test_journal_is_deep_copied_bounded_and_incremental(self):
+        journal = EventJournal(capacity=2)
+        details = {"nested": {"value": 1}}
+        event = journal.append("requested", details=details)
+        details["nested"]["value"] = 2
+        event["details"]["nested"]["value"] = 3
+        journal.append("controller_accepted")
+        journal.append("server_confirmed")
+        page = journal.read(after=0, limit=1)
+        self.assertTrue(page["truncated"])
+        self.assertEqual(page["events"][0]["type"], "controller_accepted")
+        page["events"][0]["details"]["new"] = True
+        self.assertNotIn("new", journal.read(after=1, limit=1)["events"][0]["details"])
+        with self.assertRaises(TypeError):
+            journal.append("bad", details={"opaque": object()})
+
+    def test_event_loop_claim_skips_cancelled_and_terminal_wins(self):
+        mod, c = new_controls()
+        journal = EventJournal()
+        adapter = FFXIAdapter(c, journal)
+        q = queue.Queue(maxsize=32)
+        cancelled = QueuedRequest(Request("cancelled", "set_follow", {"enabled": True}))
+        self.assertTrue(cancelled.cancel_if_queued())
+        q.put(cancelled)
+        self.assertFalse(mod.process_control_request(q, adapter, journal, ready=True,
+                                                     leaving=False, controls_quit=False,
+                                                     terminal_line=None))
+        self.assertFalse(c.follow)
+        terminal = QueuedRequest(Request("conflict", "set_follow", {"enabled": True}))
+        q.put(terminal)
+        self.assertTrue(mod.process_control_request(q, adapter, journal, ready=True,
+                                                    leaving=False, controls_quit=False,
+                                                    terminal_line="/stop"))
+        self.assertEqual(response_bytes(terminal.response)["rejection_reason"],
+                         "terminal_command_priority")
+        self.assertFalse(c.follow)
+        logout = QueuedRequest(Request("logout", "set_follow", {"enabled": True}))
+        q.put(logout)
+        mod.process_control_request(q, adapter, journal, ready=True, leaving=False,
+                                    controls_quit=True, terminal_line="/logout")
+        self.assertEqual(response_bytes(logout.response)["rejection_reason"],
+                         "companion_shutting_down")
+        not_ready = QueuedRequest(Request("early", "status", {}))
+        q.put(not_ready)
+        mod.process_control_request(q, adapter, journal, ready=False, leaving=False,
+                                    controls_quit=False, terminal_line=None)
+        self.assertEqual(response_bytes(not_ready.response)["rejection_reason"],
+                         "companion_not_ready")
+
+    def test_claim_cancel_race_is_atomic(self):
+        for _ in range(50):
+            item = QueuedRequest(Request("race", "status", {}))
+            gate = threading.Barrier(3)
+            outcome = []
+
+            def claimant():
+                gate.wait()
+                outcome.append(item.claim())
+
+            def canceller():
+                gate.wait()
+                outcome.append(item.cancel_if_queued())
+
+            a = threading.Thread(target=claimant)
+            b = threading.Thread(target=canceller)
+            a.start(); b.start(); gate.wait(); a.join(); b.join()
+            self.assertEqual(sum(outcome), 1)
+
+    def test_socket_queue_full_and_preclaim_timeout_never_execute(self):
+        with tempfile.TemporaryDirectory() as directory:
+            os.chmod(directory, 0o700)
+            journal = EventJournal()
+            q = queue.Queue(maxsize=1)
+            q.put(QueuedRequest(Request("occupied", "status", {})))
+            server = UnixControlServer(Path(directory) / "control.sock", q, journal,
+                                       request_timeout=0.05).start()
+            try:
+                with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
+                    client.connect(server.path)
+                    client.sendall(request_frame("full", "status"))
+                    reply = response_bytes(client.recv(4096))
+                self.assertEqual(reply["rejection_reason"], "request_queue_full")
+            finally:
+                server.stop()
+
+        with tempfile.TemporaryDirectory() as directory:
+            os.chmod(directory, 0o700)
+            journal = EventJournal()
+            q = queue.Queue(maxsize=1)
+            server = UnixControlServer(Path(directory) / "control.sock", q, journal,
+                                       request_timeout=0.05).start()
+            try:
+                with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
+                    client.settimeout(2)
+                    client.connect(server.path)
+                    client.sendall(request_frame("cancel", "set_follow", {"enabled": True}))
+                    item = q.get(timeout=1)
+                    reply = response_bytes(client.recv(4096))
+                self.assertEqual(reply["rejection_reason"], "event_loop_queue_timeout")
+                self.assertFalse(item.claim())
+            finally:
+                server.stop()
+
+    def test_claimed_request_survives_disconnect_and_completes_once(self):
+        with tempfile.TemporaryDirectory() as directory:
+            os.chmod(directory, 0o700)
+            journal = EventJournal()
+            q = queue.Queue(maxsize=1)
+            server = UnixControlServer(Path(directory) / "control.sock", q, journal,
+                                       request_timeout=5).start()
+            client = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
+            client.connect(server.path)
+            client.sendall(request_frame("claimed", "set_raise_accept", {"enabled": False}))
+            item = q.get(timeout=1)
+            self.assertTrue(item.claim())
+            client.close()
+            stop = threading.Thread(target=server.stop)
+            stop.start()
+            item.complete(encode_response("claimed", "set_raise_accept", accepted=True,
+                                          result={"raise_accept": False},
+                                          phase="controller_accepted",
+                                          server_confirmation="not_required"))
+            journal.append("controller_accepted", "claimed", "set_raise_accept",
+                           {"enabled": False})
+            stop.join(timeout=3)
+            self.assertFalse(stop.is_alive())
+            self.assertFalse(item.cancel_if_queued())
+            self.assertEqual(item._state, "complete")
+            self.assertEqual(journal.read()["events"][0]["type"], "controller_accepted")
+
+    def test_mode_response_distinguishes_local_acceptance_from_server_confirmation(self):
+        _, c = new_controls()
+        adapter = FFXIAdapter(c, EventJournal())
+        packet_boundary = FakePacketSendBoundary()
+        response = response_bytes(adapter.execute(Request("mode1", "set_raise_accept",
+                                                          {"enabled": False})))
+        self.assertEqual(response["phase"], "controller_accepted")
+        self.assertEqual(response["server_confirmation"], "not_required")
+        self.assertEqual(packet_boundary.sent, [])
+
+
+if __name__ == "__main__":
+    unittest.main()
+

## Assistant

This is a substantial first test suite. The coverage is well aligned with the architecture: it tests not only individual operations, but also the boundaries between transport, controller ownership, observation trust, and server confirmation.

I would keep the overall direction, but I see several things worth checking before treating these tests as acceptance evidence.

## Review findings

### 1. Potentially incorrect party-acceptance test

In `test_independent_setters_and_disable_under_unknown_or_stale_state`:

```python
self.assertEqual(c.set_party_accept(True), (False, "already_grouped_with_target"))
```

This is valid only if the fixture's party membership actually satisfies the controller's grouping condition. Verify that the fixture represents the intended real-world state, rather than merely relying on its dictionary contents.

### 2. The claimed-disconnect test has a concurrency weakness

The test manually claims the request, disconnects the client, then calls `server.stop()` on another thread. It completes the request afterward.

That tests the state machine, but it doesn't fully establish that the server handles a real disconnect while a request is claimed and the event loop is processing it.

I'd retain this test and eventually add an integration-style test with a controlled event-loop worker.

### 3. Queue race test is useful but incomplete

The 50-iteration claim/cancel race verifies mutual exclusion:

```python
self.assertEqual(sum(outcome), 1)
```

Good. Also verify the resulting state:

- Claim wins → `claimed`, not cancelled.
- Cancellation wins → `cancelled`, completion event set.
- A cancelled request cannot be completed as though it were claimed.

### 4. Terminal compatibility coverage is narrow

The test compares several commands between historical and successor controllers. Good approach.

However, it doesn't yet cover every meaningful terminal interaction, particularly `/logout`, pending party acceptance, and active healing state. These can be added if the initial suite exposes regressions.

### 5. Missing explicit freshness tests

The boundary test is good. I would still add direct capability checks for:

- `autorest` effectiveness with stale observations.
- `follow` effectiveness with stale observations.
- Fresh observation with missing target.
- Never-observed state with autoheal/autorest enabled.

The setter tests and capability tests should independently establish their respective contracts.

## One architectural issue to watch

The test:

```python
self.assertEqual(response["phase"], "controller_accepted")
self.assertEqual(response["server_confirmation"], "not_required")
```

is useful because it demonstrates that a mode toggle is a local controller-state operation, not a game-server action.

Preserve that distinction throughout the interface. A future action such as an emote or Cure will need a different lifecycle, including packet generation, local transmission, and whatever server-side confirmation is actually available.

## Overall assessment

<badge color="success">Strong initial coverage</badge>

The suite is testing the right things. I would not add more features yet. First run it, inspect failures, and then run the full existing test suite to detect regressions outside the new interface.

One additional check: make sure the test suite never imports or starts the live companion process. Loading the successor module and constructing `Controls` objects is appropriate; invoking its game connection or `visit()` path is not.

The next useful Codex update is the actual test output and any corrections it makes—not another round of speculative test additions.

## User

The first offline test run found two things to correct: the Raise test was calling the low-level accept method despite auto acceptance being disabled, and the sandbox blocked Unix-socket binding. I’m correcting the test to exercise the real `tick()` policy path, strengthening the claim/cancel state assertions, and then I’ll request permission for the isolated local-socket tests if the sandbox still blocks them.
```
• Edited tests/control/test_control_interface.py (+12 -2)
         c.dead, c.raise_offer = True, 5
-        self.assertEqual(c.accept_raise(2), b"")
+        self.assertEqual(c.tick(2, time.monotonic()), b"")
         self.assertEqual(c.set_raise_accept(True), (True, None))
-        packet = c.accept_raise(2)
+        packet = c.tick(2, time.monotonic())
         self.assertTrue(packet)
    ⋮
             self.assertEqual(sum(outcome), 1)
+            if outcome[0]:
+                self.assertEqual(item._state, "claimed")
+                self.assertFalse(item.done.is_set())
+                self.assertFalse(item.cancel_if_queued())
+            else:
+                self.assertEqual(item._state, "cancelled")
+                self.assertTrue(item.done.is_set())
+                self.assertFalse(item.claim())
+                with self.assertRaises(RuntimeError):
+                    item.complete(b"never")
 
      Ran python3 -m unittest discover -s tests/control -v (exit 1)

```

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
