# Project Direction and Progress

**Updated** 2026-12-30

See the [December 30 checkpoint](docs/ffxi-governed-checkpoint-2026-12-30.md) for the active branch, isolated Trust and reviewed voice evidence. The [earlier resumption record](JOB_CAPABILITY_CHECKPOINT.md#trust-resumption--2026-12-22) and temporary launch path below are historical.
**Repository:** `compAInion-game_substrate`

## Purpose and long-term direction

CompAInion is intended to provide autonomous, real-player-character companions for Final Fantasy XI. The goal is **not** to convert the player's character into a Trust or to attach Trust AI directly to it. The goal is to reverse engineer the useful behavior systems already present in FFXI, understand their underlying logic, and reconstruct and improve those capabilities within CompAInion's own architecture.

The companion should behave as a capable party member that follows and responds to its leader, interacts with the world and with the player it follows, and makes sensible decisions independently.

The guiding principle is:

> Reverse engineer existing FFXI autonomous behavior systems before implementing equivalent functionality. Reconstruct their underlying logic within CompAInion's architecture, preserve existing project capabilities, and improve upon the original behavior.

## Behavioral systems to investigate

The Trust system is a major reference for understanding autonomous FFXI behavior. Areas of interest include:

- **Following and leader interaction:** tracking the player, maintaining appropriate distance and formation, responding to movement, and recovering when separated.
- **Zone transitions:** following the leader across zone lines, disappearing/reappearing appropriately, catching up, and re-establishing formation.
- **Navigation:** pathfinding, obstacle handling, movement decisions, and recovery from getting stuck or losing the leader.
- **Combat:** target selection, engagement, positioning, action selection, disengagement, and returning to follow behavior.
- **Healing and recovery:** HP/MP management, healing priorities, resting, resource conservation, and resuming activity.
- **Party awareness:** understanding party state, leader actions, other party members, threats, and changing circumstances.
- **Job intelligence:** job/subjob responsibilities, role-specific priorities, spell/ability selection, tanking, damage, support, healing, emergency responses, and resource use.

The objective is to understand behavior patterns and decision logic, not merely copy isolated actions.

## Intended architecture

CompAInion should retain its own protocol-level character sessions and controller logic. When the leader performs an action that a companion should mirror, the system should transmit the **meaning of the action**, not blindly replay packets from the leader's session.

The intended reusable flow is:

1. A player-side observer detects a completed, meaningful action by the leader.
2. It converts that observation into a semantic event with the relevant intent and parameters.
3. A relay/control plane delivers the event to the companion controller.
4. The companion resolves its own session-specific details (such as its own NPC index, event state, target, or available options).
5. The companion performs the equivalent action through its own session.
6. The companion reports and verifies its own outcome.

This design should support more than Fields of Valor. It can become a general mechanism for mirroring appropriate leader actions while preserving independent execution and verification for each companion.

## Formation System

**Design decision · 2026-12-22.** In a CGS formation, every companion uses the same player as its movement reference. Each gets a distinct position relative to that player. A peer can influence spacing or preference, but never supplies the next link in a follow chain. **Native** delegates formation entirely to the game where supported. The Formation System is a game-independent design with FFXI as the first integration target. The [offline prototype](#offline-formation-validation) accepts in-memory settings and produces advisory requests. Gameplay and control operations are unchanged. See the [capability register](RECONCILIATION_STATUS.md#formation-capabilities) and [roadmap](#formation-roadmap).

### Responsibilities and authority

| Component | Responsibility | Output |
|---|---|---|
| Formation Manager | Select the saved exploration or combat preset, track the roster, assign and reassign slots, resolve feasible destinations for the group. | One plan tied to player, scene, roster and settings revisions, with a destination or reason to wait for each actor. |
| Positioning Engine | Transform offsets from the player's frame, generate alternatives, check spacing and score role fit. | Ranked candidates with clearance, radius and conflict information. |
| Movement Coordinator | Translate accepted destinations into movement requests, check current authority and native route support, suppress churn and monitor progress. | Request, wait, yield or replan decisions and observed outcomes. |
| Preference Resolver and Companion Preference Interface | Reconcile player instructions, configurable roles and optional ImAgInary Friends input. Keep personality separate from current character role. | Constraints and weighted preferences with neutral defaults. |
| Configuration Manager | Validate layout versions and eventually save, load and migrate scoped settings. | A validated profile with explicit provenance. |
| Game Adapter | Report supported operations per actor, current party identity and order, player and companion poses, activity, movement restrictions, navigation queries and outcomes. Convert game coordinates, units and time. | Fresh observations, reachable endpoints and paths where available, or explicit unknowns. Forward only authorized actions through the existing movement owner. |

The Manager plans from one coherent snapshot. It asks the adapter about candidate terrain and routes before committing slots. The Coordinator rechecks the plan against current observations before dispatch. The game decides actual motion. Track requested, accepted and observed positions separately. Reject stale plans on a roster, binding, zone, control or profile change. A plan cannot grant permission to move.

### Preset library

**Proposed starting geometry.** Each versioned preset supplies a slot generator, a separation floor, preferred spacing, radius cap, movement and replanning tolerances, and an obstruction policy. Custom presets use the same constraints. These symbols describe tunable parameters. Calibration per game is open.

For `n` eligible companions, number slots `i = 0 … n−1`. An empty roster has no goals. Offsets `(x, b)` mean right and behind the player. Use `player + x × right − b × forward` in the local travel plane. Use stable travel direction while moving and retain it through stops and small heading changes. Use reliable facing for initial placement. Wait if the frame is unknown. Recompute on movement, sustained turns and restarts, then project to walkable terrain.

- `m` is the minimum safe center distance, covering player and peer footprints plus clearance. Use the largest required pair clearance as a conservative floor. `s` is the profile's preferred gap in game units scaled by the user and bounded below by `m`. Close uses `c = max(m, closeFactor × s)` with `0 < closeFactor < 1`. Spread uses `w = spreadFactor × s` with `spreadFactor > 1`.
- For gap `g`, columns alternate left and right at `(±g/2, (floor(i/2)+1) × g)`. The arc spans a proposed 60° centered behind the player. For one slot use `(0,g)`. Otherwise use `a = 60°/(n−1)`, `θ = i × a − 30°`, `r = max(g, g/(2 sin(a/2)))` and `(r sin θ, r cos θ)`. Adjacent chord lengths are at least `g`.
- `R` is the lesser of the game limit and the configured preset radius. Require a finite configured cap even if the game has no limit. Check the actual projected endpoints against `R` and `m`. If they cannot fit, try the listed alternatives, then wait and report the blocked slots. Never collapse several slots onto a boundary point.
- `T(g)` contains a stop tolerance, a larger start tolerance, a goal-drift threshold and a minimum replan interval for that preset and gap. Start when error to the reachable slot exceeds the outer tolerance. Stop at or inside the inner tolerance. Between them retain the prior movement state. Replace a moving goal only after sufficient drift and elapsed time. Check actual clearance even inside the tolerance band. If actors would crowd one another, reserve safe alternatives or pause the conflicting moves. Unsafe routes and revoked authority interrupt immediately.

| Preset | Player-relative offsets | Minimum | Preferred | Maximum radius | Tolerances | If obstructed |
|---|---|---|---|---|---|---|
| Single File | `(0, (i+1) × s)` | `m` | `s` | `R` | `T(s)` | Try a nearby reachable point along the player's route while preserving order. |
| Two Columns | Columns at `s` | `m` | `s` | `R` | `T(s)` | Stagger rows, then merge to Single File. |
| Arc | Shallow arc at `s` | `m` | `s` | `R` | `T(s)` | Move blocked ends inward where clearance permits, then use columns or file. |
| Close | Compact columns at `c` | `m` | `c` | `R` | `T(c)` | Use a compact file. Never shrink below `m`. |
| Spread | Wider arc at `w` | `m` | `w` | `R` | `T(w)` | Reduce toward normal Arc spacing, then use file. |
| Native | Game-selected targets | Game | Game | Game | Game | Leave pathing, spacing and recovery to the native owner. |

Native parameters may be unknown or absent. Expose only verified controls. The CGS spacing guarantees apply to planned CGS destinations. Collision avoidance during travel depends on the game's navigation and current observations.

### Assignment and adaptation

1. **Filter for feasibility.** Preserve essential movement, safety, lifecycle and navigation restrictions. Exclude unavailable actors from dispatch and account for their occupied space. Reject unreachable terrain, unsafe routes and overlapping endpoints, including points the game redirects to the same location. Check travel conflicts as well as endpoints. Stagger conflicting departures or wait when safe passage is unknown.
2. **Assign once per group.** Match each participating actor to at most one slot and each slot to at most one actor. Prefer feasible user assignments. Optional role scoring favors forward slots for tanks and protected rear slots for healers. In combat favor safe target reach for melee and suitable standoff ranges for ranged and magic damage dealers. Flexible members fill gaps. Keep attack targets separate from the player anchor.
3. **Personalize within constraints.** Accept preferred following distance, slot, proximity to named friends, crowding comfort, willingness to range ahead or lag behind, and different combat and exploration preferences. Score these against feasible group arrangements. A preference to lead can select a forward slot only when the layout and game permit it. Ignore absent peers. Prefer retaining valid assignments and short moves, then break ties by stable identity. Show why a preference could not be met.
4. **Adapt without reshuffling the party.** On a confirmed join or departure, release obsolete reservations and retain compatible slots. Reassign only as needed. Narrow passages can temporarily select a file with every offset still anchored to the player. Require sustained clearance before expanding again. Temporary combat repositioning expires when its reason ends. Revalidate the saved formation before resuming it.
5. **Recover safely.** On separation or stalled progress, reacquire the player and seek a reachable rejoining route with bounded retries. Keep the destination inside the allowed radius even if the actor starts outside. If no route is known, suspend the request and expose the reason. Never infer teleport capability. Yield to takeover, stop, casting, recovery, forced movement and zone changes. Resume only with fresh state and continuing permission.

### Formation Manager settings

Offer a preview of slots, effective spacing, role assignments, unavailable capabilities and blocked preferences. Let users select and switch exploration and combat presets, tune spacing, edit individual preferences, enable role placement and save named custom layouts. Persist versioned profiles per game, named party and companion group, with per-companion overrides. Store stable identities and relative offsets. Rebuild transient actor bindings, paths and reservations each session. Show which profile supplied each value. Profile precedence and migration remain open.

**Restore Native** retires pending CGS goals, relinquishes movement through the authorized owner and confirms handoff before reporting Native active. Preserve saved layouts for later use. If the actor has no native formation, mark Native unavailable and allow CGS positioning to be disabled. Never start follow, resume a stopped actor or enable combat through a settings change.

### FFXI integration boundary

**Source-confirmed at LandSandBoat `38d0a402d0`.** In `src/map/ai/controllers/trust_controller.cpp`, `GetPartyPosition` (688–700) scans the owner's active `PTrusts` vector. `DoRoamTick` (390–444) follows the master at index zero and the preceding surviving Trust otherwise. Removal compacts that vector. Preserve it and the full native party order independently of CGS slots. The inclusive 3D hold bands are 1–2 and 1.5–3.5 yalms respectively. The controller reevaluates each tick. Combat and noncombat dispatch have separate rules. See the [native execution path](docs/ffxi-trust-live-validation.md#native-execution-path) and [spacing and path decisions](docs/ffxi-trust-live-validation.md#spacing-and-path-decisions).

**Evidence limits.** The [F1 worksheet](docs/ffxi-trust-live-results.md#f1-evidence-status) distinguishes the player's qualitative report from measured trials. The [offline native build](docs/ffxi-trust-live-validation.md#isolated-native-build) checked diagnostic equivalence. The [PC replay](docs/ffxi-trust-evidence.md#player-comparisons-for-checkpoint-03) checks one leader trail. Neither establishes a multi-companion PC route interface or a live formation result.

### Formation adapter capabilities

**OPEN-059 · Source review, 2026-12-22.** The current interfaces cannot safely assign independent slots to a mixed group. Trusts have per-actor native navigation, but their controller owns goal selection. The headless PC follows one named player's trail and has no supported route or destination input. The December 22 review covered offline comparison. The later [F1 adapter](docs/ffxi-governed-f1.md) demonstrated six layouts on isolated Trusts only. Native means leaving Trust AI in control. A PC's existing CGS trail follow is a separate baseline.

Evidence keys link to [T1–T4, native source](docs/ffxi-controller-traceability.md#native-trust-evidence) and [P1–P4, PC source](docs/ffxi-controller-traceability.md#headless-pc-evidence). **Confirmed** means confirmed existing, **Limited** means existing with limitations, **Extension** means possible through an extension, **Architecture** means requires architectural changes, **Unsupported** means not currently supported and **Unknown** means runtime validation is required. An extension describes a candidate integration point only.

| Capability | Native Trust | Headless PC |
|---|---|---|
| Follow target selection | Confirmed · master then current predecessor in roaming (T1) | Limited · same-zone Exotaru only (P1) |
| Independent positioning | Limited · separate controller and path per Trust, shared native rules (T1–T3) | Extension · local step calculation exists, needs independent goals and route evidence (P2) |
| Destination assignment | Limited · server paths can be queued, no durable slot override (T2, T4) | Unsupported · no waypoint or offset operation (P2, P4) |
| Navigation/pathfinding | Limited · native mesh routing, partial paths and direct fallback (T2) | Unsupported · trail interpolation only (P2) |
| Obstacle handling | Limited · clearance and endpoint substitution, direct steps possible (T2) | Limited · jump and height guards, no obstacle or stall feedback (P2) |
| Movement cancellation | Limited · clear or pause a path, AI may move again (T4) | Limited · disable future follow steps, selected payload may remain (P4) |
| Combat interruption | Limited · combat replaces roam, action gates differ by state (T3) | Limited · cast, recovery, life and lock gates, no universal combat hold (P3) |
| Movement resumption | Confirmed · state cleanup and fresh tick selection (T3) | Limited · fresh checks after holds, some events disable follow (P1, P3) |
| Arrival detection | Limited · waypoint tests and completion hook, verify final pose (T2) | Unsupported · local trail hold gives no confirmed arrival (P2) |
| Movement authority handoff | Architecture · needs exclusive goal ownership and revocation within AI (T1, T4) | Architecture · needs owner-loop arbitration and per-session addressing (P4) |
| External movement control | Limited · server-side Lua path primitives, no CGS slot API (T4) | Limited · terminal and v2 follow controls only (P4) |
| Position accuracy | Unknown · server pose available, realized slot error unmeasured (T1, T2, T4) | Unknown · local prediction and last observation can differ from sent or accepted pose (P1, P2, [offline checks](docs/ffxi-controller-traceability.md#offline-checks-for-open-059)) |

### Proposed adapter contracts

**Shared read contract.** Describe capabilities per actor and session. Report actor and player identity, zone and roster generation, movement owner, restrictions, pose source and age. Keep observed, predicted, requested, resolved and confirmed coordinates distinct. Report absent or stale fields as unknown. Allow advisory slot proposals against a coherent snapshot. Expose route query, goal acceptance, progress, cancellation and restoration only with independent capability evidence. Unknown authority or reachability blocks dispatch. No shared low-level move command is assumed.

**Native Trust Adapter.** Read server-owned poses, master, active vector, AI state and path evidence where available. No external takeover. A future opt-in server extension could choose a slot inside `DoRoamTick` in place of its ordinary spacing decision only. Recheck engagement after `Internal_Engage`, exclude active scripts and incompatible states, and preserve the following recovery block. Query the native mesh before mutating a path. Validate the resolved endpoint and clearance, then evaluate `PathTo` and `FollowPath`. Applying `PathAround` to an already offset slot adds another gap. Never force a failed slot by stepping or warping. This approach retains native navigation and still needs a way to identify which path belongs to the proposal.

On cancellation, expiry, combat, script takeover, removal or zone change, revoke the slot generation and clear only a matching formation-owned path. Let native dispatch select the next eligible behavior. Confirm restoration from a subsequent native decision with no surviving formation request. Retire disappeared actors instead of reporting a successful handoff. Native mode must bypass the extension entirely.

**Headless PC Adapter.** Reuse read-only v2 snapshots, mode reporting and offline trail replays now. Keep the existing [event loop](docs/control-interface-architecture.md#formation-boundary) as sole writer. Future independent goals would need a verified leader pose feed, per-session identity, a validated route source and expiring typed intents checked inside the loop before step selection. Retain terminal priority, party and life checks, holds, healing, rest and recovery. Reconcile local advancement with the payload actually selected and independently observed motion. Without those checks the adapter must decline active slots.

Invalidate pending intents and their trail on stop, correction, owner loss, expiry or transition. Distinguish cancellation before dispatch from a frame already selected or sent. Confirm cessation from subsequent output and fresh position evidence. Resume ordinary follow only if still requested, permitted and freshly validated. Never infer a native PC formation mode or implicitly enable follow. Independent sessions need distinct verified control endpoints before group dispatch.

### Remaining validation for OPEN-059

- **Trusts.** In a future isolated environment record mesh identity, per-tick owner and state, requested and resolved endpoints, partial route status and actual position through an obstacle, failed route, same-tick engage, action hold, disengage and removal. Verify no scripted path is displaced and recovery still runs. Compare Native decisions with an unmodified baseline. Extra fields beyond the existing F1 trace require separate evidence.
- **PCs.** Correlate local steps, selected payloads, sends and independent server poses across a refresh, stop, correction, blocked route and zone transition. Measure residual movement after cancellation. Check that cast timing, recovery and explicit stop survive interruption. Before multi-PC support, prove session isolation and rejection of stale or misaddressed goals.
- **Mixed group.** Only after each actor passes its own checks, verify synchronized player identity and pose age, distinct reachable endpoints, travel clearance and restoration under roster changes. The existing [native F1 worksheet](docs/ffxi-trust-live-results.md#f1-evidence-status) remains specific to native evidence.

### Offline formation validation

**Implemented in memory · 2026-12-22.** [Formation planning](tools/formation.py) and [actor replay](tools/formation_replay.py) are offline tools. They have no controller, server, file, network or command output. A request describes a desired slot. A selection describes what the simulated coordinator would consider. Neither grants gameplay authority.

#### Editable layouts and assignments

`PRESETS` provides initial `Layout` values. Close starts with compact columns and Spread with a wider arc. Use `dataclasses.replace` to change a layout without editing the preset. Native returns no requests, even with geometry overrides. It preserves the original Trust AI or the PC's existing mode. Fixture values for gap, clearance, radius, freshness, timing and weights carry no game calibration.

A custom layout supplies a tuple of local `(right, up, back)` slots in gap units. Group and individual offsets use world units in that local frame. Heading and additional rotation are radians from +X toward +Z. Distance sets the file or column front row, shifts the arc centerline, or adds depth to a custom layout. The arc angle is configurable. `minimum` protects player and peer centers. `maximum` caps pairwise companion distances. Radius caps the 3D distance from the player. Gap controls nominal geometry. Explicit offsets can change preferred gaps within the hard limits.

For example, a caller with a simulated player and two actor bindings can propose a staggered pair.

```python
from dataclasses import replace
from tools.formation import Actor, Layout, Player, Preference, propose

player = Player('lead', 100, (10, 0, 10), heading=0, observed_at=10)
actors = (Actor('a', 'trust', 'spawn-1', 100), Actor('b', 'pc', 'session-2', 100))
pair = Layout('custom', slots=((-1, 0, 1), (1, 0, 2)), role_slots=(('support', 1),))
wider = replace(pair, gap=4, radius=15)
requests = propose(wider, actors, player, revision=2, now=10, ttl=2, max_age=1,
                   preferences={actors[0].companion_id: Preference(role='support')})
```

1. **Formation Manager** receives the active layout, one observed player frame, roster and revision. It validates the whole batch before creating requests. Invalid data, conflicting constraints or insufficient slots reject the batch. The caller must retire superseded work even if replanning fails.
2. **Preference Resolver** applies mandatory player slots and individual offsets first. Higher priority actors choose earlier within each class. Configurable role-to-slot scores compete with weighted personal slot, distance, peer affinity and personal space preferences. No role or personality grants movement authority. Peer scoring uses already placed companions. Among equal scores prefer the previous valid slot, then slot index. The deterministic greedy pass can decline a group that a global solver could fit.
3. **Positioning Engine** transforms relative offsets, checking finite coordinates, unique occupancy, radius and separation before terrain projection. Reuse previous assignments on joins, departures, role edits or layout changes. Recompute against the new player frame and review each new goal independently. Actual routes between old and new slots, crossing avoidance and terrain projection remain unverified.

#### Ownership and transitions

The **Movement Coordinator** keeps one `Replay` per actor binding. The **Actor Adapters** share the review logic with separate capability declarations. Trust evidence may describe a native path. The PC fixture supplies a hypothetical route explicitly labeled `simulated_route`. Protocol v2 exposes no such route operation. Both fixtures require matching actor, session or spawn, zone, revision, player frame, fresh independent actor pose and complete route to the requested endpoint.

| Input state | Who retains control | Offline result |
|---|---|---|
| Native AI roaming or PC follow | Corresponding baseline owner | Consider only that actor's advisory slot. |
| Formation request selected | Same baseline owner | Retain one proposal for recheck. No movement writer is installed. |
| Combat, scripted or emergency movement | Existing combat, script or emergency authority | Retire the proposal. Never replace the protected path. |
| Casting, healing, recovery, rest or explicit stop | Existing gameplay restrictions | Retire the proposal. No automatic rearm. |
| Missing actor, unknown authority, stale evidence, zoning or disconnect | No authority inferred | Reject or retire the proposal. Rebind after a session or spawn change. |
| Blocked, redirected, partial or failed route | Existing movement owner | Hold or recommend replanning according to the profile. No fallback step or warp. |

Call `review` at selection and again immediately before a hypothetical dispatch. Validity is `issued ≤ now < expires` on the fixture clock. The caller advances revision for a new arrangement, changed binding or changed control context. `cancel(revision)` retires that generation and earlier ones, including work awaiting selection. Newer proposals supersede old ones. A delayed cancellation cannot withdraw a newer selection. Native or roster removal clears the current proposal. After an interruption the old generation stays retired. A fresh request needs restored baseline authority and current evidence. These checks cannot retract a PC payload the existing controller already selected.

Outside the start tolerance a proposal can be selected after cooldown. Inside the band retain an existing selection or hold. At or inside the stop tolerance require an independent observation at or after issue and, for a selected proposal, later than selection. Arrival records proximity only. Predicted coordinates, sent payloads and completion callbacks alone cannot establish it. The caller supplies time and samples. No unattended scheduler expires requests. Recheck every time a decision is consumed.

#### Profile persistence and remaining design

A future **Configuration Manager** should save named versioned layouts and separate game, group, party and companion overrides. Use stable `CompanionIdentity.companion_id` keys at the [existing configuration boundary](compainion_config/model.py). Reconstruct session bindings on load. Validate a migrated copy before activation, retain the prior profile on failure and show the source of each effective setting. The prototype accepts in-memory version 1 only. It rejects unknown versions. Durable storage, migration, cross-scope precedence and party identity remain OPEN-061. Live ImAgInary Friends input, automatic activity switching, heading stabilization, route-aware adaptation and calibration remain future work.

#### Offline results

Run `python3 -B -m unittest tests.test_formation tests.test_formation_replay` from the repository root. [Layout fixtures](tests/test_formation.py) and [authority and replay fixtures](tests/test_formation_replay.py) passed **25 tests**. The 42 preset and size combinations cover 1, 2, 5, 6, 8, 16 and 64 simulated companions. Large groups are geometry stress cases. They imply no FFXI party limit or navigation support.

The existing F1 reader reconstructed synthetic predecessor changes. Separate simulated route evidence exercised path replacement and failure. The unchanged PC controller reproduced cast and recovery holds, a move selected before external stop and a local step replaced by a refresh payload. Only the in-memory fake sender received payloads. Native mode preserved the reviewed synthetic relationships and the compared PC payloads. [OPEN-059 runtime requirements](#remaining-validation-for-open-059) still apply.

### Formation roadmap

1. **Capability review.** The [source comparison](#formation-adapter-capabilities) is complete. [OPEN-059](RECONCILIATION_STATUS.md#open-issue-register) remains open for navigation, ownership and runtime evidence.
2. **Offline adapter checks complete for simulated inputs.** See [ownership and transitions](#ownership-and-transitions) and [test results](#offline-results).
3. **Open · group transition replay.** Extend the tested endpoint geometry with recorded or synthetic route sequences. Check near-simultaneous swaps, converging endpoints, narrow passages, heading jitter and delayed observations. Measure reassignment churn and reject unsafe transitions without dispatch.
4. **Advisory comparison.** Compare predicted endpoints with authorized traces. Check that Native emits no CGS movement and existing stop and recovery gates dominate. Keep native F1 evidence in its own worksheet.
5. **Bounded integration demonstrated.** The [isolated R003 run](docs/ffxi-governed-f1.md) demonstrated roaming and Native restoration with two Trusts. [Map 05](docs/local-cognition-f1.md) added governed local selection. [Map 06](docs/voice-f1.md) added one click-approved voice request. General cancellation, combat switching, larger live groups, saved profiles and player-character slot control remain open.

## Current implementation and investigation

### Headless companion session

The existing controller launches Hawtsforyou as a headless, protocol-level FFXI connection. It is not a second graphical game client and does not drive menus through mouse/keyboard UI automation.

Known launch command:

```bash
cd /tmp/compainion-recovery-phase2 && python3 -B psms_ffxi_control_v1.py --enter Hawtsforyou --party
```

The controller owns the selected character's session and processes that session's protocol traffic. Its existing capabilities and controls should be preserved as new behavior is added.

### Fields of Valor source investigation

The LandSandBoat source was inspected, including:

- `scripts/globals/regimes.lua`
- Field Manual event handlers and finish-option definitions
- Call sites that award/check regime progress on mob death

Findings from the inspection:

- FoV behavior is implemented through the regime system and per-character regime variables.
- The Field Manual interaction uses an event sequence with page-selection options.
- The observed page-selection option values are `18`, `34`, `50`, `66`, and `82`.
- The event update and finish handlers resolve the selected regime/page through the server's event logic.
- The mob-death call sites inspected invoke regime checks with a player argument. The inspected code did not establish party-wide FoV kill credit; this should not be assumed without further verification.

### Initial manual FoV protocol interaction report (superseded)

Codex reported implementing an initial manual FoV interaction in the companion controller:

- Reusable event packet/sequencing helpers in `compainion_control/ffxi_events.py`.
- Controller command and event-loop integration in `psms_ffxi_control_v1.py`.
- Offline tests in `tests/control/test_fields_of_valor.py`.

The reported protocol flow is:

- Initiate NPC interaction using the action/talk packet and the companion's NPC target index.
- Learn the event ID from the matching server event.
- Send the event update-pending sequence and wait for the server's pending-number response.
- Submit the selected page option and allow the server's event handlers to process it.
- The interaction flow then closes.

The reported terminal command is:

```text
/fov PAGE NPC_INDEX
```

Example:

```text
/fov 3 0x123
```

This is entered in the companion process terminal, not in game chat or the shell. The NPC index is currently supplied manually; automatic Field Manual discovery/name resolution was not implemented in that report.

Important limitations:

- The reported `0x052` close interaction does not itself prove that registration succeeded.
- A server event acknowledgement is not yet a definitive registration-success signal.
- The separate repeat/non-repeat choice shown by the Field Manual has not been established as implemented by the manual command. Do not assume the current `/fov` flow handles that setting.
- Live registration behavior still needs to be tested and verified.

Codex reported these checks for that implementation:

- `python3 -B -m unittest tests.control.test_fields_of_valor -v` — 5 tests passed.
- `python3 -B -m unittest discover -v` — 169 tests passed.
- `git diff --check` passed.

Those were reported offline checks; no live game/controller session or LandSandBoat server modification was reported. The LandSandBoat source was not changed.

## Player-side observation and action relay: current blocker

The desired FoV workflow is not for the operator to manually tell Hawtsforyou to accept a regime. Instead, Exotaru accepts the FoV objective, and the system observes that completed choice and relays its meaning to Hawtsforyou. Hawtsforyou then performs the equivalent registration in her own session.

The latest Codex investigation reported:

- No Exotaru-side observer was found in the CompAInion repository or in the local executable/addon locations it checked.
- The current headless loop owns the selected companion session; it does not observe Exotaru's client.
- The existing local control server/event journal handles companion-side operations and has no player-action ingress for Exotaru.
- The inspected locations/process list showed no Windower or Ashita integration running. This is scoped evidence only; it does not prove that no such integration exists elsewhere or on another machine.

Therefore, the end-to-end mirror has not yet been implemented. Adding only a relay receiver would be incomplete because there is currently no confirmed source producing the leader's semantic action event.

The next investigation should identify the actual integration available alongside Exotaru's client (Windower, Ashita, another local integration, or none). If an existing player-side integration is available, reuse it rather than creating a parallel observer unnecessarily.

## Recommended next steps

For the Formation System use the [formation roadmap](#formation-roadmap). The following steps cover leader-action mirroring and Trust research.

1. Identify the actual Exotaru client environment and any existing addon/plugin or local integration that can observe completed player actions.
2. Define a reusable semantic event contract for leader actions, including correlation/identity, action type, parameters, and completion status. For FoV this must include the selected objective and repeat/non-repeat choice.
3. Add a player-side event producer and a relay ingress that can deliver those events to the companion control plane.
4. Add companion-side translation: resolve Hawtsforyou's own NPC index and event state, execute the equivalent interaction, and report the outcome.
5. Determine a reliable way to verify FoV registration rather than treating interaction closure or an acknowledgement as proof.
6. Test the full Exotaru-to-Hawtsforyou path, including unavailable pages, repeat settings, timeouts, duplicate events, and failure recovery.
7. Reuse the same event/relay architecture for other leader actions where mirroring is appropriate.
8. Continue Trust behavior research and build the job/subjob decision matrix, integrating those findings with CompAInion's existing controls rather than replacing them.

## Working rules and evidence discipline

- Preserve existing CompAInion functionality; extend it rather than casually replacing working systems.
- Keep leader observation separate from companion execution. Do not replay raw leader-session packets as a substitute for independent companion behavior.
- Distinguish observed source behavior, tested implementation, and hypotheses. Do not promote an inference to a confirmed fact.
- Treat offline tests and live-server validation as different levels of evidence.
- Do not claim party-wide FoV credit, repeat-option support, or successful registration until verified.
- Keep the headless protocol-level architecture in view; do not assume a graphical companion client exists.
- Record exact source paths, protocol findings, test commands/results, and unresolved questions as work progresses.

## Status summary

**Direction:** Established — reverse engineer FFXI autonomous behavior, especially Trust behavior, and reconstruct/improve it for real player-character companions in CompAInion.

**FoV source research:** Initial investigation completed; party-credit semantics and registration verification remain open.

**Manual FoV** — The unified branch includes the manual `/fov PAGE NPC_INDEX repeat|nonrepeat` and `/fov status` implementation and seven offline tests. The repeat flag and unavailable-page cancellation are covered by fixtures. Live registration, timeout/recovery behavior and the leader relay remain open.

**Leader-action mirror:** Architecture agreed, but end-to-end implementation is blocked on identifying/creating the Exotaru-side observer and event source.

**Trust research** — Source pass complete. The [worksheet](docs/ffxi-trust-live-results.md) has two F1 traversals and eleven unrun cases. WHM remains the sole job template. The governed roaming extension is isolated from the PC controller.
