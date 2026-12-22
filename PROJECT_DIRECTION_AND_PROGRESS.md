# Project Direction and Progress

**Updated** 2026-12-22

See the [resumption checkpoint](JOB_CAPABILITY_CHECKPOINT.md#trust-resumption--2026-12-22) for the current Trust priority and branch history. The launch path below is historical. That temporary worktree is gone.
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

**Manual FoV** — The original dirty main checkout now requires `/fov PAGE NPC_INDEX repeat|nonrepeat` and includes seven offline tests. Its files remain outside this branch. Confirmation of live registration and the leader relay remain open.

**Leader-action mirror:** Architecture agreed, but end-to-end implementation is blocked on identifying/creating the Exotaru-side observer and event source.

**Trust research** — Source pass complete. The [protocol](docs/ffxi-trust-live-validation.md) awaits native observations. WHM remains the sole template and no Trust decision policy has been installed.
