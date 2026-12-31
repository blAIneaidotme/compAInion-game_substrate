# CompAInion / Game Substrate — Project Continuity

**Updated** 2026-12-31
**Purpose:** Preserve the project's design and engineering context while distinguishing reconciled repository state from work that still requires verification. This is a continuity record, not authorization to operate a live game session.

## Desktop Mode · December 31, 2026

[Physical controller checkpoint and recovery](docs/desktop-controller-acceptance.md) supersede the next step below. The owner saw simulated Close. Replays cover both controller readers and the power-cycle correction. Preserve the three local logs. Prove game input isolation and use a fresh F1 trace before live radial verification.

## Controller-first checkpoint · December 30, 2026

Start at the [isolated controller rehearsal](docs/command-center.md) and its binding review. The [prior voice session](docs/voice-f1.md#session-recovery) ended after policy approval without a direct-execution edit. Replays and protected file checks passed. Keep the full trace intact. The next gate is a physical pad in a game-free rehearsal, followed by proof of input isolation before any live test. No fresh live action was taken.

## Earlier December 30 development checkpoint

Read the [branch and verification record](docs/ffxi-governed-checkpoint-2026-12-30.md) alongside the previous local Codex transcript. The last evidenced action was [one reviewed voice-driven Spread change](docs/voice-f1.md) on isolated map 06. The trace is full. Direct addressing selects Guard. Execution still requires an independent click. The [visual references](documentation/design/ai_command_center/visual_references/README.md) describe future work. Recheck branch state and use the read-only replays for continuity.

## Governed cognition checkpoint, 2026-12-30 Phoenix

The development branch `integration/ffxi-governed-f1` extends `d95097b` with the [local cognition experiment and evidence](docs/local-cognition-f1.md). Map 05 reached confirmed Roles and Spread after tightening the submission deadline. Replay with `tests.native_trust.verify_cognitive_run` and the private F1 root. Preserve the ledgers and trace prefixes. Verify runtime, trace capacity and focus before another authorized trial. The broader language gate and watchdog diagnosis remain open. No server move or remote gameplay path was introduced.

## Isolated F1 checkpoint, 2026-12-30

[Governed Trust evidence and recovery](docs/ffxi-governed-f1.md) supersede the earlier F1 runtime status. The isolated native map completed both summon orders. The separate governed-02 map exercised six roaming layouts, native restoration, turns, stops, rest and roster changes. The existing PC controller remains separate.

## Executive summary

CompAInion is a persistent, configurable companion concept intended to add memory, personality, social relationships, guidance, and world interaction across games. The first executable experiment was an AzerothCore WotLK server module with a WoW addon. The active engineering path later shifted to an FFXI headless companion, Hawtsforyou, and the broader Game Substrate repository.

The FFXI work established a deterministic controller with a same-user local control interface, a WHM-only capability catalog/resolver/matrix, and optional read-only shadow capture. The existing `Controls` object retains decision authority for the player-character controller. The isolated Trust adapter has its own scope.

The player controller prioritizes recovery until full HP and MP, with an emergency Cure exception at 40% HP or less. The [Dec 22 checkpoint](JOB_CAPABILITY_CHECKPOINT.md#trust-resumption--2026-12-22) documents restored regressions, offline player comparisons and the first missing native Trust observation. Older counts below belong to their original checkouts.

## Repository reconciliation — 2026-12-20

Canonical repository: `blAIneaidotme/compAInion-game_substrate`.

The main, review, and integration branch refs were reconciled to the same commit:

`f9eaefb63b136549186c1f249600303e76f99780`

Branches:
- `main`
- `review/control-contract-phase-2`
- `integration/reconcile-main-review-2026-12-20`

The integration commit preserves both original branch histories as a two-parent merge. A subsequent commit incorporated the eight-file local FFXI diagnostics/observation patch. The three remote branch names were then advanced to the same resulting commit. The local main worktree was fast-forwarded to that commit; the recovery worktree was also checked out on the integration branch at that commit. These facts establish aligned refs, not proof that every other clone or every local untracked file has been reconciled.

The previously local-only `PROJECT_CONTINUITY.md` is now tracked in this repository. Generated cache directories and generated character/catalog/trace data are not part of this reconciliation and should remain uncommitted unless separately reviewed and explicitly intended for publication.

## Original project vision and objectives

The broader vision is a durable, player-facing companion experience that can travel across games while adapting to each game's mechanics. The companion should have a persistent identity, personality distinct from its role, memories and relationships, and configurable interaction style. It should provide guidance and social presence while preserving player agency and respecting game/server authority. Candidate systems include event and witness memory, reputation, social graphs, selective persistence, narrative guidance, overlays/voice, configurable risk communication, and optional cross-world continuity. These remain product/design concepts; the FFXI implementation does not realize the full vision.

The Game Substrate direction is to separate shared concepts from game-specific adapters. The FFXI controller is the first practical integration, not the universal architecture itself. Distinguish mechanical capability from tactical choice, personality from role, requested action from executed action, and local observation from server-confirmed outcome.

## Architectural evolution

### 1. AzerothCore server module and WoW addon — July 2026

The first implementation was an original AzerothCore module named `mod-compainion`, built against pinned core revision `34a8bd6655c02448d3da6195dcd00647f634dde3`. Milestone 0.1 established a persistent companion record and summon/follow foundation. A separate test realm was scaffolded rather than modifying other realms.

Milestone 0.2 added bounded combat assistance: the companion assisted the owner's directly engaged valid target and did not independently choose enemies. Milestone 0.3A added Passive, Defensive, and Aggressive stances, explicit attack/follow behavior, target filters, and temporary reacquisition suppression. A separate client addon exposed audited commands and macro-backed draggable buttons. These are historical implementation/deployment phases, not the current Game Substrate codebase.

### 2. FFXI headless controller — December 2026

Work moved to FFXI after a live Hawtsforyou process was found to run from a vanished Downloads path. Its exact source could not be proven identical to the repository's earlier controller. The team therefore chose a controlled successor and did not restart or attach to the live process during the design phase.

The successor, `psms_ffxi_control_v1.py`, retains the existing `Controls` object and event loop as the sole gameplay decision-maker. It owns FFXI sockets and packet handling. A local interface is a typed transport boundary: same-user Unix socket, authenticated/versioned requests, allowlisted operations, bounded queue, event-loop-thread snapshots and writes, and structured lifecycle journaling. No shell/Python/raw-packet operations are exposed. Existing terminal semantics are preserved. Client acceptance, controller execution, transmission, and server confirmation remain separate outcomes.

The protocol evolved into a protocol-v2 request broker with request IDs, admission/lifecycle handling, deduplication, indeterminate outcomes, terminal delivery records, and heartbeat observation. Requests admitted before client disconnect are retained. Shutdown closes admission under synchronization and follows an explicit drain/cancel policy. Setter mutations capture committed controller results before reporting/journaling work that could fail. See `docs/control-contract-phase-2-remediation-plan.md` and `compainion_control/server.py`.

### 3. WHM capability and shadow system — December 20

The capability system is game-neutral at its contract layer, with an FFXI adapter and WHM as the sole job template. Extraction from LandSandBoat revision `38d0a402d071d927b8c7ef8ef3a90c7d1667cdcc` produced a local 302-entry catalog. The resolver separates potential, learned/unlocked, runtime availability, and executability, preserving unknowns rather than inferring missing evidence. A Character Capability Matrix presents the resolver's decisions rather than duplicating eligibility logic.

Optional shadow diagnostics capture sanitized, timestamped lifecycle evidence without influencing decisions or sending gameplay actions. Capture distinguishes decision, movement suspension/preparation, final check, actual datagram send, server evidence, cast completion, hold expiry, follow release, and movement resumption. Replay compares mechanical prediction with observed controller decisions and correlated server outcomes. Only Cure has a server outcome decoder. Catalogs, profiles, and traces are intended to remain local pending redistribution review.

## Current agreed architecture and established decisions

- **Controller ownership:** `Controls` remains authoritative for gameplay decisions. The transport/adapter submits typed requests and cannot form an alternate controller.
- **Thread ownership:** State snapshots and state-changing calls execute on the existing owner/event-loop thread.
- **Transport boundary:** local Unix-domain socket with same-user access/authentication and versioned, allowlisted protocol; the client never gets the FFXI socket or arbitrary execution.
- **Outcome truth:** request accepted, controller accepted/rejected, action transmitted, and server-confirmed are different facts. Unknown/timeout is not success. Retries preserve request-ID idempotency.
- **Compatibility:** legacy terminal commands retain their historical meaning. Follow, party acceptance, autoheal, autorest, and Raise acceptance are independent controls.
- **Game neutrality:** transport and capability contracts are reusable; FFXI behavior stays in an adapter. WHM is the only generated job template.
- **Shadow safety:** diagnostic capture is optional, local, sanitized, bounded, one-way, and disabled by default. It cannot affect controller decisions or dispatch actions.
- **Evidence discipline:** persistent character facts do not prove runtime readiness. Missing data remains unknown. Server evidence is separate from controller estimates.
- **Configuration UI:** identity and profile configuration are game-neutral and independent of AI model assignment. The Tkinter panel is an in-memory prototype; the later overlay uses one Qt Quick surface with LayerShellQt. Neither is connected to live gameplay.

The original high-level design includes proposals that were never approved or implemented (full persistent memory, social simulation, cross-game portal, AI inference, mod marketplace, and broad world-pressure controls). Treat them as product exploration, not current architecture.

## Historical recovery priority request

For subsequent work see the [Trust resumption checkpoint](JOB_CAPABILITY_CHECKPOINT.md#trust-resumption--2026-12-22).

### Required behavior

1. Recovery becomes a persistent obligation once automatic recovery begins, taking precedence over follow and ordinary combat.
2. Stay resting until HP and MP are fully recovered. Leader movement, combat, non-emergency damage, or leaving the resting radius must not make the companion stand or resume following.
3. Emergency Cure threshold is **40% HP or less, inclusive**.
4. Emergency Cure requires sufficient MP and a valid, alive, in-range target.
5. Return to recovery after emergency casting if recovery is incomplete, even when remaining MP is above the original 8 MP recovery trigger.
6. Preserve the obligation through casting, cooldowns, and temporary interruptions. Resume following only after full recovery.
7. Preserve manual overrides, death handling, automatic Raise acceptance, Weakness-aware recovery, spell timing, and diagnostic capture.
8. Add scenario regression tests, run the complete suite, update the engineering checkpoint, and report results.

### Current evidence and verification status · reconciled against main

At the historical PR #3 checkpoint, `main` was at `d0647c1be2a82198b2b3c98c639052401ecd5eef` (PR #3 squash merge). The user's local Steam Deck worktree was last confirmed at PR #2's commit `cf8f037b6e2599b303d327fda746987e386fdfda`; it has not yet been confirmed fast-forwarded to the latest documentation commit. Its untracked Python cache directories were deliberately left untouched.

The recovery implementation is present in `psms_ffxi_control_v1.py`, including `EMERGENCY_HP = 40` and persistent `recovering` state. The current `tests/control/test_companion_gameplay.py` contains explicit regressions for the OOM quiet period and full recovery/follow resumption, the 41% versus 40% emergency threshold, emergency Cure followed by return to rest, cancellation when HP changes before stand confirmation, KO/Raise/Weakness recovery, manual rest/unknown state, and autorest-off behavior. Adjacent tests cover stale observations, preparation/revalidation, rejected MP, and cast/follow timing. This corrects the stale statement below that the recovery edge-case matrix had not been exercised at all.

A local full-suite run reported by the user after the assertion correction passed **164 tests and 55 subtests**. The reproducible GitHub Actions workflow was added in PR #2; the push and pull-request checks passed, and the post-merge `main` workflow run `50738677944` completed successfully on `cf8f037`. PR #3's two branch checks (`50739534891` and `50739528408`) also passed. The merge-triggered `main` run `50739673009` was queued at the time of this update; its result must be checked separately. No test count is inferred from CI summaries.

This is strong offline regression and CI evidence, not live-game validation. It does not establish a real server's Cure timing, targetability, recast rules, or behavior under unrepresented runtime conditions. No live session or server operation was performed as part of this reconciliation.

Primary files:
- `psms_ffxi_control_v1.py`
- `tests/control/test_companion_gameplay.py`
- `JOB_CAPABILITY_CHECKPOINT.md`
- `RECONCILIATION_STATUS.md`
- `.github/workflows/tests.yml`
- `requirements-dev.txt`

## Formation adapter investigation · 2026-12-22

The [OPEN-059 source review](docs/ffxi-controller-traceability.md#open-059-movement-evidence) at CGS `f8d41bb` and LandSandBoat `38d0a402d0` found two distinct movement owners. Each Trust controller can replace its path. The PC event loop follows Exotaru and selects a payload before processing external writes. Offline checks reproduced local position advancement on a refresh tick and follow-off after a move was selected. Keep predicted pose, actual output and server observation separate.

### Offline formation checkpoint

After `c05db8b`, [in-memory layout and replay fixtures](PROJECT_DIRECTION_AND_PROGRESS.md#offline-formation-validation) check proposals against separate Trust and PC evidence. Preserve caller-supplied monotonic revisions and observation times. Route and pose inputs are simulated. An actor retains its native or controller owner throughout. Newer settings cannot bypass cast, rest or other protected states. Configuration persistence and real navigation remain open.

## Outstanding work and risks

1. Keep the [CGS Formation System design](PROJECT_DIRECTION_AND_PROGRESS.md#formation-system) separate from native F1 evidence. Next, review [group transition replay](PROJECT_DIRECTION_AND_PROGRESS.md#formation-roadmap) for competing routes and roster churn without dispatch. The [Trust worksheet](docs/ffxi-trust-live-results.md) now contains F1 evidence. Additional terrain, larger rosters and protected gameplay transitions remain open.
2. The [existing PC replay](docs/whm-shadow.md#a1-player-comparison--2026-12-22) lacks deployment provenance and measured Cure amounts. Keep any future evidence tied to verified versions. A live session requires operational authorization.
3. Preserve unknown runtime facts. In the WHM controller only Cure has correlated server outcome decoding, and zone permissions, actual server recast, targetability, some status restrictions, and other actions can remain unknown.
4. Keep generated catalogs, profiles, and traces local until licensing, privacy, and redistribution review is complete.
5. UI overlay rendering and interaction were not visually verified because PySide6/display access was unavailable. The configuration model/panel and overlay are separate from live FFXI control.
6. The AzerothCore module/addon line is an earlier working prototype with its own repositories and deployment history; it is not the current implementation target.

## Historical references and source-of-truth order

Use direct session evidence for what was requested, source/tests for what exists, and the durable checkpoint for what was tested. When those differ, do not promote an implementation claim to “verified” without a test result.

Historical Codex sessions referenced by the original continuity report:
- 2026-07-21: original AzerothCore module and realm scaffold.
- 2026-07-28: combat assistance, stances, module publication, addon and command controls.
- 2026-12-19 to 2026-12-20: FFXI/Game Substrate development, control contract, CLI, cast timing, configuration UI/overlay, and recovery-priority request.
- 2026-12-20: WHM capability system, shadow capture, and continuity reconstruction.

The original continuity report's local absolute filesystem paths and machine-specific transcript paths are intentionally not reproduced in this tracked project document.
