# CompAInion Game Substrate

CompAInion is intended to be a persistent, configurable cast of AI companions who can participate in supported games, help and guide players, and build distinct identities and shared histories over time. The long-term product is broader than any one game, character, job, controller, or server.

This repository contains the **game-substrate and early companion-control work** supporting that direction. Its most developed implementation is currently an FFXI companion controller. FFXI is the proving ground, not the product boundary.

## Product direction

The broader CompAInion experience is intended to bring together:

- **Distinct companions:** persistent identities, personalities, roles, and relationships. A companion's personality is not the same thing as its current game job or tactical role.
- **Shared continuity:** appropriately scoped memory of players, companions, and shared experiences, with the ability to carry relevant continuity between supported games and experiences.
- **Game awareness and capabilities:** a structured understanding of what a game, character, job, and environment expose and what a companion can actually do there.
- **Player direction and governance:** players configure preferences and grant permissions. Personality or inferred intent must never silently grant authority to take consequential actions.
- **A common substrate with game-specific adapters:** reusable companion concepts and contracts should not be entangled with one game's packet protocol or job mechanics.
- **A broader companion experience:** the design conversations include a portal, an Orchestrator, multiple personal companions, and other forms of game guidance and participation. These are product directions, not claims that production implementations already exist.

The product also distinguishes personal companions from simulated world NPCs. Their relationship and consequence models need not be the same. The exact boundaries between the Orchestrator, companion runtime, Game Substrate, and related PSMS work remain subjects for explicit architectural reconciliation; this README does not declare those questions settled.

## What is implemented today

### FFXI control and companion behavior

The most mature end-to-end proving ground is **Hawtsforyou**, a White Mage companion supporting the player character Exotaru.

The current controlled successor is `psms_ffxi_control_v1.py`. Its deterministic `Controls` logic remains the gameplay decision-maker. The implementation includes party handling, following, healing, resting/recovery, cast timing and holds, emergency Cure, and observation freshness checks.

The FFXI work has been exercised both offline and in live gameplay. Recorded successful behavior includes party acceptance, follow and movement holds, server-confirmed Cure, automatic resting and recovery, emergency Cure, and KO/recovery handling. These are bounded claims about the current FFXI implementation; they do not establish that every feature is complete or that another game is supported.

### Control interface and configuration

- `compainion_control/` contains the local control interface and supporting protocol, request handling, FFXI integration, and journaling.
- The interface work includes authenticated same-user local IPC, bounded request handling, deduplication, lifecycle tracking, and audit/health information.
- `compainion_config/` contains configuration models and early panel/overlay implementations. These are prototypes, not a completed production companion UI or a fully integrated live settings experience.

### Capability model and diagnostics

- `compainion_capabilities/` contains game/job capability contracts and FFXI-specific extraction, resolution, and White Mage material.
- The current FFXI White Mage capability matrix contains 302 entries. Cure is the only entry currently modeled as a controller binding; the matrix is not yet a complete dynamic capability system.
- Optional diagnostic capture and offline shadow analysis are designed to observe and assess behavior without becoming a second gameplay decision-maker. Capture is disabled by default, sanitized, and one-way. Offline replay must not dispatch gameplay actions.

## Repository map

| Path | Purpose |
|---|---|
| `psms_ffxi_control_v1.py` | Current controlled FFXI controller successor |
| `compainion_control/` | Local control protocol, service, FFXI bridge, and journal |
| `compainion_config/` | Configuration model and early UI/overlay prototypes |
| `compainion_capabilities/` | Capability contracts and FFXI capability data/tooling |
| `tests/` | Offline regression tests for control, capabilities, diagnostics, and configuration |
| `docs/` | Architecture, control-contract, traceability, and capability documentation |
| `extracted_chats/` | Preserved source conversations that document product intent, design decisions, and engineering history |
| `generated/` | Generated artifacts and captures; inspect provenance and sensitivity before sharing |

Historical controller iterations are retained as project history. Do not assume that every `psms_ffxi_*.py` file is the active implementation; use the controlled successor and current documentation when tracing the live path.

## Development and tests

The repository provides a reproducible offline test setup:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

The GitHub Actions workflow in `.github/workflows/tests.yml` runs the offline pytest suite on Python 3.12. A passing offline suite verifies the covered code paths; it does **not** prove live-server behavior, packet semantics on an unverified server revision, or cross-game compatibility.

Do not launch the live controller, connect to a game server, alter a player account, or change live gameplay state as part of routine offline development or documentation work. Live testing is a separate, explicitly authorized activity.

## How to read project status and history

Start with [PROJECT_STATUS.md](PROJECT_STATUS.md) for the current implementation snapshot, evidence boundaries, and next engineering questions.

The repository also preserves several historical and working records:

- [PROJECT_ORIENTATION.md](PROJECT_ORIENTATION.md) — evidence-backed repository orientation, architecture boundaries, known discrepancies, and the limits of the historical audit.
- [PROJECT_CONTINUITY.md](PROJECT_CONTINUITY.md) records continuity and specific verification checkpoints.
- [RECONCILIATION_STATUS.md](RECONCILIATION_STATUS.md) is a living reconciliation ledger containing concepts, decisions, open issues, and material still requiring reconciliation.
- [JOB_CAPABILITY_CHECKPOINT.md](JOB_CAPABILITY_CHECKPOINT.md) records capability and job-specific progress.
- [BLAINEAI_ACCOUNT_PROGRESS_UPDATE.md](BLAINEAI_ACCOUNT_PROGRESS_UPDATE.md) and `extracted_chats/` preserve earlier progress snapshots and source conversations.

These documents were written at different points in the project. Treat dated snapshots as historical evidence, not as interchangeable current status. When statements conflict, prefer the latest verifiable repository state and the original source evidence; update the relevant records rather than silently discarding history.

## Current limitations

This repository is not yet a production multi-game companion platform. In particular, production-grade persistent identity/memory/relationship services, the portal and Orchestrator experience, autonomous multi-companion coordination, broad game adapters, full job capability coverage, and a finished integrated user interface remain future work or unresolved design. No second game adapter is claimed as implemented.

The project is intentionally being built from a working, testable game integration toward reusable substrate contracts. Preserve known-good gameplay behavior and its regression coverage while expanding the architecture; do not weaken safety gates merely to make an interaction appear more responsive.
