# CompAInion Project Status

**Status snapshot:** 2026-12-20  
**Repository:** `blAIneaidotme/compAInion-game_substrate`  
**Status baseline:** GitHub `main` at `25400e4e13a215ecc47ae02ba5283dd77884548c` when this document was prepared.

This is a current-state summary, not a replacement for the detailed reconciliation ledger or the preserved source conversations. It separates implemented work from product direction, test evidence, and unresolved questions.

## 1. Product objective

CompAInion is intended to be a persistent, configurable cast of AI companions who can participate in games, guide and assist players, and develop distinct identities, personalities, relationships, and shared histories. The intended system is not limited to FFXI, a White Mage, or a single controller.

The long-term design includes a common Game Substrate, game-specific adapters, player-governed permissions, persistent companion continuity, an Orchestrator, a portal/out-of-game experience, and multiple companions with distinct roles. Personal companions and simulated world NPCs have different relationship/consequence requirements.

**FFXI is the current proving ground. It is not the product definition.** No production cross-game compatibility is claimed at this stage.

The relationship between the Game Substrate, companion runtime, Orchestrator, and related PSMS work still needs explicit architectural reconciliation. This status document does not silently settle that boundary.

## 2. Current implementation

### 2.1 FFXI controller — most mature integration

The active controlled successor is `psms_ffxi_control_v1.py`; its deterministic `Controls` logic remains the sole gameplay decision-maker.

Implemented FFXI behavior includes:

- Party invitation handling and party-state awareness.
- Following, leader-position observation, movement, and safe holding.
- White Mage automatic healing and server-result confirmation.
- Cast-duration/recast timing and follow holds around casting.
- Automatic resting and recovery, including recovery through the relevant action/cooldown gates.
- Emergency Cure with the existing HP, MP, target, life, position, and range validation.
- KO handling and recovery behavior.

**Live-game evidence recorded in the conversations:** party acceptance and follow behavior; successful automatic Cure; automatic resting and recovery; emergency Cure triggered by deliberately lowering player HP; and subsequent KO/recovery behavior. The user explicitly confirmed the forced emergency-Cure test worked. These observations are not a substitute for a reproducible automated test or a claim that every live scenario has been verified.

A later trace investigation established that a suspected follow-release regression was not a defect: cast holds released with follow enabled; recovery then took priority, and KO subsequently disabled follow. The user confirmed the observed behavior was correct. Preserve this distinction unless new evidence contradicts it.

### 2.2 Local control interface

The `compainion_control/` package contains the local control interface, protocol, service, FFXI bridge, and journal. The documented interface work includes:

- Authenticated same-user local IPC.
- Bounded request handling and deduplication.
- Request lifecycle tracking and audit/health information.
- Read operations and independent mode-setting operations, plus a party-leave action.

The underlying control interface is further along than the operator-facing experience. A finished, discoverable user interface/CLI for all supported operations is not yet established.

### 2.3 Capabilities

The `compainion_capabilities/` package contains game-neutral capability contracts and FFXI-specific extraction, resolution, and job material.

- The current FFXI White Mage matrix contains 302 entries.
- Cure is the only matrix entry currently modeled as a controller binding.
- Other jobs, game adapters, and a dynamic capability discovery/validation system remain incomplete.

### 2.4 Capture and shadow diagnostics

Optional diagnostic capture and offline shadow analysis exist. The design is deliberately one-way: the deterministic controller makes gameplay decisions; diagnostics observe sanitized facts and assess outcomes. Capture is disabled by default, bounded, and sanitized. Offline replay must not issue gameplay commands.

The diagnostics are useful engineering instrumentation, not an autonomous AI gameplay architecture.

### 2.5 Configuration and user experience

`compainion_config/` contains a configuration model, a Tkinter panel, and a transparent Qt/LayerShell overlay prototype. These are early UI components. They are not yet a complete production portal, integrated in-game interface, persistent settings system, or full operator experience.

## 3. Validation and evidence

### Automated/offline validation

