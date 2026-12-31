# CGS AI Command Center · Controller rehearsal

**December 30, 2026 · Phoenix** · [Starting checkpoint](ffxi-governed-checkpoint-2026-12-30.md) `47a0f13` · Registry `7676533` · Controller and tests `4592085`

The first controller build runs in its own window. The player can select one of six formations, move two simulated companions through the existing planner, inspect the result, manage favorites and change controller and HUD preferences. The window has no connection to a running game. The last live voice result remains [one reviewed Spread transition](voice-f1.md).

**December 31 update.** The [physical controller record](desktop-controller-acceptance.md) supersedes the hardware gate below and describes the Bluetooth Linux input option. Live integration remains open.

## Try it

From the repository root use the system Python with GTK 3, PyGObject, Pycairo and the SDL2 GameController ABI. The repository test environment lacks Cairo. No model, microphone, network, server or new installation is needed on the development host.

```bash
python3 -B -m compainion_center --demo
```

This non-focusing tour uses temporary state and scripted button edges. It opens the wheel, chooses Spread, displays the simulated result, then visits Knowledge. It exits automatically. For interactive rehearsal use the following **only with games closed**, on a desktop without another consumer of gameplay input.

```bash
python3 -B -m compainion_center --fullscreen
```

Omit `--fullscreen` for windowed mode. The first mapped pad is used unless `--index N` is supplied. The Linux host checks for known FFXI processes at startup and once per second. Interactive mode also refuses an unknown init process, a private PID namespace or unreadable process data. This deliberately limits the rehearsal host to compatible Linux environments. Process names cannot guarantee isolation or prevent another program from receiving input. Never use this to test a live game binding.

| Rehearsal action | Default input |
|---|---|
| Open Party Commands | Start at neutral. Press both shoulders and both triggers within 180 ms, hold the complete chord for 500 ms, then release all. This is a test candidate only. |
| Navigate | Left stick points to a sector. D-pad cycles choices. Use up/down for rows and left/right or bumpers for sections. Return to neutral between presses. |
| Select or simulate | South (A / Cross). Select Formations, move one step clockwise to Spread and press again. Highlighting alone has no effect. |
| Back or dismiss | East (B / Circle). Back to wheel, then back to HUD. Hold mode closes on chord release. |
| Command Center | North (Y / Triangle). Overview links to common destinations. Cycle sections for all 15. |
| Favorites | West (X / Square) on a preset adds or removes it. Menu / Options opens saved favorites. |
| Inspect scope | West in Behavior or on a non-preset Center row cycles Party and the two fixture members. Only Party can simulate formations. This does not save a companion override. |
| Preferences and exit | Controller cycles activation, gesture, timings, analog threshold, confirm/cancel swap and prompts. Choose Exit rehearsal to close. |

**Rollback.** Close the window. There is no autostart, device grab, client patch or installed service. Interactive preferences and a local operation audit live under `$XDG_STATE_HOME/compainion-center/ffxi/rehearsal` (default root `~/.local/state`). To restore defaults with the app closed, move only `profile.json` aside. Preserve `operations.sqlite` separately from trial evidence. The demo writes neither file persistently. For the pre-interface source, use checkpoint `47a0f13` in a separate checkout.

## Native binding review

