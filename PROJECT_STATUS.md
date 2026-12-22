# CompAInion Project Status

**Status snapshot:** 2026-12-20  
**Repository:** `blAIneaidotme/compAInion-game_substrate`  
**GitHub baseline inspected:** canonical `main` at `25400e4e13a215ecc47ae02ba5283dd77884548c`.  
**Documentation work:** PR #4, `docs/project-readme-and-status`, remains an open documentation branch targeting `main`. This status file is on that PR branch until the PR is merged.

This is the concise current-state and resumption record. It does not replace the detailed [orientation](PROJECT_ORIENTATION.md), [reconciliation ledger](RECONCILIATION_STATUS.md), [capability checkpoint](JOB_CAPABILITY_CHECKPOINT.md), or source conversations.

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

The extractor is pinned to LandSandBoat revision `38d0a402d071d927b8c7ef8ef3a90c7d1667cdcc`. The extracted WHM route contains **302 entries** across spells, abilities, shared weapon skills, traits, skills, and Trust rows. The generated catalog is an ignored local artifact, not a tracked catalog. The 302-entry inventory is a starting point for investigation, not proof of complete coverage or executability.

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

### 2.4 Capture, shadow diagnostics, and configuration

The optional WHM capture producer is disabled by default and emits bounded, sanitized observations. Matrix/resolver/shadow replay operate offline. Replay has no feedback path into gameplay and cannot dispatch actions. Only Cure currently has a correlated server-outcome decoder; other capabilities must not inherit that assurance.

`compainion_config/` contains an in-memory game-neutral profile model and early Tkinter/Qt/LayerShell UI prototypes. These are not persistent identity/personality/memory services, a production portal, or a finished integrated operator interface.

## 3. Commands and observable state: immediate investigation boundary

The immediate engineering objective is to establish **what WHM can actually do, how each capability is invoked, and what character/companion state is required to know whether it is available**. Governance must follow that evidence, not precede it with abstract or imagined permissions.

Treat three command surfaces separately:

1. **Native FFXI commands and actions:** exact player-facing syntax, game mechanics, targets, prerequisites, and server behavior.
2. **Companion/controller terminal commands:** what the running controller parser accepts, exact syntax/aliases, parameters, and side effects.
3. **Local typed control-interface operations:** protocol operations available to authorized local clients. They are not automatically equivalent to either native game commands or terminal commands.

The state investigation must distinguish job potential, character progression/learning, equipment, current statuses, resources, recasts, target identity/life/range/zone, observation freshness, controller support, current eligibility, permission, request/acceptance, transmission, and server confirmation. Determine which facts are actually observable and from which source. Unknown or stale state must remain unknown.

The current Cure path still requires fresh caster and target vitals through its controller checks. The capability/shadow package does not bypass those checks. A targeted party-member HP/MP query has **not** been established by the repository evidence; verify request/response semantics against the exact pinned LandSandBoat source before assuming such a query exists or implementing it.

### WHM investigation sequence

1. Audit the native WHM source catalog and mechanics against the pinned LandSandBoat revision, including spells, job abilities, traits, skills, items/equipment-mediated actions, targeting, prerequisites, and restrictions.
2. Map each capability to exact native command/action syntax and separately to existing companion terminal commands and typed interface operations.
3. Define required character and runtime state, including what is observable, freshness, provenance, and unknown conditions.
4. Separate game mechanics, character availability, controller support, runtime eligibility, tactical suitability, player authorization, and server-confirmed outcomes.
5. Cross-check findings against implementation, tests, source provenance, and any revision-correlated live evidence. Synthetic tests, static source extraction, operator observations, and server-confirmed outcomes are distinct evidence classes.
6. Present the capability/state model and unresolved decisions for review **before designing governance or changing implementation**.

No implementation, controller launch, game-server contact, or live-game action is authorized by this investigation sequence.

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

Live-game evidence is separately documented in conversations and checkpoints. The shadow guide records that review of an authorized real trace through the current shadow pipeline remains outstanding. Do not conflate an operator's live observation with a revision-correlated capture or server-confirmed result.

No game process, server, account, or live configuration was contacted or changed during the orientation.

## 5. Repository and documentation state at this snapshot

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

- Review an authorized real Hawtsforyou capture through the shadow pipeline and correlate it with the exact deployed source revision.
- Verify whether a safe, supported targeted party HP/MP query exists in the pinned server source; preserve current freshness gates until evidence supports a change.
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
- [PROJECT_ORIENTATION.md](PROJECT_ORIENTATION.md) — detailed orientation, implementation map, branch facts, discrepancies, and audit limits.
- [RECONCILIATION_STATUS.md](RECONCILIATION_STATUS.md) — living concept/decision/open-issue ledger; not finalized architecture.
- [JOB_CAPABILITY_CHECKPOINT.md](JOB_CAPABILITY_CHECKPOINT.md) — chronological capability and engineering history.
- [PROJECT_CONTINUITY.md](PROJECT_CONTINUITY.md) — historical continuity and verification checkpoints; read chronologically.
- [BLAINEAI_ACCOUNT_PROGRESS_UPDATE.md](BLAINEAI_ACCOUNT_PROGRESS_UPDATE.md) — historical account/project progress snapshot; contains stale repository-state claims.
- [docs/control-interface-architecture.md](docs/control-interface-architecture.md) — local control-interface decisions, proposals, and implementation context.
- [docs/control-contract-phase-2-remediation-plan.md](docs/control-contract-phase-2-remediation-plan.md) — remediation design/history; proposals are not implementation proof.
- [docs/ffxi-controller-traceability.md](docs/ffxi-controller-traceability.md) — controller behavior/source traceability for an earlier baseline.
- [docs/job-capabilities.md](docs/job-capabilities.md) — capability model and matrix.
- [docs/whm-source-map.md](docs/whm-source-map.md) — pinned source provenance and extracted inventory.
- [docs/whm-shadow.md](docs/whm-shadow.md) — capture/replay workflow and evidence limits.
- `extracted_chats/` — exported source conversations; use when decision provenance needs recovery.

