# CompAInion Project Status

## Unified development checkpoint · 2026-12-22

`integration/cgs-unified` combines the preserved Trust/formation and manual Fields of Valor branches without merge conflicts. The user-reported combined offline suite discovered 214 tests: 213 passed, one skipped (reason not established), zero failures. Staged and unstaged whitespace checks produced no diagnostics. The original branches remain preserved; canonical main has not been merged. Formation remains advisory/offline; live navigation, FoV registration confirmation, event timeout/recovery and leader-action observation remain open. Historical counts below refer to earlier checkpoints.

**Status snapshot:** 2026-12-22
**Repository:** `blAIneaidotme/compAInion-game_substrate`
**GitHub main at resumption** — `7a3badb`
**Documentation work:** PR #4, `docs/project-readme-and-status`, remains an open documentation branch targeting `main`. The local resumption branch also includes the recovered [WHM review](docs/whm-capability-and-state-investigation.md). All 302 inventory rows matched the pinned extractor.

This is the concise current-state and resumption record. It does not replace the detailed [orientation](PROJECT_ORIENTATION.md), [reconciliation ledger](RECONCILIATION_STATUS.md), [capability checkpoint](JOB_CAPABILITY_CHECKPOINT.md), or source conversations.

## FFXI Trust research

[Resumption record](JOB_CAPABILITY_CHECKPOINT.md#trust-resumption--2026-12-22) · [Source findings](docs/ffxi-trust-checkpoint-02.md) · [Validation ledger](docs/ffxi-trust-live-results.md)

The source audit covers 122 scripts and 440 gambit registration sites. Nine requests fail the assigned NPC spell-list check. The PC matrix remains at 302 rows. All 12 live cases are unrun. The [native F1 audit and diagnostic](docs/ffxi-trust-live-validation.md#native-execution-path) supersede the manual predecessor comparison. The [isolated map build](docs/ffxi-trust-live-validation.md#isolated-native-build) linked successfully and passed the native capture checks. All 12 synthetic movement states matched the original controller. The next step is a separate test environment with its own database, services and zone meshes for startup and capture verification. The [PC baseline](docs/ffxi-trust-evidence.md#player-comparisons-for-checkpoint-03) now covers the turn and return and a cropped Cure replay. The local integration suite passed 182 tests and 61 subtests, including 13 restored regressions. The native link test passed separately. Manual Fields of Valor work has since been preserved and merged into the unified development branch.

## Formation System · offline validation

[CGS-114](RECONCILIATION_STATUS.md#formation-capabilities) records five player-centered layouts and a Native option where supported. The [architecture](PROJECT_DIRECTION_AND_PROGRESS.md#formation-system) separates slot assignment, spacing, movement, preferences and game integration. Existing PC follow and native Trust behavior remain unchanged. No formation UI, persistence or movement binding exists. The [source comparison](PROJECT_DIRECTION_AND_PROGRESS.md#formation-adapter-capabilities) found no safe mixed-group dispatch. The [offline prototype](PROJECT_DIRECTION_AND_PROGRESS.md#offline-formation-validation) passed 25 tests across configurable layouts, preferences, protected ownership and replay. This checkpoint passed 207 tests including the existing C++ probe. OPEN-059 remains open. Next is group transition replay without dispatch. Native F1 remains a separate, unrun validation task.

## 1. Project objective and repository role

CompAInion's long-term direction is a persistent, configurable cast of AI companions with distinct identities, personalities, roles, relationships, and continuity, able to guide or participate in supported games. The intended product includes a reusable Game Substrate, game-specific adapters, player-governed permissions, persistent companion continuity, an Orchestrator, a portal/out-of-game experience, and multiple companions.

**FFXI is the current proving ground, not the product definition.** This repository currently implements a prototype and evidence boundary for FFXI companion control and WHM capability evaluation. It is not yet the production shared companion-intelligence runtime or a multi-game platform.

The later project reconciliation treats PSMS server management and the Game Substrate as independent projects. Do not assume the Game Substrate is a PSMS subsystem or that both share a runtime. Boundaries among the Game Substrate, companion runtime, and Orchestrator remain unresolved and require explicit architectural reconciliation. Personal companions and simulated world NPCs are distinct concepts.

## 2. Current implementation

### 2.1 FFXI controller

The active controlled successor is `psms_ffxi_control_v1.py`. Its deterministic `Controls` logic remains the sole gameplay decision-maker and owns the current FFXI control loop and game-protocol interaction.

Implemented behavior includes party handling, following/movement and safe holds, WHM Cure, cast timing/holds, automatic rest and persistent recovery, emergency Cure, and KO/Raise-related recovery behavior. The current emergency-Cure controller threshold is **40% HP inclusive**, subject to its existing MP, target, life, position, range, freshness, and action gates. Do not substitute the stale 30% wording found in an earlier historical proposal.

Live FFXI observations recorded in project conversations include party acceptance/follow, automatic Cure, resting/recovery, a deliberately triggered emergency Cure (confirmed by the user), and KO/recovery behavior. These are operator-run observations, not a reproducible test suite and not proof that every current source revision is identical to a previously running process. A suspected follow-release regression was investigated and was not a defect: cast holds released with follow enabled, recovery took priority, and KO then turned follow off. Do not reopen that diagnosis without new evidence.

The repository copy of the controlled successor is not proven identical to the historical process launched from a Downloads path that no longer exists. Treat live evidence as revision-bounded unless the deployed source identity is established.

### 2.2 Local control interface

`compainion_control/` implements a local protocol-v2 interface with a Unix-domain socket service, typed allowlisted requests, bounded request handling, request deduplication, lifecycle/journal/health tracking, an FFXI adapter, and a narrow CLI.

The interface has seven read operations: `status`, `vitals`, `party`, `target`, `controller_modes`, `capabilities`, and `recent_events`. It has five independent mode setters: `set_autoheal`, `set_autorest`, `set_follow`, `set_party_accept`, and `set_raise_accept`. The CLI currently exposes a narrower command surface, including party leave; do not imply that every adapter operation is exposed as a finished CLI command.

The setters change local controller state and allow existing controller logic to act later. They do not directly execute Cure or establish a server-confirmed game action. Generic `supported_command` dispatch and direct Cure execution were deferred. The existing event loop owns `Controls`; the interface is not a second gameplay decision-maker and does not expose shell/Python execution, raw packets, or the FFXI socket.

The architecture record contains both confirmed decisions and historical proposals. In particular, its early operation list must not be mistaken for the narrower implemented successor. Whether same-UID peer credentials are sufficient or per-agent credentials/scopes are required remains unresolved.

### 2.3 WHM capability evaluator

`compainion_capabilities/` contains game-neutral capability contracts and FFXI-specific extraction, resolution, matrix projection, sanitized observation models, and Cure capture/replay.

The extractor is pinned to LandSandBoat revision `38d0a402d071d927b8c7ef8ef3a90c7d1667cdcc`. The extracted WHM route contains **302 entries** across spells, abilities, shared weapon skills, traits, skills, and Trust rows. The generated catalog is an ignored local artifact, not a tracked catalog. The inventory is the complete output of this extractor's WHM template, not proof of complete mechanics coverage or character-specific executability.

The WHM capability, command, and companion-state investigation is now complete
as an investigation. Its [report](docs/whm-capability-and-state-investigation.md)
and [302-row machine-readable inventory](docs/whm-capability-inventory.csv)
are the detailed evidence records. They identify native invocation, modeled
requirements, state dependencies, controller support, source provenance, and
uncertainties. Investigation completion does not mean WHM action execution or
capability coverage is complete.

**Cure is the only active capability row currently modeled as a controller binding.** Cure's controller path has its own target, range, MP, freshness, cast, and controller-state gates. There is no general capability-driven dispatcher for the other catalog entries.

Preserve the model's distinctions:
- potential/job-template membership;
- eligibility and modeled mechanical prerequisites;
- learned/unlocked progression and equipment evidence;
- current mechanical availability;
- controller support and controller-specific checks;
- executable status, including permission;
- requested, accepted, executed/transmitted, and server-confirmed outcomes.

These are not interchangeable. Unknown, missing, stale, or conflicting evidence remains unknown. Tactics can rank/advice but cannot change mechanical eligibility or permission. Technical capability does not imply player authorization.

The current controller binding remains Cure only. Catalog membership does not
show that a character has learned or equipped an action, can use it now, is
authorized to use it, or received server confirmation. Offline resolver tests
exercise supplied snapshots; they do not establish live server acceptance.

### 2.4 Capture, shadow diagnostics, and configuration

The optional WHM capture producer is disabled by default and emits bounded, sanitized observations. Matrix/resolver/shadow replay operate offline. Replay has no feedback path into gameplay and cannot dispatch actions. Only Cure currently has a correlated server-outcome decoder; other capabilities must not inherit that assurance.

`compainion_config/` contains an in-memory game-neutral profile model and early Tkinter/Qt/LayerShell UI prototypes. These are not persistent identity/personality/memory services, a production portal, or a finished integrated operator interface.

## 3. WHM findings and next engineering decision gates

The investigation has established the available evidence surface and clarified
the protocol. The controller already sends `0x076` from
`Controls.refresh_observations()` when roster/vitals refresh is due; its current
policy prefetches at nine seconds of vitals age and enforces a five-second
minimum request interval. The immediate engineering objective is to review
whether that existing trigger/cadence is appropriate under verified deployment
behavior. This is a decision gate, not an approved polling change.

Treat three command surfaces separately:

1. **Native FFXI commands and actions:** exact player-facing syntax, game mechanics, targets, prerequisites, and server behavior.
2. **Companion/controller terminal commands:** what the running controller parser accepts, exact syntax/aliases, parameters, and side effects.
3. **Local typed control-interface operations:** protocol operations available to authorized local clients. They are not automatically equivalent to either native game commands or terminal commands.

The report preserves three command surfaces: native FFXI commands/actions,
`Controls.command()` terminal input, and local typed `compainion_control/`
operations. It also separates potential, character learning/unlock/equipment,
runtime mechanical availability, controller support, player authorization,
request/acceptance, transmission/execution, and server-confirmed outcome.
These distinctions must remain intact in future work.

The pinned LandSandBoat source establishes that outgoing `0x076
GROUP_LIST_REQ` calls `CParty::ReloadPartyMembers`; S2C `0x0DD` group-list
packets carry party member HP/MP. Outgoing `0x078` returns group identity, not
vitals. Targeted `0x016 CHARREQ` can return entity HP percentage, but not exact
HP or MP. The current controller does not use that targeted entity update as
Cure vitals. These are pinned-source facts, not a claim about deployed server
parity or rate limits. No new polling or query strategy has been implemented.

The controller's existing 10-second vitals and 3-second target-position
freshness gates remain implementation facts. Requesting a snapshot does not
refresh cached timestamps; only accepted observations do. The targeted
`0x016` entity request is not used as Cure vitals. The report does not authorize
a cadence change or weaken these gates.

### Evidence required before changing observation refresh

1. Establish whether the operational server and client path match the pinned source. The local source handler has no explicit request throttle, which does not establish the absence of a deployment or surrounding-stack limit.
2. Measure candidate request cadence, reply latency, packet behavior, and server impact using an authorized, revision-identified capture before proposing a polling change.
3. Preserve the strict freshness semantics: request time is not observation time. Correlate each accepted response to its packet source, receive timestamp, member identity/index, and the decision that consumes it; `0x0DD` has no request correlation token.
4. Evaluate behavior against existing gates and add offline tests before any later implementation proposal. Offline tests cannot establish live response cadence or rate limits.
5. Review the proposed design and safety impact before changing controller behavior.

### Further WHM evidence gaps

The capability report records unresolved action-specific Lua/runtime mechanics,
Trust eligibility, gear/acquisition routes, dynamic recast modifiers, active
deployment settings, and complete status/effect rules. Choose any next WHM
capability for deeper investigation only after specifying the required source,
character-state, test, and live-correlation evidence. This status does not
select an implementation design or authorize a capability dispatcher.

The completed investigation did not authorize a polling change, capability
dispatcher, governance policy, controller launch, or live-game action. Those
remain separate review and authorization gates.

## 4. Validation and evidence boundaries

The test suite covers several independent layers:

- `tests/capabilities/test_white_mage.py`: modeled WHM resolution, evidence handling, and synthetic Cure cases.
- `tests/capabilities/test_matrix.py`: matrix projection of the resolver.
- `tests/capabilities/test_shadow.py`: sanitized replay, correlation, and comparison.
- `tests/capabilities/test_live_capture.py`: bounded sanitized observation capture and replay isolation.
- `tests/control/test_companion_gameplay.py`: controller behavior with constructed packets/state, including recovery, emergency Cure, follow, freshness, and cast lifecycle.
- `tests/control/test_cast_timing.py`: configured cast durations and hold/release sequencing.
- `tests/control/test_control_interface.py`: protocol, broker, execution/delivery state, shutdown races, journal health, and adapter behavior.

These tests establish local behavior under fixtures and simulations. They do not establish LandSandBoat runtime behavior, deployed configuration, or actual server outcomes. Historical counts (including 158, 174, and the later 177-pass report) belong to particular checkpoints. The orientation process did not rerun tests; do not report any of those as a fresh result for the current revision.

Live-game evidence is separately documented in conversations and checkpoints. The [historical trace review](docs/whm-shadow.md#a1-player-comparison--2026-12-22) found six correlated finishes. Exact running revisions and HP gains remain unknown. Do not conflate an operator's live observation with a revision-correlated capture or server-confirmed result.

No game process, server, account, or live configuration was contacted or changed during the orientation.

## 5. Historical repository state at orientation

- Canonical GitHub `main` was observed at `25400e4e13a215ecc47ae02ba5283dd77884548c`.
- PRs #1–#3 were merged into main; PR #3 includes the continuity-record reconciliation/correction and its merge-triggered CI passed.
- PR #4, [Add project README and current status overview](https://github.com/blAIneaidotme/compAInion-game_substrate/pull/4), is the documentation branch containing `README.md`, `PROJECT_STATUS.md`, and the orientation record. It is open and targets `main`; these documents are not part of canonical main until merged.
- The orientation worktree was `/tmp/compainion-recovery-phase2`, branch `integration/reconcile-main-review-2026-12-20`, commit `e2729907bdc80e80976b8df5242e3e74eac62ec4`, clean of tracked changes and ordinary untracked files at inspection.
- That worktree's local `origin/main` ref was stale at `cf8f037`, while GitHub canonical main was `25400e4`. A separate local `main` checkout at `cf8f037` had untracked `__pycache__` directories.
- The preserved `integration/reconcile-main-review-2026-12-20` and `review/control-contract-phase-2` checkpoints were at `e272990`; they are historical checkpoints, not canonical main.
- The Steam Deck checkout was last explicitly confirmed at `cf8f037b6e2599b303d327fda746987e386fdfda`. It was not verified at the later GitHub main revision. Check the actual checkout before claiming synchronization.

These are dated facts from the orientation, not a substitute for checking current GitHub refs and local worktrees before future changes.

## 6. Historical records and audit limits

The repository preserves exported conversations in `extracted_chats/`, as well as chronological engineering and reconciliation records. They are important source material for recovering user intent and decision provenance.

The orientation inspected the major current engineering documents, relevant source/package APIs, test names and boundaries, the pinned LandSandBoat checkout, branch graph, and selected original conversations. It did **not** complete a line-by-line audit of every exported conversation or every local Codex archive. The Codex archive inventory found 83 files, 71 matching broad project keywords; those 71 session files were not fully read. The reconciliation ledger itself also acknowledges selective review of the original large design conversation.

Therefore:
- Do not claim that the full project history has been reconciled.
- Distinguish explicit user decisions from assistant proposals, implementation, tests, and live evidence.
- When a requirement's provenance is unclear, locate the relevant exported conversation or Codex session rather than guessing.
- Preserve historical snapshots and explain when newer evidence supersedes them; do not silently rewrite history.

The user is organizing exported chats from different ChatGPT accounts into separate folders to make account/source provenance easier to identify. This is an in-progress organization task, not yet a completed repository audit or a claim that every conversation has been classified.

## 7. Important unresolved work beyond the immediate WHM investigation

- Match future authorized traces to the running controller and deployment revisions, with independent recovery measurements.
- Reassess the existing `0x076` party-vitals refresh cadence only after deployment parity, cadence/rate, freshness, and observation-correlation questions are answered. Do not treat the source finding as an approved request strategy.
- Review the detailed WHM report and select any further action-specific source investigation; keep unresolved mechanics and unknown character state explicit.
- Resolve formation authority and navigation evidence per actor, spacing calibration and profile identity in [OPEN-059–061](RECONCILIATION_STATUS.md#open-issue-register).
- Investigate zone-transition detection, stale-state invalidation, and safe re-acquisition.
- Improve the operator experience so startup, lifecycle, status, and mode controls are discoverable rather than dependent on memorized terminal commands.
- Resolve the control-interface authentication question: same-UID peer credentials versus per-agent credentials/scopes.
- Continue the broader architecture reconciliation for companion identity/continuity, Orchestrator, portal, substrate contracts, and future adapters after the WHM evidence model is reviewed.

## 8. Engineering constraints

- Keep the broader product vision distinct from the current FFXI implementation.
- Keep identity/personality separate from job, role, and tactical strategy.
- Keep mechanical capability, controller support, player authorization, and server outcome separate.
- Keep deterministic `Controls` as the current gameplay decision-maker unless an explicit architectural change is reviewed and validated.
- Preserve known-good behavior and regression coverage; do not reopen user-confirmed intended behavior without new evidence.
- Preserve unknown and stale observations as unknown.
- Separate offline tests, live observations, and server-confirmed outcomes.
- Do not weaken freshness, target, range, life, recovery, or cast-hold gates to mask observation latency.
- Do not launch the live controller, contact a game server, or change live gameplay/account state without explicit authorization.
- Do not claim cross-game support until another adapter is implemented and validated.

## 9. Source documents

- [README.md](README.md) — project overview and starting route.
- [PROJECT_DIRECTION_AND_PROGRESS.md](PROJECT_DIRECTION_AND_PROGRESS.md#formation-system) — Formation System architecture, preset library and roadmap.
- [PROJECT_ORIENTATION.md](PROJECT_ORIENTATION.md) — detailed orientation, implementation map, branch facts, discrepancies, and audit limits.
- [RECONCILIATION_STATUS.md](RECONCILIATION_STATUS.md) — living concept/decision/open-issue ledger; not finalized architecture.
- [JOB_CAPABILITY_CHECKPOINT.md](JOB_CAPABILITY_CHECKPOINT.md) — chronological capability and engineering history.
- [docs/whm-capability-and-state-investigation.md](docs/whm-capability-and-state-investigation.md) and [docs/whm-capability-inventory.csv](docs/whm-capability-inventory.csv) — detailed WHM evidence report and complete extracted inventory.
- [PROJECT_CONTINUITY.md](PROJECT_CONTINUITY.md) — historical continuity and verification checkpoints; read chronologically.
- [BLAINEAI_ACCOUNT_PROGRESS_UPDATE.md](BLAINEAI_ACCOUNT_PROGRESS_UPDATE.md) — historical account/project progress snapshot; contains stale repository-state claims.
- [docs/control-interface-architecture.md](docs/control-interface-architecture.md) — local control-interface decisions, proposals, and implementation context.
- [docs/control-contract-phase-2-remediation-plan.md](docs/control-contract-phase-2-remediation-plan.md) — remediation design/history; proposals are not implementation proof.
- [docs/ffxi-controller-traceability.md](docs/ffxi-controller-traceability.md) — historical controller audit and [current formation movement evidence](docs/ffxi-controller-traceability.md#open-059-movement-evidence).
- [docs/job-capabilities.md](docs/job-capabilities.md) — capability model and matrix.
- [docs/whm-source-map.md](docs/whm-source-map.md) — pinned source provenance and extracted inventory.
- [docs/whm-shadow.md](docs/whm-shadow.md) — capture/replay workflow and evidence limits.
- `extracted_chats/` — exported source conversations; use when decision provenance needs recovery.

When records conflict, establish their date and scope, then trace the claim into current source, tests, Git history, and original user-authored conversations. Never treat a historical resume note or assistant-generated proposal as current approved state by default.