The [official PlayOnline controls](https://www.playonline.com/ff11newplayer/tips/en/list.html) give the baseline. Local translation can differ.

| Candidate | Conflict or missing evidence | Decision |
|---|---|---|
| LB + LT + RB + RT / L1 + L2 + R1 + R2 | Autorun, chat or screenshot, two macro palettes. [Crossbar](https://github.com/ThornyFFXI/Crossbar) also describes this chord for its binding menu. | Rehearsal only. No LB + RB fallback. |
| Both stick clicks | Healing or target lock and viewpoint | Rehearsal alternative only |
| View + North | Hide UI and switch windows | Rehearsal alternative only |

Read-only inspection covered the F1 launcher and its underlying PlayOnlineUS Wine prefix, client and addon paths, Steam settings and controller logs. The FinalFantasyXI registry contains an enabled pad mode (`1,1,0,0,0,1`), a populated 32-value `padsin000`, extended settings and zero GUID. Native XInput files are present. No Crossbar, Windower or Ashita install was found in the inspected client paths. That finding does not cover other prefixes. The registry alone does not prove which events arrive after translation.

The observed F1 overlay uses the existing client base and UMU-Proton 10.0-4 with Steam Linux Runtime sniper. Steam has a controller configuration flag of 2 and historical XInput activity. No explicit FFXI-specific named layout was resolved in Steam Controller Configs. The effective physical-to-game mapping remains open. KDE Wayland and Steam were running. Linux exposed a DualSense Edge and two virtual Xbox endpoints. SDL with its HIDAPI path disabled identified a Sony controller. Enumeration alone does not validate play. No Gamescope session was observed. GTK/Cairo and SDL were available locally. No Steam Input, Proton, game or addon settings were changed.

[Pad](../compainion_center/gamepad.py) polls one SDL controller, supports reconnection, normalizes face positions, D-pad and stick, and applies trigger hysteresis. [Arbiter](../compainion_center/input.py) starts disarmed until neutral. Unrelated inputs pass directly to an in-memory test consumer. Incomplete prefixes release buffered state changes in order. A full hold consumes activation and isolates subsequent navigation from that consumer. Toggle waits for full release. Hold requires continued contact. Cancellation wins simultaneous edges. Focus loss or detachment discards pending input and requires neutral again. Expanded HUD reports downstream state changes.

**No OS forwarding or interception.** This experiment retains normalized snapshots, without raw pressure, timing or analog fidelity. A prefix can delay ordinary actions for the recognition window and a complete but aborted chord can also incur the hold delay. A moving stick already in use prevents activation. GTK focus does not shield a game from SDL events. None of these chords is approved for shared gameplay.

## Governance and ownership

[CGS-ARCH-001](CGS-ARCH-001.md) keeps game semantics and supervision in CGS. Adapters own concrete units, roster observations, native messaging and fixed actions. PSMS retains environment lifecycle. CICS can generalize specialist inference, scoped context and independent evidence. This experiment creates no second inference service or server administrator.

1. The [registry](../compainion_center/catalog.py) and [FFXI projection](../compainion_center/ffxi.py) supply identifiers, labels, evidence, scopes, availability, aliases, spacing, required permission, confirmation, preconditions, failure, audit and outcome requirements. [Menu](../compainion_center/menu.py) chooses the short wheel order. The full interface enumerates registry entries. Local preferences change only rehearsal presentation.
2. The [gateway](../compainion_center/governed.py) accepts a structured selection on a host-bound input, checks source, session, sequence, age, scope and allowlist, then requests fresh state. The running UI binds only controller input to the focused rehearsal. Text and voice tests exercise exact forms such as `Party, form spread.` with configurable address and a 0.65 speech floor. Questions, ambiguity, negation, conversation, generated dialogue and unsupported commands cannot grant a selection. No live voice or party-chat receiver is attached.
3. A deterministic selector supplies the one matching positive choice to the existing [Engine](../compainion_cognition/runtime.py) and [FormationPolicy](../compainion_cognition/formation.py). The engine retains resource limits, stable-state checks, single-use authorization and operation audit. Input age and permission are checked again on grant consumption. There are 16 selections per rehearsal under the current budget. No automatic retries.
4. The rehearsal validates the fixed F1 command without typing it. It computes slots and checks two synthetic settled observations with the [existing verifier](../tools/native_trust/check_governed.py). A complete authorized, sent and confirmed audit is required for success. Missing or contradictory evidence after authorization is unconfirmed. The simulator sets its own positions. It supplies no independent server evidence.
5. The separate controller-only `IsolatedTrial` bridge requires externally established input ownership and session permission. Tests exercised the [existing Trial sender](../tools/native_trust/cognitive_f1.py) with mocked window, transport and trace. No UI switch enables this bridge. A future live host needs a verified input path, independent liveness checks during blocking sends, a fresh isolated trace and a binding that preserves game focus.

## Capability inventory

At this checkpoint 184 entries include 12 Verified in their cited environment, 23 Partial (implementation with incomplete coverage), 39 Experimental, 12 Specified, 83 Planned, 8 Unavailable on this adapter and 7 Blocked by dependencies. A verified capability can still be locked. Only six actions enter the simulation. To inspect every entry and its scope from source, run

```bash
python3 -B - <<'PY'
from compainion_center.ffxi import catalog
for e in catalog().values():
    print(e.section, e.id, e.status, e.scopes, e.detail, sep=" | ")
PY
```

| Destination | Existing evidence and limits |
|---|---|
| Overview, Formations | [R003](ffxi-governed-f1.md) supports six roaming layouts and return to Native. Player anchor. Explicit rehearsal gaps in yalms are Roles 3, Spread 5, Close 2, File 3, Columns 4 and Arc 3. These are policy gaps, independent of manual command defaults. Spacing editor and Native are locked. Custom slots, role preferences and anchors have offline planner work only. |
| Behavior | [Configuration](../compainion_config/model.py) already persists Aggressive, Neutral (default) and Passive as dispositions. Proposed semantics allow eligible initiation, assist/react only, or no offensive engagement respectively. Noncombat support remains separate. The menu cannot enforce or change these policies. |
| Defense, Combat | Target readout on the PC controller does not authorize selection, threat, assistance, engagement or resource consumption. Planned Protect Me resolves the authenticated player. Defend Healer needs a unique currently designated healer, possibly the player. Reject ambiguity and invalidate overrides on roster changes. Restore only a revalidated prior formation. Position does not guarantee protection. |
| Movement | Native Trust follow was observed in two traversals. The PC trail controller supports limited follow and stop, without server proof of movement. Stop cannot recall a transmitted action. Hold, regroup and individual tactical orders have no Trust binding. |
| Recovery | [PC controller](../psms_ffxi_control_v1.py) includes automatic Cure below 75% HP, emergency at or below 40%, rest/stand, MP recovery and Raise handling. There is no threshold editor. [302 WHM rows](whm-capability-inventory.csv) describe progression and eligibility. Only Cure has a modeled controller binding. |
| Companions | The [13 PC operations](../compainion_control/ffxi.py) populate their original IDs across sections, including vitals, status, party, invitation acceptance, leave and diagnostics. They remain owned by the PC loop. Equipment, jobs, Fields of Valor, emotes and manual invites have limited separate evidence. [Identity and relationships](COMPANION-PERSISTENCE-PROOF.md) are verified in offline schema v2 fixtures. |
| Intelligence, Governance | [Local specialists](local-cognition-f1.md), synthetic distributed comparison, scoped recall, revocation, one-use grants, audit and outcome gates have bounded evidence. No general model selector, learned personality, autonomous combat, global emergency stop, activity impedance editor or persistent conversation. |
| Communication, Knowledge | [Voice](voice-f1.md) operates separately. [Future supervision](command-center-governance.md) records the disabled communication and knowledge profiles, privacy, access and provenance. |
| Controller, HUD, Diagnostics | Rehearsal input and display settings, device and result diagnostics only. Server, inference latency and live status are blocked. |

## Visual implementation

[References 01 and 09](../documentation/design/ai_command_center/visual_references/README.md) informed the navy panels, eight categories, center label, formation diagrams, blue focus and device-specific prompts. The isolated map deliberately avoids game graphics. The 516-pixel wheel is larger than the original target at 720p to keep eight labels and lock states readable. The overview shows actual fixture names. No fictional health bars, conversation or server indicators are displayed.

Minimal shows feedback. Standard adds formation and hints. Expanded adds local runtime and input diagnostics. Custom saves independent visibility for these four components. Hints expire after 12 seconds and success after five. Failures persist until superseded even with feedback hidden. Per-component position, opacity, scale, display conditions, recovery, orders, critical warnings, voice activity, communication, subtitles and live companion status are future controls. The expanded reference is optional.

## Verification and next gate

- [23 controller tests](../tests/test_command_center.py) passed under system Python. An SDL virtual device drove the recognition path, stick, Spread confirmation and disconnect. Additional checks covered both gestures, incomplete sequences, restoration to the test consumer, focus, cancellation, persistence, disabled entries, stale and revoked grants, uncertain input, missing outcomes, drift, six-way preset equivalence across three synthetic inputs and mocked F1 submission.
- Repository pytest passed 329 tests and 236 subtests with six conditional skips. System Cairo covered the rendering skip, nine voice/review tests in the separate voice environment covered four voice skips, and the offline pinned C++ probe passed. Counts overlap. Five historical F1 replay checks, both source manifests, Lua selector checks, protected file comparisons and both reference checksums passed.
- A restricted process list hid the active F1 client during validation. The hardened guard returned an unknown host view there and detected FFXI on the actual host. Both conditions block interactive startup before reading a physical controller.
- The passive GTK tour on KDE Wayland reached Spread then Knowledge, requesting 11 redraws over 8.73 seconds with 0.75 CPU seconds and 70.3 MiB peak RSS. A warm 50-draw offscreen sample before adding the Expanded input counter measured wheel / Knowledge median times of 5.83 / 3.96 ms at 1280×800, 10.14 / 4.61 ms at 1080p and 18.43 / 14.31 ms at 4K. Render smoke checks covered 720p, 800p, 1080p, 1440p and 4K. Handheld-sized previews were inspected. These are local samples, without compositor, gameplay or television viewing validation.
- Repeat with `python3 -B -m unittest tests.test_command_center` and `.venv/bin/python -B -m pytest -q -p no:cacheprovider`. For preserved evidence use the [checkpoint commands](ffxi-governed-checkpoint-2026-12-30.md).

**Next physical check.** With other games closed, verify the detected controller and the neutral-to-wheel gesture in rehearsal. Then exercise partial presses, navigation, cancel, deliberate selection, reconnect and loss of focus. Compare ordinary-input latency with and without arbitration. Before shared gameplay, prove an upstream event path can prevent simultaneous native actions without changing user bindings. In a fresh isolated F1 environment test movement, combat, macro palettes, chat, screenshots, autorun and menus separately on Desktop and Gaming Mode. Record pad, translation profile, focus, visibility, frame cost, ordinary behavior and restoration. Reject a chord on any collision. Only then test a deliberate formation against an independent server trace. No physical-controller, Gamescope, universal compatibility or live radial acceptance is recorded here.
