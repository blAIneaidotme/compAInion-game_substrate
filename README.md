# CompAInion Game Substrate

CompAInion is intended to be a persistent, configurable cast of AI companions that can guide or participate in supported games, develop distinct identities and relationships, and carry appropriate continuity across experiences. The product direction is broader than FFXI, any one job, or one controller.

This repository is currently a **prototype and evidence boundary for FFXI companion control and White Mage (WHM) capability evaluation**. FFXI is the proving ground, not the product boundary. This is not yet a production multi-game companion platform or the shared companion-intelligence runtime.

For ongoing FFXI work, start at the [Trust resumption checkpoint](JOB_CAPABILITY_CHECKPOINT.md#trust-resumption--2026-12-22). The source audit is complete. All 12 native validation cases await evidence. The controller still uses its existing player-character policies.

## Start here

For a new ChatGPT, Codex, or human contributor, read these in order:

1. [PROJECT_ORIENTATION.md](PROJECT_ORIENTATION.md) — evidence-backed project orientation, architecture map, repository facts at the checkpoint, known discrepancies, and audit limits.
2. [PROJECT_STATUS.md](PROJECT_STATUS.md) — current implementation snapshot, evidence boundaries, immediate engineering objective, and next work.
3. [RECONCILIATION_STATUS.md](RECONCILIATION_STATUS.md) — living record of recovered concepts, decisions, and unresolved issues. It is not a finalized architecture and its original conversation review was selective.
4. [JOB_CAPABILITY_CHECKPOINT.md](JOB_CAPABILITY_CHECKPOINT.md) — chronological engineering and capability history. Later entries supersede earlier resume notes and test counts.
5. For WHM capability work, read the completed [WHM capability, command, and companion-state investigation](docs/whm-capability-and-state-investigation.md) and its complete [302-row machine-readable inventory](docs/whm-capability-inventory.csv), then follow the report's source and test references.
6. The specific source, tests, architecture documents, and exported conversations relevant to the task.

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

The controller has been exercised offline and in operator-run live gameplay. Recorded live observations include party acceptance/follow, automatic Cure, resting/recovery, emergency Cure, and KO/recovery behavior. These are bounded observations, not proof that every current source revision is identical to a historical live process or that every scenario has been reproducibly verified. The [offline comparison](docs/ffxi-trust-evidence.md#player-comparisons-for-checkpoint-03) covers a player trail fixture and six recorded Cure finishes. Exact deployment versions and native Trust outcomes remain unknown.

### Local control interface

`compainion_control/` implements a local protocol-v2 control boundary with typed allowlisted operations, request handling/deduplication, lifecycle and journal/health tracking, an FFXI adapter, and a narrow CLI.

The interface exposes read snapshots and five independent mode setters. The CLI's currently implemented command surface is narrower than the adapter; it includes a party-leave operation. The mode setters change local controller state and do not themselves prove a game action or server outcome. Generic `supported_command` dispatch and direct Cure execution were deferred. The existing controller event loop retains ownership of `Controls`; the interface is not a second gameplay brain and does not expose shell/Python execution, raw packets, or the FFXI socket.

### WHM capability evaluator

`compainion_capabilities/` contains game-neutral capability contracts and FFXI-specific source extraction, resolution, matrix projection, sanitized observations, and Cure capture/replay.

The extracted WHM route contains 302 entries across spells, abilities, shared weapon skills, traits, skills, and Trust rows, sourced from the LandSandBoat revision pinned in [docs/whm-source-map.md](docs/whm-source-map.md). Generated catalog output is local/ignored, not a tracked repository catalog. Cure is the only active capability row with a controller binding. This is not a general capability-driven action dispatcher.

The WHM investigation report and CSV are the detailed evidence records for
the inventory, three command surfaces, state dependencies, controller support,
and source/provenance limits. **The investigation is complete as an
investigation; WHM action execution is not complete.** Catalog membership does
not prove character learning, present usability, authorization, or a
server-confirmed outcome.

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
| `docs/whm-capability-and-state-investigation.md` | Detailed evidence report for WHM capability, command, state, and controller coverage |
| `docs/whm-capability-inventory.csv` | Full extracted 302-row WHM inventory with source paths and uncertainty fields |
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