- Development dependencies are declared in `requirements-dev.txt`.
- `.github/workflows/tests.yml` runs `python -m pytest -q` on Python 3.12.
- The latest recorded main-branch workflow at the status baseline completed successfully: [GitHub Actions run 50739806032](https://github.com/blAIneaidotme/compAInion-game_substrate/actions/runs/50739806032).
- Earlier local test runs recorded in the project conversations include 164 tests with 55 subtests, and a later 174-test full-discovery run during the observation-refresh work. Those counts belong to their respective code checkpoints; do not present them as a fresh test count for every subsequent commit.

A green offline test suite establishes only the behavior covered by those tests. It does not establish live-server packet semantics, performance under every game condition, or compatibility with another game.

### Live-game validation

Live FFXI observations are recorded in the preserved conversations and diagnostic artifacts. They include successful healing, follow, rest/recovery, emergency Cure, and KO/recovery behavior. The latest live evidence must be interpreted chronologically; a later capture may supersede an earlier diagnosis.

Live testing is separate from offline tests. Do not launch the controller, contact the game server, or change live gameplay/account state without explicit authorization.

## 4. Repository and reconciliation state

At this status baseline:

- GitHub `main` is `25400e4e13a215ecc47ae02ba5283dd77884548c`.
- PR #1 corrected the OOM recovery position-refresh packet assertion.
- PR #2 added reproducible development dependencies and offline CI.
- PR #3 reconciled the continuity record with the recovery verification and CI evidence.
- The merge-triggered main CI run for the continuity correction succeeded.

The historical `e2729907bdc80e80976b8df5242e3e74eac62ec4` checkpoint is an ancestor of current main, not an unmerged competing mainline. The branches `review/control-contract-phase-2` and `integration/reconcile-main-review-2026-12-20` still exist at that historical checkpoint; other historical branches also remain. Their existence is intentional preservation, not evidence that current main is still divergent.

**Local checkout caveat:** the Steam Deck checkout was last explicitly confirmed at `cf8f037b6e2599b303d327fda746987e386fdfda`. It was not verified at the later `25400e4` status baseline. Do not claim that the physical checkout is synchronized until it has been checked.

### Documentation caveat

The repository contains multiple status documents written at different times. In particular, `BLAINEAI_ACCOUNT_PROGRESS_UPDATE.md` contains an older description of divergent branches and should be read as a historical snapshot, not current GitHub state. `PROJECT_CONTINUITY.md`, `JOB_CAPABILITY_CHECKPOINT.md`, and `RECONCILIATION_STATUS.md` each serve different purposes and should not be treated as identical sources of truth.

The reconciliation ledger records 113 concepts, 42 decisions, and 58 open issues. It also notes that the original large design conversation was reviewed selectively rather than fully reconciled. Therefore, repository documentation reconciliation is **not complete** merely because the ledger exists. The extracted source conversations remain authoritative context for recovering intent and resolving contradictions.

## 5. Major product gaps

The following are not yet established as production implementations:

1. Persistent companion identity, memory, relationship, and shared-experience services.
2. The portal/out-of-game companion experience and its relationship to the Orchestrator.
3. Multiple personal companions with coordinated roles and durable continuity.
4. A complete player-facing permission and configuration experience.
5. Broad game adapters and verified cross-game continuity.
6. Full job/capability coverage and a dynamic model of what each game integration can observe and execute.
7. A finished UI/operator workflow for starting, configuring, monitoring, and controlling companions.
8. A reconciled architectural boundary between Game Substrate, companion runtime, Orchestrator, and related PSMS components.

These gaps are product and architecture work, not reasons to discard the working FFXI integration.

## 6. Important FFXI engineering questions

### Observation freshness and healing responsiveness

Position and vitals freshness checks are safety gates and must remain meaningful. The controller has been changed to request observations ahead of their expiry rather than weakening the validity thresholds. The map transaction cadence and server response behavior still bound the actual update rate.

A dedicated, target-specific party HP/MP query has **not** been verified. The suspected outgoing request opcode and response path must be checked against the exact pinned LandSandBoat source revision and handler behavior. Do not infer semantics from packet names or third-party packet tables alone. In particular, the historical `0x76` request label conflicts with standard packet references; `0x78` is documented as the party-list request, but the party structure response does not itself provide member vitals. The proposed targeted query/response path remains unproven until the pinned server source is inspected.

The desired healing decision cycle is to use passive/background observations for ongoing awareness, then obtain the freshest authoritative target HP information when the spell/recast and action gates permit a heal decision—if the server actually exposes a safe, supported request for it. If not, the implementation must continue to use validated observations and report the real latency limitation. Preserve recovery, emergency Cure, target identity, life, range, position, and cast-hold rules.

### Zone transitions

A zone change can leave the companion with stale state from the previous zone. Correct transition detection, invalidation of old observations, and safe re-acquisition are still areas to investigate. Do not assume that issuing arbitrary movement commands or blindly walking forward is a valid zone-transition mechanism.

### Operator experience

The user has explicitly identified the need for an interface so they do not have to remember login and mode commands. Startup, session lifecycle, configuration, status, and mode control should become discoverable and coherent rather than relying on memorized terminal commands.

## 7. Engineering principles and constraints

- Keep the product vision broader than the current FFXI adapter.
- Keep companion identity/personality separate from game job and tactical role.
- Keep player preferences and permissions explicit; personality must not grant authority.
- Keep the deterministic `Controls` implementation as the current gameplay decision-maker unless an explicit architectural change is designed and validated.
- Preserve known-good behavior and regression coverage; do not relabel user-confirmed intended behavior as a bug.
- Preserve historical source, branches, captures, and unique work during reconciliation. Inventory before any destructive or history-rewriting operation.
- Separate offline verification, live-game observations, and unverified server assumptions.
- Do not weaken freshness, target, range, life, recovery, or cast-hold safety gates to mask observation latency.
- Do not launch live gameplay/controller/server operations or modify accounts without explicit authorization.
- Do not claim cross-game support until a second adapter and its behavior are actually implemented and validated.

## 8. Orientation and next engineering priorities

The next work should advance the product architecture without destabilizing the proven FFXI behavior:

1. **Finish source-of-truth reconciliation.** Read and cross-reference the preserved design conversations, reconciliation ledger, capability checkpoint, continuity record, and implementation. Resolve contradictions with provenance; do not flatten historical context into unsupported claims.
2. **Close the FFXI observation-query investigation.** Obtain or locate the exact pinned LandSandBoat source and verify the outgoing request handler, target addressing, response behavior, rate limits, and party-member support. Only then design and test a targeted HP query and integrate it into the existing healing decision cycle.
3. **Define the shared companion/substrate contracts.** Identify which concepts are game-neutral (identity, memory, relationships, permissions, capabilities, events, companion lifecycle) and which belong to a game adapter. Preserve the deterministic FFXI controller behind those boundaries.
4. **Turn the existing configuration/interface work into a coherent operator experience.** Make startup, session status, configuration, and supported mode controls discoverable, while keeping permission boundaries explicit.
5. **Prioritize the next FFXI reliability work from evidence.** Investigate zone transitions and observation freshness without weakening the existing safety checks.
6. **Only then expand the adapter surface.** Treat another game as a deliberate adapter project with explicit contracts and tests, not as proof supplied by architectural similarity.

This order is a working engineering priority, not a declaration that every product-level decision has already been made.

## 9. Source documents

- `README.md` — repository overview and entry point.
- `PROJECT_CONTINUITY.md` — continuity and verification checkpoints.
- `RECONCILIATION_STATUS.md` — living concept, decision, and open-issue ledger.
- `JOB_CAPABILITY_CHECKPOINT.md` — job and capability progress.
- `BLAINEAI_ACCOUNT_PROGRESS_UPDATE.md` — historical account/project progress snapshot.
- `docs/control-interface-architecture.md` — local control interface architecture.
- `docs/control-contract-phase-2-remediation-plan.md` — control-contract remediation history and plan.
- `docs/ffxi-controller-traceability.md` — controller behavior/source traceability.
- `docs/job-capabilities.md` — job capability model and data.
- `docs/whm-shadow.md` — capture and shadow-analysis behavior.
- `extracted_chats/` — preserved source conversations and original context.

When a statement in a historical status snapshot conflicts with current source, tests, or Git history, record the discrepancy and its provenance. Do not silently erase the history or promote an unverified assumption to fact.
