# CompAInion Game Substrate

CompAInion is intended to be a persistent, configurable cast of AI companions that can guide or participate in supported games, develop distinct identities and relationships, and carry appropriate continuity across experiences. The product direction is broader than FFXI, any one job, or one controller.

This repository is currently a **prototype and evidence boundary for FFXI companion control and White Mage (WHM) capability evaluation**. FFXI is the proving ground, not the product boundary. This is not yet a production multi-game companion platform or the shared companion-intelligence runtime.

## Start here

For a new ChatGPT, Codex, or human contributor, read these in order:

1. [PROJECT_ORIENTATION.md](PROJECT_ORIENTATION.md) — evidence-backed project orientation, architecture map, repository facts at the checkpoint, known discrepancies, and audit limits.
2. [PROJECT_STATUS.md](PROJECT_STATUS.md) — current implementation snapshot, evidence boundaries, immediate engineering objective, and next work.
3. [RECONCILIATION_STATUS.md](RECONCILIATION_STATUS.md) — living record of recovered concepts, decisions, and unresolved issues. It is not a finalized architecture and its original conversation review was selective.
4. [JOB_CAPABILITY_CHECKPOINT.md](JOB_CAPABILITY_CHECKPOINT.md) — chronological engineering and capability history. Later entries supersede earlier resume notes and test counts.
5. The specific source, tests, architecture documents, and exported conversations relevant to the task.

Before changing anything, verify the current GitHub default branch and PR state, then inspect the actual local checkout's branch, commit, and working tree. Historical branch names and local refs are not proof of current state. Do not assume a Steam Deck checkout is synchronized with GitHub.

## Product direction

The intended product brings together:

- **Distinct personal companions:** persistent identity, personality, roles, and relationships. Personality is separate from a companion's current game job or tactical role.
- **Continuity:** appropriately scoped memory of players, companions, and shared experiences.
- **Game awareness and capabilities:** a structured account of what a game, character, job, and environment expose, what can be observed, and what can actually be invoked.
- **Player direction and governance:** player preferences and permissions are explicit. Personality, inferred intent, and technical capability do not grant authority.
- **Reusable substrate contracts and game-specific adapters:** common concepts should not be coupled to one game's packet protocol or job mechanics.
- **A broader companion experience:** design work includes an Orchestrator, portal/out-of-game experience, and multiple companions. These are product directions, not claims of completed production systems.

Personal companions and simulated world NPCs are distinct concepts with different relationship and consequence requirements. The later reconciliation treats PSMS server management and the Game Substrate as independent projects; do not assume a shared runtime or that the Game Substrate is a PSMS subsystem. Boundaries among the Game Substrate, companion runtime, and Orchestrator remain subject to explicit architectural reconciliation.

## What exists in this repository

### FFXI controller

The active controlled successor is `psms_ffxi_control_v1.py`. Its deterministic `Controls` logic remains the gameplay decision-maker. It handles the current FFXI control loop, observations, controller commands, party/follow behavior, Cure, cast timing, recovery, and KO/Raise-related behavior.

The controller has been exercised offline and in operator-run live gameplay. Recorded live observations include party acceptance/follow, automatic Cure, resting/recovery, emergency Cure, and KO/recovery behavior. These are bounded observations, not proof that every current source revision is identical to a historical live process or that every scenario has been reproducibly verified. The shadow/capture pipeline still needs review of an authorized real trace.

### Local control interface

`compainion_control/` implements a local protocol-v2 control boundary with typed allowlisted operations, request handling/deduplication, lifecycle and journal/health tracking, an FFXI adapter, and a narrow CLI.

The interface exposes read snapshots and five independent mode setters. The CLI's currently implemented command surface is narrower than the adapter; it includes a party-leave operation. The mode setters change local controller state and do not themselves prove a game action or server outcome. Generic `supported_command` dispatch and direct Cure execution were deferred. The existing controller event loop retains ownership of `Controls`; the interface is not a second gameplay brain and does not expose shell/Python execution, raw packets, or the FFXI socket.

### WHM capability evaluator

`compainion_capabilities/` contains game-neutral capability contracts and FFXI-specific source extraction, resolution, matrix projection, sanitized observations, and Cure capture/replay.

The extracted WHM route contains 302 entries across spells, abilities, shared weapon skills, traits, skills, and Trust rows, sourced from the LandSandBoat revision pinned in [docs/whm-source-map.md](docs/whm-source-map.md). Generated catalog output is local/ignored, not a tracked repository catalog. Cure is the only active capability row with a controller binding. This is not a general capability-driven action dispatcher.

The evaluator is read-only and does not send actions, schedule actions, authenticate requests, or write into the controller. Potential, progression/learning, equipment, mechanical availability, controller support, runtime eligibility, execution, server confirmation, and player authorization are distinct. Missing or stale evidence remains unknown.

### Diagnostics and configuration prototypes

- Optional WHM capture and offline shadow replay are designed to be bounded, sanitized, and one-way. Capture is disabled by default; replay does not dispatch gameplay actions.
- `compainion_config/` contains a game-neutral in-memory profile model and early Tk/Qt/LayerShell UI prototypes. These are not a persistent personality/memory service, finished portal, or integrated production settings experience.

## Repository map

| Path | Purpose |
|---|---|
| `psms_ffxi_control_v1.py` | Controlled FFXI controller successor |
| `compainion_control/` | Local control protocol, service, adapter, CLI, and journal |
| `compainion_capabilities/` | Capability contracts and FFXI extraction, resolution, and diagnostics |
| `compainion_config/` | In-memory configuration model and UI prototypes |
| `tests/` | Offline tests for controller, control interface, capabilities, diagnostics, and configuration |
| `docs/` | Architecture, traceability, capability, source-map, and shadow guides |
| `extracted_chats/` | Exported source conversations preserving product intent and engineering history |
| `generated/` | Ignored local generated catalogs and captures; inspect provenance and sensitivity before sharing |

Historical `psms_ffxi_*.py` iterations are retained as development history. Do not assume every such file is active or that a traceability baseline is identical to a previously running process.

## Development and validation

Install development dependencies and run the offline suite:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

GitHub Actions runs the offline pytest suite on Python 3.12. Test counts in historical records belong to specific commits/checkpoints; they are not a current test count unless rerun against the revision being discussed.

Offline tests establish only the behavior covered by their fixtures and simulations. They do not prove LandSandBoat runtime behavior, deployed configuration, live-server outcomes, or compatibility with another game. Live gameplay/controller/server activity is separate and requires explicit authorization.

## Evidence and documentation rules

Keep these categories distinct:

- implemented in current source;
- covered by offline tests;
- observed during operator-run live gameplay;
- correlated with a server-confirmed outcome;
- proposed or planned;
- deferred or superseded;
- unresolved or unknown.

Do not promote assistant suggestions or historical proposals into user-approved requirements without source evidence. Do not collapse unknown into false, true, available, or authorized. When documents disagree, trace the claim to current source, tests, Git history, and the relevant original conversation; record chronology and provenance rather than silently erasing history.

This repository is not yet a production multi-game companion platform. Persistent identity/memory/relationship services, the production Orchestrator and portal, broad game adapters, full job capability coverage, a dynamic capability-to-action system, and a finished integrated operator experience remain future work or unresolved design.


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
