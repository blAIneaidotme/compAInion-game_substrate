# FFXI Controller Traceability Audit

For the controlled successor and LandSandBoat see [OPEN-059 movement evidence](#open-059-movement-evidence). The original audit below is retained for historical comparison.

**Original scope:** Source-level audit for the local control interface. No runtime validation was performed. No process was started or contacted.

The live Hawtsforyou process was previously observed running from `/home/deck/Downloads/psms_ffxi_cast_retry_v3.py`, a path that no longer exists. The repository file of the same name is therefore a source candidate, not evidence of the running process's exact code.

## Source files examined

All 15 Python iterations in the repository were inspected for controller presence, state, commands, event handling, and loop integration. Relevant implementation differences are:

| Source | Source-level contents and differences |
| --- | --- |
| [`psms_ffxi.py`](../psms_ffxi.py) | Login and lobby test; no `Controls` class or map-control loop. |
| [`psms_ffxi_select.py`](../psms_ffxi_select.py) | Adds character selection and ownership check before map handoff; still no `Controls` class or zone controller. |
| [`psms_ffxi_world.py`](../psms_ffxi_world.py) | Has a basic UDP zone `visit()` loop but no `Controls` class or interactive controller. |
| [`psms_ffxi_console.py`](../psms_ffxi_console.py) | Early controller for emotes, party acceptance, follow, stop, and logout. No vitals, healing, recovery, or Raise controller state. |
| [`psms_ffxi_console_live.py`](../psms_ffxi_console_live.py) | Same basic control surface as `console.py`; changes sequence wrap and session duration handling. It does not add independent mode setters. |
| [`psms_ffxi_party.py`](../psms_ffxi_party.py) | Adds explicit party-ready startup and deferred invite response (`reply_due`); follow and party acceptance remain coupled in terminal commands. |
| [`psms_ffxi_run.py`](../psms_ffxi_run.py) | Adds a richer movement trail, tracking diagnostics, and movement timing over `party.py`; no vitals or healing/recovery. |
| [`psms_ffxi_vitals.py`](../psms_ffxi_vitals.py) | Adds party HP/MP observation and terminal display to the movement controller. It does not add autoheal or rest/recovery. |
| [`psms_ffxi_hold.py`](../psms_ffxi_hold.py) | Adds manual Cure, cast-result parsing, pre-cast positioning, and follow hold/resume. It does not include the later autoheal, rest, and Raise features. |
| [`psms_ffxi_rest.py`](../psms_ffxi_rest.py) | Adds autoheal, autorest, rest state, and recovery behavior to Cure/follow/vitals. It does not include the later death/Raise state machine. |
| [`psms_ffxi_resume.py`](../psms_ffxi_resume.py) | Has Cure/autoheal/follow/vitals, but omits the rest/autorest and death/Raise subsystems found in the recovery line. Its name does not make it a superset. |
| [`psms_ffxi_baseline_v1.py`](../psms_ffxi_baseline_v1.py) | Full recovery and Raise implementation before the later recovery/range refinements. |
| [`psms_ffxi_raise.py`](../psms_ffxi_raise.py) | Byte-for-byte identical to `baseline_v1.py`; despite its name, it is not a distinct Raise-only change. |
| [`psms_ffxi_recovery_v2.py`](../psms_ffxi_recovery_v2.py) | Retains recovery and Raise, and changes recovery completion/timeout conditions and adds `rest` as a manual rest alias relative to `baseline_v1.py`. |
| [`psms_ffxi_cast_retry_v3.py`](../psms_ffxi_cast_retry_v3.py) | Builds on recovery v2's features and adds range-rejection tracking, fresh-position gating after range rejection, and retention of autoheal for selected transient cast errors. Its seven-second unconfirmed-cast path still explicitly says no retry is sent. |

### Feature baseline recommendation

Among the repository versions reviewed, `psms_ffxi_cast_retry_v3.py` is the broadest source-level feature baseline: it contains follow/party, vitals, Cure/autoheal, rest/autorest, Raise/death handling, and the later range-rejection behavior. This is a source comparison only. It does not prove runtime compatibility, and it does not prove equivalence with the missing Downloads copy used by the live process. Implementation should select and identify this repository revision explicitly before making a controlled successor; it must not claim to recover or modify the live process's code.

## `Controls` state and loop ownership

In `cast_retry_v3.py`, `Controls` is constructed inside `visit()` (lines 1008–1015). The same `visit()` loop receives map messages and calls `controls.receive()` (1032–1034), polls terminal stdin and calls `controls.tick()` (1054–1059), frames the resulting payload and sends it through the existing UDP socket (1069–1070). The source therefore gives a single current owner thread for controller state and the FFXI connection.

State is split across fields, not a public model:

- Party/identity: `party`, `names`, `labels`, `indices`, `target`, `accept`, `invite`, `reply_due`.
- Location/follow: `pos`, `direction`, `walk`, `visible`, `trail`, `follow`, `lock`, `preparing`, `hold_for`.
- Vitals/healing: `vitals` (value tuple plus monotonic timestamp), `watch_vitals`, `autoheal`, `auto_pending`, `cure_ready`, `last_request`, `last_success`, `range_rejected`, `cure_wait_reason`, `low_mp`, `casting`.
- Rest/recovery: `rest`, `autorest`, `auto_cycle`, `wake`, `announced`, `last_oom`, `danger`, `quiet_since`, `rest_at`, `pose`, `poses`, `logout_after_rest`.
- Death/Raise: `dead`, `raise_offer`, `raise_sent`, `autoraise`.
- Diagnostics/lifecycle: `state`, `trace`, `report_at`, `sample`, `interval`, `speed`, `pending_point`, `sent`, `quit`.

`state` is just the last text passed through `status()` to suppress repeated terminal messages. `say()` prints to stdout. There is no structured status API, event buffer, recent-event query, or capability registry in the source. `trail` is movement history, not a controller event journal.

## Operation traceability matrix

For “can avoid changing decision logic,” **yes** means an adapter/API can expose or call existing state/behavior while leaving controller policies unchanged. New typed setters or result instrumentation may still be necessary. A result that is only a local mode change is not a game-server confirmation.

| Operation | Existing state and handling | Inputs and validation | Decision-logic impact / additive API | Confirmation, invalid or unavailable behavior | Proposed unit test |
| --- | --- | --- | --- | --- | --- |
| `status` (read) | No status getter. Relevant fields include `dead`, `rest`, `casting`, `follow`, `target`, `lock`, `state`, and position/vitals timestamps. `status()` only emits a deduplicated string ([source](../psms_ffxi_cast_retry_v3.py#L317), [#L330](../psms_ffxi_cast_retry_v3.py#L330)). | No arguments. Build a copied snapshot on the loop thread; identify missing or stale inputs instead of presenting them as current. | **Yes.** Add an FFXI snapshot method; no new controller policy. | Locally report snapshot time and partial/unavailable fields. There is no server-confirmation meaning for a read. Current `state` alone is insufficient. | Populate `Controls` fields, snapshot, mutate source fields afterward, and assert the returned copy and freshness markers do not change. |
| `vitals` (read) | `observe()` stores `(hp, mp, hpp, mpp)` and timestamp after validating party/member IDs and indices; `show_vitals()` formats them ([source](../psms_ffxi_cast_retry_v3.py#L351), [#L361](../psms_ffxi_cast_retry_v3.py#L361)). `0xdd`/`0xdf` route through `observe()` in `receive()` (547–548). | No arguments for whole-party read, or a typed member ID if single-member reads are allowed. Never toggle `watch_vitals` for a read operation. Preserve timestamps and missing/unavailable distinctions. | **Yes.** Snapshot existing data. No healing policy change. | No game confirmation for the query. Return missing/stale when a member has not been observed or its cache was removed on invalid index/roster change. | Assert observed values/timestamps are returned; invalid index and party removal clear a member; read does not change `watch_vitals`. |
| `party` (read) | `party` maps IDs to zone; `names`, `labels`, `indices`, `target`, `accept`, `invite`, and `reply_due` are updated by `receive()` for `0xc8`, `0xdd`, `0xdc`, and `membership()` ([source](../psms_ffxi_cast_retry_v3.py#L335), [#L535](../psms_ffxi_cast_retry_v3.py#L535)). | No arguments. Return a snapshot, not a raw packet or mutable dictionaries. | **Yes.** Add snapshot projection only. | Roster data is server-observed through `0xc8`; there is no dedicated query request. Before roster/name events, report incomplete/empty data rather than inferring party membership. | Feed a roster/name sequence into `receive()` and assert snapshot membership and zone; then remove a member and assert stale vitals are absent. |
| `target` (read) | `target` is derived by `membership()` from a non-self party member whose lower-case name is exactly `exotaru` and whose party zone matches the companion's ([source](../psms_ffxi_cast_retry_v3.py#L335)). | No arguments. Return current target ID/name/zone or null and observed freshness. | **Yes.** Read projection only. Source does not provide a target-selection operation. | If roster or name is unavailable, return null/unknown. Do not treat absence as a request failure or invent another target. | Test target appears only after both roster and name data meet `membership()` conditions, and clears after roster removal. |
| `controller_modes` (read) | Existing flags include `follow`, `accept`, `autoheal`, `autorest`, `autoraise`, plus internal `invite`, `auto_cycle`, and `watch_vitals` ([source](../psms_ffxi_cast_retry_v3.py#L292), [#L311](../psms_ffxi_cast_retry_v3.py#L311), [#L318](../psms_ffxi_cast_retry_v3.py#L318), [#L328](../psms_ffxi_cast_retry_v3.py#L328)). Events can change flags independently of client requests. | No arguments. Separate user-facing capabilities from internal transient state in the response. | **Yes.** Snapshot only. | Local controller state is the result; no server confirmation. Report automatic transitions (for example, follow paused on a position update or death) as current state. | Assert mode snapshot and that event handlers changing a mode are reflected in the next loop snapshot. |
| `recent_events` (read) | No retained event collection. `say()` prints; `state` retains only the latest deduplicated status string. | Proposed `limit` integer with a strict upper bound and optional cursor; validate both. | **No, not from retained state.** Add structured event recording and a bounded ring or cursor store. Logging only at transport ingress is insufficient; controller and server-result transitions must be recorded too. | Until recorder exists, operation is unsupported. Do not reconstruct event history from terminal output. | Record a sequence across requested/rejected/executed/confirmed and verify order, cursor, truncation, and that secret/raw packet data are excluded. |
| `capability_discovery` (read) | No capability registry, schemas, availability API, or discovery command exists. Some source conditions are encoded in command/controller branches ([source](../psms_ffxi_cast_retry_v3.py#L655), [#L738](../psms_ffxi_cast_retry_v3.py#L738)). | No arguments or a bounded requested capability-ID list. Response needs protocol version, IDs, operations, schemas, read/write, availability, and restrictions. | **No, not accurately from current source alone.** Add static adapter declarations plus event-loop-produced dynamic availability. Do not duplicate the controller's decision policy in transport. | Only adapter-declared operations can be `supported`; availability should include an explicit reason or be `unknown`, never guessed from command names. | Assert game-neutral schema validity and adapter metadata; vary target/dead/rest state and check dynamic availability/reason changes from controller-owned checks. |
| `set_follow` (write) | `follow` shares state with `accept`. Terminal `party`/`follow` sets `accept = not target`, clears `preparing`/`hold_for`, sets `follow`, and resets trail; `/stop` disables `follow`, `accept`, and `invite` ([source](../psms_ffxi_cast_retry_v3.py#L802), [#L822](../psms_ffxi_cast_retry_v3.py#L822)). Death, zoning/position update, and long trail jump also set follow off (389–408, 581–590, `step()` around 975). | Required boolean `enabled`; reject extra args and non-booleans. Controller may reject enabling while dead or report accepted-but-not-moving when target/position is unavailable, with a clear reason/state. | **No with existing command paths.** Add independent loop-only setter that updates follow bookkeeping (including trail/hold state) without changing `accept`. Keep legacy `/follow` and `/stop` code behavior. | Local mode change is immediately observable; position packets are sent on ticks, but source has no per-request follow ACK. Server-originated own-position updates (`kind 10`) are not correlated to a follow request. | Toggle follow while party acceptance is on/off; assert only follow and its required trail/hold bookkeeping change; test death/zone/jump transitions still disable it. |
| `set_party_accept` (write) | Current `accept` flag is set by `party_ready` or jointly in `command()` with follow. `receive(0xdc)` records an invite and `tick()` sends accept/decline; receiving `0xc8` roster and `membership()` establishes target ([source](../psms_ffxi_cast_retry_v3.py#L557), [#L876](../psms_ffxi_cast_retry_v3.py#L876)). | Required boolean. If already grouped/targeted, define explicit accepted-but-inactive or reject with reason; don't silently change follow. Disabling while an invite is pending causes current `tick()` condition to decline it. | **No.** Add independent setter and explicit pending-invite behavior. Preserve `/party`, `/follow`, and `/stop` semantics. | A roster showing the expected member is evidence of party membership after an acceptance, not an explicit reply ACK. No roster means pending/unknown, not confirmed. | Change acceptance with follow fixed; simulate invite + disable before `reply_due`; verify correct decline behavior and no follow changes; simulate accepted roster and verify membership. |
| `set_autoheal` (write) | `autoheal` is enabled by terminal command only with a target; it also turns on `watch_vitals`. `disable_auto()` turns it off and cancels `auto_pending`/`preparing`, but does not clear an active `casting` ([source](../psms_ffxi_cast_retry_v3.py#L611), [#L778](../psms_ffxi_cast_retry_v3.py#L778)). `needs_cure()`/`request_cure()` contain target, health, MP, range, lock, and recast checks (619–686). | Required boolean. Enabling without the configured target currently prints a message and leaves mode off. Avoid transport-side reimplementation of cure prerequisites. | Existing behavior can be called only with a result gap (`command()` returns `b''` for both rejection and state-only success). Add a typed setter returning accepted/rejected/reason while reusing existing checks/bookkeeping; do not change heal policy. | Mode state is locally observable. Any Cure started later has separate send/result lifecycle. Turning off does not cancel an already active cast. | With fake state, enable with/without target, disable during `preparing`, and disable during `casting`; assert flags and existing cast state exactly. |
| `set_autorest` (write) | `autorest` on requires a target, sets `quiet_since`, and enables `watch_vitals`; off clears the mode. `rest_tick()` decides OOM alert/rest/stand and uses `auto_cycle` to distinguish automatic rest ([source](../psms_ffxi_cast_retry_v3.py#L487), [#L753](../psms_ffxi_cast_retry_v3.py#L753)). | Required boolean. Enabling without target is rejected by existing command behavior. State-dependent start-rest checks must remain in `rest_tick()`/`camp()`. | Add typed setter to preserve timestamp/watch bookkeeping and return structured decision. No policy changes. | Mode change itself is local. If automatic rest is already active, setting off makes `rest_tick()` request stand; rest end is observed separately. Manual rest is not the same as an auto-cycle. | Toggle on/off with and without target; off during `auto_cycle` resting requests stand; off during manual rest does not silently claim a stand occurred. |
| `set_raise_accept` (write) | `autoraise` defaults true. While dead, `tick()` calls `accept_raise()` if an offer exists; `receive(0xf9)` stores offer index. `raise_sent` prevents duplicate acceptance. `raiseaccept` is a retry command, not a mode setter ([source](../psms_ffxi_cast_retry_v3.py#L410), [#L537](../psms_ffxi_cast_retry_v3.py#L537), [#L861](../psms_ffxi_cast_retry_v3.py#L861)). | Required boolean. Must report no pending offer/dead state separately from changing the mode. Turning off cannot undo an already generated/sent packet. | **No.** Add setter for `autoraise` with explicit behavior for an already pending offer; do not change automatic/manual Raise policy beyond the mode gate. | Source has no direct Raise-accept ACK. `observe()` seeing own HP become nonzero after dead state causes `RESURRECTION CONFIRMED`; this confirms recovery, not packet acceptance itself. No timed unknown outcome is retained. | Verify mode on/off, no-offer/dead preconditions, no duplicate send while `raise_sent`, and HP-restored outcome correlation without asserting acceptance before HP changes. |
| `supported_command` (write) | `command(line, seq, now)` parses terminal strings and usually returns only packet bytes or `b''`; `b''` conflates rejected operations and successful local mode changes. It emits human text rather than structured reasons. Commands include Cure, Raise retry, emotes, rest/stand, toggles, party/follow/stop, vitals display, track, and logout ([source](../psms_ffxi_cast_retry_v3.py#L738)). | Use a finite command-ID registry and typed argument schema. Never forward arbitrary strings. Unknown IDs reject at the adapter with an explicit reason before calling `Controls`. Controller state preconditions remain evaluated on the loop. | **Not reliably with current return contract.** Add a typed dispatch/result method or refactor behind the legacy command wrapper so existing terminal behavior stays the same. Return `accepted`, reason, optional internal action ID/payload availability, and resulting mode state. | Distinguish controller rejection, no-packet local execution, packet sent, matching server result, and timeout/unknown. Existing Cure has result parsing; other commands differ (see confirmation section). | Unknown ID/extra arg rejection; valid and invalid state cases for each registered ID; assert existing CLI parser behavior and outputs remain unchanged. |

## Independent capabilities and state transitions

### Follow versus party acceptance

The source proves these are separate fields but not separate terminal operations. The `party`/`follow` handler sets both (`accept = not target`, `follow = cmd == 'follow'`); `/stop` disables both plus a pending invite. `membership()` clears acceptance/invite after Exotaru becomes target. A positional update for this character disables follow and resets movement state. `step()` also disables follow after a detected target trail jump. Therefore setting a Boolean is not a complete setter contract: follow needs trail/hold bookkeeping, while party acceptance needs defined behavior for an already pending invite and for an already joined party.

### Autoheal and Cure lifecycle

`autoheal on` requires `target`, enables vitals watch, resets low-MP/wait tracking, and leaves `needs_cure()` to decide when to act. `autoheal off` uses `disable_auto()`, which cancels an automatic preparation but leaves an active cast alone. Cure validation can reject for cast/recast, party/target, zone/lock, spawn/index, range/position, target HP, or MP conditions. `request_cure()` can first return a positioning packet and set `preparing`; on a later tick it requests the Cure and sets `casting` before the outbound payload has actually been sent.

`cast_retry_v3.py` treats several server messages specially: range-related messages store a rejection time and require a newer visible-position update before the next autoheal attempt; selected transient messages retain autoheal after a five-second cooldown. Other mapped errors disable it. A matching successful `0x28` battle result updates `last_success`; an unconfirmed seven-second timeout finishes the cast, disables autoheal, and prints “No retry sent.” This timeout is not evidence that the server rejected the cast.

### Autorest, death, and Raise

`autorest` is a policy flag; `rest` is a state machine (`idle`, `starting`, `resting`, `standing`, `unknown`). `camp()` sets local pending state and returns the rest/stand payload. A self `0x37` activity event with pose 33 sets resting; a subsequent non-33 event while resting/standing/unknown sets idle. Pending start/stand that remains unresolved past six seconds becomes `unknown` and disables autorest. When an automatic rest is underway, disabling autorest makes `rest_tick()` request stand; it does not mean the character has already stood.

Death is derived from self vitals reaching zero. `death_state()` turns follow off, clears Cure/preparation and rest-cycle state, and resets movement. The source does not track a “weakened” state or apply a special weakened rule. It sets `autoraise=True` initially; an offer is recognized on `0xf9`, and acceptance is emitted only when dead, an offer index exists, and `raise_sent` is false. Manual `raiseaccept` clears `raise_sent` before retrying. Becoming alive from vitals clears the offer/sent state and logs resurrection. Notably, the death branch does not set `autorest=False` or `autoheal=False`; dead-state `tick()` suppresses normal actions, but those mode values can remain set.

### Terminal and external writes

All current `receive()` and terminal `command()` handling happens on the `visit()` loop thread. Terminal input is polled before `Controls.tick()` and the current `tick()` can return early after a packet-producing command. An external request queue must be drained on that same thread and define arbitration with a simultaneous terminal line. The existing class comment says one command per map tick; the new API must preserve deterministic ordering rather than allowing a socket worker to mutate state concurrently or accidentally process competing writes in the same tick.

## Action confirmation evidence

| Action | Existing source evidence | What can be reported honestly |
| --- | --- | --- |
| Cure | `request_cure()` marks `casting` and returns a cast payload. `cast_result()` handles mapped `0x29` errors and a matching `0x28` battle result. Message 7 logs recovered HP; other matching result messages are logged as healing unconfirmed. `tick()` times out after seven seconds with no retry. | `controller_accepted` before send; `executed` only after the existing event loop's `udp.send()` succeeds; `server_confirmed` for the matching successful battle result; mapped server failure for a matching `0x29`; otherwise `confirmation_unknown` on timeout. Do not claim acceptance from “CURE REQUEST” output alone. |
| Follow movement | `tick()`/`step()` creates position payloads; `visit()` sends frames. `receive()` updates `pos` from server map messages, but there is no follow request ID or movement-specific acknowledgement. | Mode accepted locally; packet sent can be recorded at `udp.send()`; no per-request server confirmation. A later server-originated position update is observed state, not attributable proof that a given follow request succeeded. |
| Rest/recovery | `camp()` sets `starting`/`standing` and returns a payload. Self `0x37` pose events confirm resting or end rest. Six-second unresolved state becomes `unknown`. Recovery alerts return a party-chat payload but there is no specific chat-delivery confirmation in this controller. | Rest start/end can be server-observed through the pose event; pending rest/stand can become unknown. OOM message submission has no controller-level server confirmation. Autorest mode itself is local. |
| Raise acceptance | `accept_raise()` sets `raise_sent` and returns an action payload. Self HP transitioning from dead to alive is detected by `observe()` and logged as resurrection. | Packet transmission is reportable separately. HP restoration confirms recovery, not Raise packet acceptance. No explicit acceptance ACK or timeout/rejection handling exists. |
| Party invitation acceptance | `0xdc` records an invite and sets `reply_due`; `tick()` sends accept/decline and clears `accept`/`invite`. Later `0xc8` roster plus name data drives `membership()` and `target`. | Sent acceptance is not confirmed until roster state shows membership. If that roster does not arrive, current code has no correlated failure reason or request timeout. |
| Emote (potential supported command) | `command()` stores `sent`; `receive(0x5a)` with matching actor/emote number logs `SERVER CONFIRMED`. After six seconds `tick()` logs no confirmation. | This has an explicit result match for that emote, although the existing logging still needs structured request correlation. |

`udp.send()` success is only local transmission, not proof of server execution. Only the source events above can be mapped to server-observed outcomes. The current implementation does not retain these outcomes as queryable events.

## Capability discovery proposal

No current source declares capabilities. The generic response should describe adapter-declared operations without encoding FFXI packet names into the transport:

```json
{
  "protocol_version": 1,
  "capabilities": [{
    "id": "movement.follow",
    "operations": [{
      "name": "set_enabled",
      "classification": "write",
      "argument_schema": {"enabled": {"type": "boolean", "required": true}}
    }],
    "available_now": true,
    "restrictions": [],
    "unavailable_reason": null
  }]
}
```

`id`, operation name, argument schema, classification, availability, restrictions, and protocol version are generic. The FFXI adapter can declare IDs such as `party.invite_acceptance`, `healing.automatic`, `recovery.automatic`, and `resurrection.offer_acceptance`, along with FFXI-specific prerequisites. Static support must come from a registry; dynamic availability/reason must be produced from the event-loop-owned state and existing controller checks. If the adapter cannot state availability accurately without duplicating a decision, return `unknown` or an explicit restriction rather than inventing certainty.

## Minimum viable interface

The source audit supports this first functional milestone:

1. Read status and vitals as loop-thread snapshots, including timestamps and unknown/stale markers.
2. Independently enable/disable follow and party acceptance, and enable/disable autoheal and autorest. Add loop-only setters with explicit results; do not route independent operations through the coupled legacy aliases.
3. Provide a small allowlisted `supported_command` registry only for commands whose controller decision and result lifecycle can be represented. A Cure request is a plausible first action because `cast_result()` handles server results; Raise acceptance needs additional ambiguity handling. Keep arbitrary text unavailable.
4. Return controller acceptance/rejection and reason, record packet execution when the existing send succeeds, and report server confirmation only from a matching source event. Add structured event retention so later results can be retrieved by request ID.
5. Reject unsupported or malformed operations with a protocol-level error before they enter the controller queue. State-dependent invalidity is decided by the controller on the event-loop thread and returned with the resulting state.

`party`, `target`, and `controller_modes` are low-cost snapshot operations from retained fields and fit this milestone. `capability_discovery` needs a new registry but is small and can accompany the first protocol version. `recent_events` requires the event recorder and is needed if a client must retrieve confirmations after the initial response; it cannot be implemented from current retained state.

## Event-loop integration points

In the selected source candidate, the only safe controller boundary is `visit()`:

1. The existing loop receives/decrypts the map packet and calls `controls.receive()`.
2. The loop handles `Controls` and terminal input; the adapter must process read snapshots and typed writes here, not in a socket worker.
3. `Controls.tick()` remains responsible for decisions and returning any controller payload.
4. The existing loop frames and sends that payload; action execution logging can observe successful send without exposing the UDP socket to the adapter.
5. Later `receive()` events update the same `Controls`; a result hook can correlate matching confirmations and append structured events.

Exact queue arbitration with stdin and one-command-per-tick behavior must be decided before coding. Socket I/O may be on a worker, but that worker must only authenticate/validate, enqueue typed data, and deliver responses; it must never read controller fields or call action methods.

## Additive APIs required

1. **Independent capability setters:** `set_follow(enabled)`, `set_party_accept(enabled)`, `set_autoheal(enabled)`, `set_autorest(enabled)`, and `set_raise_accept(enabled)`, all called only on the event-loop thread. They must perform bookkeeping and report structured acceptance/rejection. Existing terminal handlers remain behaviorally unchanged.
2. **Typed command dispatch result:** a finite operation ID to controller handler mapping returning accepted/rejected, reason, resulting state, and whether a controller action payload was produced. Preserve the existing terminal command wrapper and outputs.
3. **Snapshot projection:** immutable/copy snapshots for status, vitals, party, target, and modes, with freshness and availability markers.
4. **Structured event recorder:** append/ring records for request, authorization, controller decision, outbound-send success, and matched server outcome. Existing `say()` output cannot substitute.
5. **Capability registry/provider:** game-neutral metadata plus FFXI adapter restrictions and event-loop-derived availability.

These additions can leave healing, movement, recovery, and Raise decision policies intact. They cannot be implemented as plain Boolean assignment alone because current handlers maintain trail/preparation, invite, vitals-watch, cooldown, and pending-action state.

## Unit-test plan

Tests should use a fake controller/event source and fake send boundary; they must not connect to LandSandBoat or start a companion process.

- Read snapshots: known/missing/stale vitals, party membership changes, target appearance/removal, status when `state` is empty or only a terminal status string, and no mutation from reads.
- Independent setters: all combinations of follow and party acceptance; preserve legacy `/follow`/`/stop`; follow changes while casting; pending invite disabled before `reply_due`; target joined; dead/zone/trail-jump forced transitions.
- Autoheal: enable with/without target; cancel `preparing`; disable during active `casting`; all current Cure prerequisites and existing retry gates remain delegated to `Controls`.
- Autorest: enable prerequisite; manual rest versus `auto_cycle`; disabling while automatic rest triggers stand request; pose confirmation and six-second unknown timeout.
- Raise: default/on/off mode; no offer; pending offer; no duplicate while `raise_sent`; disabling after packet generation; HP-restored result; no invented acceptance ACK.
- Supported commands: strict allowlist/schema, unknown command, wrong/extra argument, each controller-state rejection reason, payload/no-payload distinction, legacy terminal behavior.
- Action lifecycle: request accepted, controller rejected, payload generated, send success/failure, matching and nonmatching server events, timeouts to unknown, and request-ID correlation. Test packet-send success without falsely marking server-confirmed.
- Event/capability surfaces: recent-event ordering/retention/cursors and redaction; capability schema validity and dynamic availability from fake controller states.
- Event-loop ownership: assert all `Controls` reads/writes occur on the owner thread; simultaneous terminal/socket ingress follows the explicitly chosen arbitration rule.

## Unresolved implementation decisions

- The live process's Downloads source identity remains unknown; the approved repository baseline for this successor is `psms_ffxi_cast_retry_v3.py`.
- Per-agent identity, credentials, and read/write scopes beyond same-UID Unix peer credentials remain undecided.
- `supported_command` identifiers and all direct action operations remain deferred. Cure, emotes, rest/stand, and manual Raise are not exposed by this v1 protocol.
- Party invitation and Raise outcomes have no correlated server acknowledgment in the source; a later action API needs an explicit correlation and timeout design.
- The event journal is volatile, holds 512 records, and uses exclusive `after` cursors with a 1–100 result limit. Persistence and rotation are not implemented.
- Vitals freshness is currently 10 seconds, party freshness 60 seconds, and follow target-position freshness 3 seconds. Other status/target fields do not have separate cutoffs yet.

## OPEN-059 movement evidence

Source review on 2026-12-22 for the [formation capability matrix and adapter contracts](../PROJECT_DIRECTION_AND_PROGRESS.md#formation-adapter-capabilities). The preceding audit describes an earlier controller. This section uses CGS `f8d41bb255cfa9db9fcebfd2472e573aff822df2` and LandSandBoat `38d0a402d071d927b8c7ef8ef3a90c7d1667cdcc`. Line references apply to those revisions. No deployed revision or live behavior was verified.

### Native Trust evidence

LandSandBoat paths below start at `src/map/`. TC denotes `ai/controllers/trust_controller.cpp`, AI denotes `ai/ai_container.cpp`, PF denotes `ai/helpers/pathfind/pathfind.cpp` and Lua denotes `lua/lua_base_entity.cpp`.

**T1 · Owner and reference.** Each `TYPE_TRUST` gets its own `CAIContainer`, `CTrustController` and `CPathFind` (`entities/trust_entity.cpp:51–68`). `CZoneEntities::ZoneServer → trustTick → CAIContainer::Tick` runs each Trust separately (`zone_entities.cpp:1899–1914,2037–2049`). AI 480–524 advances a generic path only without a controller. With an enabled controller it calls that controller. `CTrustController::Tick` returns on a missing master and despawns on master charm. It chooses noncombat follow for a NON_COMBAT Trust with engaged master, otherwise combat for an engaged Trust, otherwise roaming if alive (TC 102–138).

`GetPartyPosition` scans the current master's `PTrusts` by ID. First and missing entries both yield zero. `DoRoamTick` chooses the master at zero and the preceding active Trust otherwise (TC 390–392,688–700). Removal compacts the vector. Zoning clears Trusts (`entities/char_entity.cpp:1116–1143`, `packets/c2s/0x05e_maprect.cpp:160`). Bind by current master, spawn and zone. The [F1 insertion and ordering trace](ffxi-trust-live-validation.md#native-execution-path) explains why party display indices cannot substitute for this vector.

**T2 · Roaming and navigation.** TC 393–444, `ai/controllers/trust_controller.h:53–56` and `src/common/utils.h:90–101` use 3D gaps. The first Trust holds at 1–2 yalms inclusive, later ones at 1.5–3.5. In band the controller clears an active path. Below it, a projected separation goal at radius 2 or 3.5 needs `ValidPosition` and successful `PathTo` before `FollowPath`. Above it, under 9 yalms it tries `PathAround` with stop-short radius 1.5 or 3. Failure or 9–30 inclusive permits direct `StepTo` at positive speed. Above 30 it uses `WarpTo`. A new tick reevaluates the gap. These branches provide neither absolute slot assignment nor a guarantee of collision-free travel.

- PF 85–99,119–158,209–238,433–487 calls `NavPathBuilder::findPath` with hitbox clearance. An already-near start and a failed route can both return false. `ai/helpers/pathfind/path_builder.cpp:37–89` can substitute nearby endpoints or starts. `navmesh/detour_navmesh.cpp:323–419,483–504` searches polygons and can produce partial routes. `navmesh/null_navmesh.cpp:24–42` accepts validity but supplies no route. A cached validity check alone cannot establish reachability.
- `FollowPath` consumes waypoints with a movement budget. `AtPoint` uses 0.1 yalm normally or stop-short plus 0.2 at the final ranged point. `GetDestination` can report the eventual chunk target. A failed or stalled continuation can fall through `FinishedPath` to `onPathComplete` (PF 253–391,568–603,694–760, `ai/helpers/pathfind/entity_path_owner.cpp:109–117`). Compare actual `loc.p` with the requested and resolved endpoints. Neither a completion hook nor an empty path proves arrival at the intended slot.

**T3 · Interruption and resumption.** `DoRoamTick` can call `Internal_Engage` and still execute its movement block that tick. Successful attack initialization clears the path. Recovery checks follow movement in the same function (TC 356–392,446–472, AI 189–224, `ai/states/attack_state.cpp:52–71`). A replacement movement branch must preserve recovery and recheck engagement.

- `DoCombatTick` returns early for magic or ranged state. With a target it gates new positioning on `CanFollowPath` and positive speed. `TrustDistance` selects melee pursuit, distance repositioning or other role behavior. `Declump` can sidestep. A separate `!m_InTransit` branch can advance a path **outside** that gate before gambits (TC 140–265,475–558). `DoNonCombatTick` uses guarded predecessor selection, 3-yalm following and sidestepping below 1 yalm. It can advance an existing path and gates gambits on no active path (TC 268–353). Neither noncombat nor roaming applies the full combat movement gate.
- `Ability → Internal_Ability → CAbilityState` checks recast and state eligibility (TC 562–576, AI 316–326). AI 433–435 requires both state change and path permission when a state exists. `ai/states/ability_state.cpp:187–190,204–243,352–355` allows path permission but state change requires completion. `ai/states/mobskill_state.cpp:383–391` denies both. There is no uniform freeze for every action.
- AI 396–417,521–563,610–613 updates states after controller dispatch, restores a suspended state or goes idle and cleans up the finished state. Master disengagement clears the battle target via TC 153–156 and AI 260–269. Attack completion calls `OnDisengage`, clearing path and attack animation (`ai/states/attack_state.cpp:73–79,128–134`, `entities/mob_entity.cpp:1508–1526`, `entities/battle_entity.cpp:3586–3597`). A later eligible tick selects roaming again. No previous external goal is restored.

**T4 · Server-side access and cancellation.** Lua 3461–3471,11876–11893,16802–16819 exposes pose, party with Trusts and master. Lua 2181–2200,2209–2273,20764–20773 exposes `pathTo` for non-PCs (defaults to run plus script, discards success), `pathThrough` (queues supplied points) and `isFollowingPath`. `follow` and `unfollow` require `TYPE_MOB` (2395–2436). `setPos` writes location directly (3589–3636,3686). These are server script facilities. No CGS command reaches them.

`PathTo` protects a scripted path from a nonscripted `PathTo`, but `PathAround`, `PathThrough` and `WarpTo` clear it (PF 119–193). In-band roaming clears it too. A scripted path can also remain queued without advancement because AI 495–498 skips generic following for a controller. `Pause` holds `FollowPath` until timeout or `Unpause`, but `Clear` resets the pause and direct stepping bypasses it (PF 253–271,393–431,621–662). Lua `clearPath(true)` and `continuePath` implement the pause flag only for `TYPE_NPC`. On a Trust the former clears and the latter does nothing (2283–2311). `resetAI` discards states and queues (Lua 1910–1913, AI 448–476). Disabling `canUpdate` skips the entire controller (AI 521–524). None provides a reversible movement-only handoff.

### Headless PC evidence

PC denotes [psms_ffxi_control_v1.py](../psms_ffxi_control_v1.py). Control module paths start at `compainion_control/`.

**P1 · Observations.** `Controls.receive → membership` (PC 601–630,843–950) combines `0x0C8` roster and `0x0DD` names to select same-zone Exotaru. `0x00D` provides timestamped visible PC positions. Despawn, roster, zone or index changes invalidate observations and the relevant trail. `0x00A` initializes own pose. An own `0x05B` replaces it, updates lock, clears tracking and disables follow. The controller stores leader XYZ internally but does not retain leader heading there. `FFXIAdapter.snapshot` (`ffxi.py:62–130`) exposes local self position, age since the last own observation, modes and target identity. Target age describes the roster. The target snapshot lacks leader XYZ and the party list is sorted by ID.

**P2 · Travel.** `tick → step → position_packet` (PC 1358–1543) uses finite self coordinates, a current same-zone roster (0–60 s), valid index, a visible post-rejection leader point (0–3 s), life, lock and recovery checks (PC 347–350,442–488,939–950). Own observation age has no equivalent cutoff. A gap above 35, unusual jump or steep height change pauses progress. Over 160 trail points disables follow. The controller samples the leader's trail, budgets movement using smoothed speed and up to 0.40 s elapsed, and leaves 2.2 units of **path length**. It changes local XYZ, facing and walk counter. Holding means insufficient remaining budget or a gate. There is no independent waypoint input, obstacle query, collision solver or blocked-progress detector.

`visit` frames and sends selected payloads and checks reply sequences (PC 1715–1784,1805–1835). LandSandBoat `entities/char_entity.cpp:240` constructs a player controller without `CPathFind`. `packets/c2s/0x015_pos.h:28–42` and `0x015_pos.cpp:31–106` process reported coordinates, with status, pending-position, finiteness and charm conditions. The handler supplies no route or arrival acknowledgment. Compare `packets/char_update.cpp:178–180,233–267` for the remote PC position field order. A successful send or sequence match cannot confirm displacement.

**P3 · Holds and restart.** PC 676–697,714–742,779–841,1032–1077,1130–1159,1358–1447 checks life, rest and recovery before follow. Own combat activity affects rest timing. There is no general combat formation planner or automatic stop on every combat event. Cure preparation clears the trail. Pending cast, unresolved action, missing timing or remaining hold suppresses stepping. Timeout alone cannot release it. Automatic recovery persists through interruptions until confirmed standing and fresh full HP/MP with sufficient Cure MP, subject to explicit mode changes. Emergency Cure at leader HP ≤40% still uses normal checks. Resume only if follow remains enabled and inputs pass again. Death or own position correction disables it. `visit` handles login and logout but stops on an unexpected map transition (PC 1783–1801). No cross-zone pursuit was found.

**P4 · Control boundary.** [Protocol v2](../compainion_control/protocol.py) lines 13–23,58–87 accepts boolean `set_follow`. It has no actor selector, coordinates, offset, route, movement lease or goal cancellation. `FFXIAdapter.execute` (`ffxi.py:304–350,357–359`) runs on the owner thread and reports a local setter result. `set_follow(false)` on transition clears preparation, hold reference and trail. Terminal `/stop` additionally clears party acceptance and invitation, while `/follow` can arm acceptance (PC 492–509,1310–1334). `server.py:93–101,462–469` cancels queued requests before claim only.

The executable order at PC 1805–1835 is `tick` **before** `process_control_request`, despite the nearby comment. Terminal input wins over an external write. A busy payload blocks `party_leave` but permits mode setters (PC 1581–1623). Disabling follow cannot retract a selected position payload or a sent frame. A stationary `0x015` may still be emitted while grouped. One `visit` owns one character and adapter. `server.py:514–531,558–569` uses one default socket per runtime directory and refuses replacement. Separate sessions would need distinct endpoints and verified bindings. V2 cannot direct multiple PCs to different slots.

### Offline checks for OPEN-059

At CGS `f8d41bb`, 49 targeted `unittest` cases passed across `tests/control/test_companion_gameplay.py` (including the corner replay at 95–123), `test_cast_timing.py` and eight `ControlInterfaceTests` covering snapshots, setters, legacy commands, follow prerequisites, owner thread, terminal priority and request draining. No game connection or native build was used.

Additional in-memory checks used `tests/control/test_control_interface.py::new_controls(100)` with self at the origin, own observation time 80, leader at `(10,0,0)` stamped 100, follow only and a 0.25 s tick.

- At 100, `tick` selected a move to local X 1.25. Processing queued follow-off afterward succeeded and the next tick did not advance. Terminal `/stop` on a fresh fixture held X at zero. Status still reported a 20 s observation age after local movement.
- On a fresh fixture at 102, `step` advanced local X to 1.25 but `tick` returned `0x016` for leader refresh. With both automatic modes off, refresh can replace the movement payload **after** local advancement (PC 959–999,1429–1447). This is a reproducible discrepancy between local pose and selected output. Actual server divergence remains unmeasured.
- The parser rejected `move_to` and extra target or offset arguments to `set_follow`. These checks exercised existing code in memory. They establish no runtime accuracy or handoff guarantee.