When records conflict, establish their date and scope, then trace the claim into current source, tests, Git history, and original user-authored conversations. Never treat a historical resume note or assistant-generated proposal as current approved state by default.


---

## Ecosystem role and active direction — 2026-12-22

### CompAInion's responsibility

CompAInion Game Substrate (CGS) is the **AI-character intelligence and gameplay-control project**. It creates, governs, coordinates, and operates persistent AI characters (the user's ImAgInary Friends vision) inside supported games. It is not the private-server host or management platform.

CGS owns the companion domain: durable character identity, personality, memory, relationships, autonomy policy, capability interpretation, tactical decisions, party coordination, and game-character action execution. Game-specific adapters translate substrate intent into the observation and action surfaces actually available in each game. Native game/server outcomes remain authoritative; requests, transmitted actions, and confirmed outcomes must remain distinguishable.

PSMS is a separate project. It owns private-server infrastructure and operations. CGS must remain useful with externally hosted or otherwise independently available game environments where its adapters permit, and PSMS must remain fully useful without CGS. No shared runtime, direct database ownership, or mandatory PSMS dependency is established by this role definition.

PCM is also separate and out of band. It exists only to preserve Codex engineering continuity across accounts and sessions. PCM is not a CGS memory service, runtime dependency, companion knowledge base, or orchestration layer. PCM currently has a local Phase 1 prototype and no established Git repository.

### Current engineering snapshot

The repository contains substantial FFXI control and capability work, including the deterministic controller, protocol-v2 local control boundary, WHM capability evaluation, diagnostics/replay, configuration prototypes, and offline tests. The earlier AzerothCore module/addon work is historical implementation evidence; it is not the current shared runtime. FFXI is the present proving ground, while the product remains game-agnostic in intent. FFXIV and WoW are future/parallel adapter targets, not proof that their CGS adapters are complete.

Recent FFXI engineering also includes:

- A configurable, player-centered formation prototype with selectable layouts and role-aware slot concepts. The current offline implementation produces advisory desired-position requests; it does not establish live navigation or movement authority.
- Formation replay and synthetic safety tests covering movement ownership and selected transition conditions. The latest reported formation checkpoint is db3af11 on integration/ffxi-trust-resumption.
- FFXI Trust/native behavior investigation, including an isolated F1 diagnostic build and archived verification evidence. Synthetic build/trace checks are not live Trust validation; OPEN-059 and related navigation/handoff questions remain open.
- Fields of Valor event handling and related tests integrated into the reported integration/cgs-unified worktree.
- A combined regression run reported as 214 tests, with 213 passing and one skipped. The skip reason and exact commit/test tree must be verified before treating this as the current canonical result.

A Codex transcript review reported integration/cgs-unified at e952208 and identified the **Final Offline Formation Safety Gate** request as unfinished. The latest intended formation sequence is to reconcile the tactical role-oriented positioning requirements, then complete group-transition replay and the remaining offline safety-gate review. This is a transcript-derived working snapshot, not a claim that GitHub main contains that commit. Verify the actual branch, commit, worktrees, and working tree before engineering resumes; preserve uncommitted work.

### Current ecosystem-level work

The immediate cross-project activity is a read-only architectural reconciliation of PSMS, CGS, and PCM using four independent model reviews (Claude, Gemini, Qwen, and Grok) as hypotheses to evaluate against actual code, tests, source history, and operator evidence. No model proposal is approved merely because multiple models suggested it.

The reconciliation must preserve these boundaries:

| Project | Owns | Does not own |
|---|---|---|
| PSMS | Private game-server acquisition, installation, builds, configuration, databases, backups, lifecycle, monitoring, realms/instances, and infrastructure administration | Companion identity, personality, memory, tactics, or AI character decisions |
| CGS | Persistent AI-character identity, personality, memory, relationships, autonomy, capabilities, tactical coordination, and game-specific character control | Private-server lifecycle, host administration, infrastructure credentials, or server database ownership |
| PCM | Local Codex transcript discovery/indexing, task/session continuity, evidence-linked recovery, and Git-state reconciliation across Codex accounts/sessions | Game runtime, companion memory, PSMS operations, or general-purpose AI orchestration |

The four model reviews raised ideas including tiered cognition, shared inference, companion pods/portable identity, event-driven observation, capability manifests, semantic action mediation, persistent event memory, formation governance, and PSMS environment descriptors/sidecars. These remain **proposals requiring evidence and comparison**. In particular, no PSMS sidecar, message broker, shared inference service, Digital Soul schema, Companion Pod runtime, or live Trust movement bridge is currently approved or established by this document.

### Immediate next priorities

1. Complete the read-only ecosystem architecture audit and model-to-implementation matrix before selecting a new architecture or authorizing broad implementation.
2. Preserve and verify current FFXI controller, capability, Fields of Valor, formation, Trust-research, and test work against the exact active checkout.
3. Resume the unfinished offline formation safety work only after the repository/worktree reconciliation identifies the correct branch and exact pending request.
4. Keep live Trust movement, direct native-AI control, and production multi-game portability gated behind empirical evidence and explicit approval.
5. Keep PCM narrowly focused on Codex continuity; its next prototype task is mixed-project task-episode segmentation, not CGS memory or general orchestration.

This update clarifies project roles and the reported December 22 direction. It does not finalize the complete ecosystem architecture or authorize implementation of the four models' proposals.
