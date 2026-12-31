# Project Orientation and Repository Reality

**Orientation checkpoint:** 2026-12-20
**Repository:** `blAIneaidotme/compAInion-game_substrate`
**Purpose:** Durable entry point for a new ChatGPT/Codex session to reconstruct the project's actual state without relying on prior conversation memory.

This is an evidence-backed orientation checkpoint, not a finalized architecture specification and not a claim that the entire historical record has been audited. Read this document together with [README.md](README.md), [PROJECT_STATUS.md](PROJECT_STATUS.md), [RECONCILIATION_STATUS.md](RECONCILIATION_STATUS.md), [JOB_CAPABILITY_CHECKPOINT.md](JOB_CAPABILITY_CHECKPOINT.md), and the relevant source, tests, and original conversations.

**December 30 update.** Recover from the [current branch checkpoint](docs/ffxi-governed-checkpoint-2026-12-30.md) and [capability inventory](docs/REPOSITORY-ARCHITECTURE-RECONCILIATION.md#december-30-capability-inventory) first. The following map describes the December 20 checkout.

## 1. Project identity and present repository role

CompAInion's long-term direction is a persistent, configurable cast of AI companions with distinct identities, personalities, roles, relationships, and continuity, able to guide or participate in supported games. The intended product is broader than FFXI, a single job, or one controller.

This repository is currently a prototype and evidence boundary for FFXI companion control and White Mage capability evaluation. It is not yet the shared production companion-intelligence runtime. The broader product direction includes persistent identity and memory, relationships, multiple companions, an Orchestrator, a portal/out-of-game experience, and game-specific adapters; these must not be described as implemented merely because they appear in design conversations.

The later reconciliation separates PSMS server management and the Game Substrate as independent projects. Shared patterns may be useful, but a shared runtime or PSMS subsystem relationship must not be assumed. Personal companions and simulated world NPCs are distinct concepts with different requirements.

## 2. Current implementation map

| Area | What exists | Boundary |
| --- | --- | --- |
| FFXI controller | `psms_ffxi_control_v1.py` and its deterministic `Controls` logic handle FFXI packet interaction, observations, commands, movement, Cure, recovery, death/Raise, casting, and the map loop. | `Controls` remains the gameplay decision-maker. The FFXI server remains authoritative for game outcomes. |
| Local control interface | `compainion_control/` contains protocol, Unix-socket service, request broker, journal, CLI, and FFXI adapter. | Typed allowlisted requests and snapshots/setters cross the boundary. It does not expose shell/Python execution, raw packets, or the FFXI socket. |
| WHM capability evaluator | `compainion_capabilities/` contains the data model, source extractor, resolver, matrix, sanitized observation model, and Cure capture/replay. | Evaluation is read-only. It has no sender, scheduler, authentication, or write path into the controller. |
| Configuration UI scaffolding | `compainion_config/` contains an in-memory game-neutral profile model, Tk panel, and Qt/LayerShell overlay. | Session-only/prototype UI, not persistent personality, memory, or a finished integrated companion configuration system. |

Historical `psms_ffxi_*.py` files are development history. Do not assume they are active implementations. The controlled successor and current interface are the relevant implementation path, while source traceability documents may describe earlier baselines.

## 3. Capability model: preserve the distinctions

The current capability model distinguishes:

- **Potential:** a capability exists in the game/job model.
- **Eligibility:** modeled prerequisites and restrictions permit the capability in a particular context.
- **Unlocked / learned / equipped:** distinct progression or equipment evidence; do not collapse these into one boolean.
- **Available:** the modeled game mechanics say it is presently available, subject to evidence and freshness.
- **Executable:** adds controller support, controller-specific checks, and permission. It still does not mean the server will accept the action.
- **Requested / accepted / executed / server-confirmed:** distinct action lifecycle states; a local request or controller decision is not proof of a server outcome.
- **Unknown:** missing, stale, conflicting, or insufficient evidence remains unknown. Unknown must not silently become false, true, eligible, or authorized.

Tactics may rank or advise; it must not change mechanical eligibility or permission. Technical capability does not imply player authorization.

The WHM source extractor is pinned to LandSandBoat revision `38d0a402d071d927b8c7ef8ef3a90c7d1667cdcc`. The documented local checkout was reported to exist at the exact path in `docs/whm-source-map.md`, with HEAD matching that pin. The extracted WHM route contains 302 entries across spells, abilities, shared weapon skills, traits, skills, and Trust rows. Generated catalog output is ignored/local rather than tracked in the repository.

Only Cure has a controller binding among the active capability rows. Cure's actual controller path has its own target, range, MP, freshness, cast, and controller-state gates. There is no general capability-driven action dispatcher. A catalog row is not proof that the character has learned the action, that it is currently available, that the controller can invoke it, or that the server will accept it.

The completed WHM capability, command, and companion-state investigation is
documented in [the detailed report](docs/whm-capability-and-state-investigation.md)
and [the 302-row inventory](docs/whm-capability-inventory.csv). It includes
source paths, native invocation metadata, modeled prerequisites, controller
coverage, observation dependencies, and explicit uncertainty. It is complete
as an investigation, not as WHM execution or full mechanics coverage. The
report distinguishes pinned-source facts, current implementation, offline
tests, historical live observations, and unresolved deployment/runtime facts.

## 4. Commands and control interface

Keep three surfaces separate during investigation:

1. **Native FFXI commands and mechanics:** commands and game actions the player can invoke in FFXI, including exact syntax, targeting, prerequisites, and server behavior.
2. **Companion/controller terminal commands:** commands accepted by the running controller and their actual parser semantics and side effects.
3. **Local typed control-interface operations:** protocol operations exposed to authorized local clients. These are not automatically equivalent to terminal commands or native game commands.

The current local interface implements protocol v2, typed operations, request deduplication, bounded journal/health state, lifecycle handling, and loop-owned adapter execution. The architecture document contains historical proposals as well as confirmed decisions. In particular, a generic `supported_command` operation and direct Cure execution were deferred for the controlled successor. The current CLI exposes a narrow party-leave operation; the adapter exposes implemented mode setters and read snapshots. Do not mistake a proposed operation list for the implemented interface.

The five independent mode setters are local controller-state changes. They do not themselves prove that a game action occurred or was server-confirmed. Existing legacy `/follow` and `/stop` terminal behavior remains coupled to party acceptance as documented; independent interface setters do not rewrite those terminal semantics.

## 5. Observation and action authority boundaries

Controller observations are cached and timestamped. The inspected source enforces a three-second position-validity gate and a ten-second vitals-freshness gate. Position snapshots are requested at roughly two-second intervals and vitals at roughly nine-second intervals, with retry/minimum-request policies documented in the project records. These are client policies, not proof of server rate limits. Requests do not refresh observation timestamps merely by being made.

The Cure decision path still requires fresh caster and target vitals through `cure_blocker()`. The capability/shadow package does not authorize casting from stale HP and does not bypass the controller's checks.

The detailed report verified packet behavior directly against the pinned
LandSandBoat source. `0x076 GROUP_LIST_REQ` calls
`CParty::ReloadPartyMembers` and causes S2C `0x0DD` group-list packets with
party HP/MP fields. `0x078` returns group identity, not vitals. A targeted
`0x016 CHARREQ` can return entity HP percentage but not exact HP or MP; the
current controller does not use that targeted update for Cure vitals. These
facts do not prove the deployed server matches the pin, establish server rate
limits or response cadence, or approve a new request strategy. Existing Cure
freshness gates remain controller behavior. The controller already sends
`0x076` from `Controls.refresh_observations()` when roster/vitals refresh is
due, with a nine-second prefetch age and five-second minimum interval. The
targeted `0x016` request is not used as Cure vitals. Requesting data does not
refresh an observation timestamp; only an accepted observation does. Whether
the existing trigger/cadence is appropriate in the deployed environment
remains a review question.

The local control interface queues typed requests and lets the existing event loop own controller state. The server remains authoritative for FFXI outcomes. Acceptance, controller execution, transmission, and server confirmation must remain separate. The control architecture's unresolved security questions—including whether same-UID peer credentials are sufficient or per-agent credentials/scopes are needed—remain unresolved unless later evidence or decisions settle them.

## 6. What the tests and live evidence establish

The tests cover distinct layers:

- `tests/capabilities/test_white_mage.py`: modeled WHM resolution, evidence handling, and synthetic Cure cases.
- `tests/capabilities/test_matrix.py`: matrix projection of the resolver.
- `tests/capabilities/test_shadow.py`: sanitized replay, correlation, and comparison behavior.
- `tests/capabilities/test_live_capture.py`: bounded sanitized observations and replay isolation.
- `tests/control/test_companion_gameplay.py`: controller behavior with constructed packets/state, including recovery, emergency Cure, follow, freshness, and cast lifecycle.
- `tests/control/test_cast_timing.py`: configured spell cast durations and hold/release sequencing.
- `tests/control/test_control_interface.py`: protocol, broker, execution/delivery state, shutdown races, journal health, and adapter behavior.

These establish local behavior under fixtures/simulation. They do not establish LandSandBoat runtime behavior, deployed configuration, or every actual server outcome. Historical test counts belong to specific checkpoints. The orientation report did not rerun the suite; a previously reported 177-pass result is not a fresh test run from this orientation checkpoint.

Live FFXI evidence is separate. Project records and operator-run sessions describe party acceptance/follow, automatic Cure, cast holds, OOM/rest/recovery, emergency Cure, and KO/Raise/Weakness recovery. The user confirmed a forced emergency-Cure test worked. These records do not prove that every current source revision matches the live process or that all WHM catalog entries were tested.

No live process was launched, contacted, or changed during the orientation. Local captures are ignored artifacts and are not automatically part of the repository evidence. The shadow/capture guide records that a verified live trace review through the current shadow pipeline remains outstanding. Preserve the distinction between documented operator observations and reproducible, revision-correlated evidence.

## 7. Discrepancies and stale records identified

1. **PR #4 README/status baseline:** the existing documentation PR adds `README.md` and `PROJECT_STATUS.md` against canonical GitHub `main` at `25400e4e13a215ecc47ae02ba5283dd77884548c`. These files were not present on the orientation worktree branch at `e2729907bdc80e80976b8df5242e3e74eac62ec4`; they are proposals on the PR branch until merged.
2. **Branch and ref mismatch:** the orientation used `/tmp/compainion-recovery-phase2`, checked out on `integration/reconcile-main-review-2026-12-20` at `e272990`. Local `main` and that worktree's `origin/main` were at `cf8f037`; GitHub canonical `main` was at `25400e4`. Do not infer that local refs or the Steam Deck checkout are synchronized. The report states that `review/control-contract-phase-2` shares the `e272990` commit, but it was not checked out.
3. **WHM urgent-healing threshold history:** an earlier version of `docs/job-capabilities.md` described 75% and 30%, but the 30% value was an assistant proposal. The PR #4 baseline corrected the advice description to match `white_mage.advice()`: normal recommendation below 75% and an urgency priority at 40% or less. The controller's separately approved emergency-Cure trigger is 40% inclusive. The detailed report keeps advice ranking and controller behavior separate. This documentation reconciliation did not run tests.
4. **PROJECT_CONTINUITY.md is a historical checkpoint:** older statements that a recovery test matrix was not established are superseded by later checkpoint entries, tests, and CI evidence. Do not use it as the current status ledger without its chronology.
5. **RECONCILIATION_STATUS.md is a living, incomplete ledger:** its concept register contains recovered candidates and open questions, not a finalized architecture. The original chat review was selective; engineering updates and current source add later evidence.
6. **JOB_CAPABILITY_CHECKPOINT.md is chronological:** early test counts, branch references, and resume notes are historical. Later entries supersede them; do not read its opening checkpoint text as the current repository state.
7. **Architecture/traceability documents mix decisions and proposals:** distinguish confirmed decisions, historical design candidates, proposed operations, deferred work, and current implementation by checking source and tests.
8. **Historical source baseline versus live process:** traceability describes earlier controller source, and the prior live process was launched from a Downloads path that no longer exists. The repository copy has not been proven identical to that process.
9. **Codex archive coverage:** 83 local Codex archive files were inventoried and 71 matched broad project keywords, but those 71 session files were not fully read. Encrypted/internal session records are not equivalent to exported human-visible conversations. The complete Codex session archive and full original conversation audit remain outstanding.
10. **30% versus 40% is not the only documentation maintenance issue:** stale chronology and proposal/implementation mixing occur in several records. Correct each with provenance; do not rewrite historical records as if they had always been current.

## 8. Historical material inspected and audit limits

The orientation inspected the continuity, capability checkpoint, account-progress, reconciliation, WHM source-map, WHM capability, WHM shadow, control architecture, traceability, and phase-2 remediation documents; relevant controller/package APIs; test names and boundaries; the pinned LandSandBoat checkout; repository/branch graph; and selected original conversation exports.

Relevant exported conversations include the original project foundation, companion design, FFXI architecture context, and account-progress records. This was not a full line-by-line audit of every exported conversation. The repository's own reconciliation ledger also acknowledges selective review of the original large design conversation.

The local Codex archive inventory was 83 files, 71 broadly relevant by filename/content search. Those 71 were not all read. Therefore:
- Do not claim complete project-history reconciliation.
- Treat source conversations and Codex records as evidence to inspect when a decision's provenance is unclear.
- Preserve unresolved provenance as unresolved.
- Do not promote assistant suggestions into user-approved requirements without locating the user's actual decision.

## 9. Repository and worktree facts at orientation time

- Inspected worktree: `/tmp/compainion-recovery-phase2`.
- Checked-out branch: `integration/reconcile-main-review-2026-12-20`.
- Checked-out commit: `e2729907bdc80e80976b8df5242e3e74eac62ec4`.
- That worktree was clean of tracked modifications and ordinary untracked files.
- Local `main` was a separate checkout at `cf8f037`, with untracked `__pycache__` directories.
- Worktree `origin/main` ref was stale at `cf8f037`.
- Canonical GitHub `main` was `25400e4e13a215ecc47ae02ba5283dd77884548c`.
- PR #4, [Add project README and current status overview](https://github.com/blAIneaidotme/compAInion-game_substrate/pull/4), was open and mergeable when inspected; its head was `docs/project-readme-and-status`.
- No files, configuration, captures, branches, commits, live game process, or server state were modified during the orientation.

These are a dated checkpoint, not a promise that the refs remain current. A new session must verify GitHub and local checkout state before making changes.

**Subsequent local review note · 2026-12-21:** the full WHM investigation
report and CSV inventory have been added in an uncommitted review change set
based on PR #4's recorded head. README, status, orientation, and related
documents in that local change set now link to the report. The remote PR head
has not been changed; no commit or push was made.

For the recovered WHM review, Trust research and subsequent offline comparisons, see the [Dec 22 checkpoint](JOB_CAPABILITY_CHECKPOINT.md#trust-resumption--2026-12-22).

## 10. Required starting procedure for a new session

A new ChatGPT/Codex session should:

1. Read this document and `README.md` first.
2. Read `PROJECT_STATUS.md` for the current implementation and immediate objective.
3. Read the relevant sections of `RECONCILIATION_STATUS.md`, `JOB_CAPABILITY_CHECKPOINT.md`, `PROJECT_CONTINUITY.md`, and the specific architecture/capability documents involved in the requested work.
4. For WHM work, read `docs/whm-capability-and-state-investigation.md` and inspect `docs/whm-capability-inventory.csv`; use `docs/job-capabilities.md` for resolver semantics and the report for source/provenance limitations.
5. Verify current GitHub default branch, relevant PRs, checked-out branch/commit, worktree status, and whether local refs are stale. Never assume the physical Steam Deck checkout matches GitHub.
6. Trace important claims into current source and tests. Use historical conversations when user intent, decision provenance, or an apparent contradiction cannot be resolved from the maintained records.
7. Keep implemented, tested, live-observed, proposed, deferred, superseded, and unknown facts distinct.
8. Do not modify repository history, branches, live controller/game state, or player accounts without explicit authorization.

The user should not have to re-explain the project's purpose or reconstruct its current engineering context at the start of each conversation. These records are intended to carry that context forward; they must be maintained as work changes.
