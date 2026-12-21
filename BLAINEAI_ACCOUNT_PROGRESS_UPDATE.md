# CompAInion — Account Progress Update

**Prepared:** 2026-12-20  
**Source:** The nine Markdown conversations in `extracted_chats/blaineai.me/`, the repository's existing documentation, and the current GitHub branch metadata.  
**Purpose:** A practical handoff separating completed work, deliberately unimplemented work, and remaining work. This document supplements rather than replaces `RECONCILIATION_STATUS.md` and the engineering checkpoint.

## Executive status

CompAInion remains a broader, cross-game persistent AI companion project. The current implementation effort is deliberately focused on the existing FFXI integration; FFXI is the present testbed, not the product definition.

The recent engineering work has moved beyond a conceptual prototype. A controlled FFXI successor, a local typed control interface, a WHM capability model, diagnostic capture/replay, configuration UI scaffolding, and extensive offline tests exist on the review branch. Hawtsforyou has also been exercised in live gameplay for following, automatic healing, resting/recovery, Raise, and emergency Cure.

However, the repository's branches have not been reconciled. The GitHub `main` branch and `review/control-contract-phase-2` are divergent. The review branch contains the substantial engineering checkpoint; it is not merged into main. Later work reported in the latest ChatGPT conversations has additional tests and live observations that are not all represented by the review branch's committed checkpoint.

**Do not treat main as containing the current FFXI successor implementation. Do not merge the review branch blindly.**

## 1. What HAS been done

### 1.1 Project definition and recovered design

The account conversations preserve the larger CompAInion vision:

- Persistent AI companions with identity and continuity across supported games.
- Personality kept separate from a companion's current game role, job, or tactical function.
- Individual companions and, eventually, groups of AI friends with distinct initiative and play styles.
- Long-term memory, relationships, social context, reputation, and event provenance.
- A portal or out-of-game interaction layer for onboarding, conversation, settings, shared history, and game selection.
- Optional guidance and walkthrough assistance that can range from subtle hints to direct answers.
- Player control over behavior, challenge preferences, relationship settings, and consequential actions.
- Game-specific adapters around shared companion concepts, with the host game/server remaining authoritative for its own state and rules.
- A story direction centered on the Orchestrator preserving games and seeking human participation to understand why shared play matters. The creator's unfinished project and the Orchestrator's motive have been developed in the conversations; story details remain partly open.

These are recovered design decisions and concepts, not claims that these systems have been implemented.

### 1.2 FFXI controller and gameplay behavior

The current gameplay work centers on Exotaru (human player) and Hawtsforyou (headless companion, WHM).

The existing controller work includes:

- Party acceptance and party-state handling.
- Follow arming, leader-position observation, movement, and position freshness checks.
- Party and self HP/MP observation and `/vitals` reporting.
- Automatic Cure with configured cast duration and follow hold.
- Server-result confirmation for Cure.
- Automatic OOM detection and rest requests.
- Persistent recovery until HP and MP are full.
- Emergency Cure at **40% HP or less, inclusive**, when the existing MP, target, life, range, and state checks permit it.
- Death lock, Raise acceptance, resurrection detection, and recovery after Raise.
- Safe cancellation when required target position/index information is stale or unavailable.
- Explicit separation between cast timing, server result, hold expiry, and follow resumption.

The user has live-tested the behavior repeatedly. The latest console capture in ChatGPT (8) shows:

- Repeated automatic Cure cycles when Exotaru falls below the 75% threshold.
- Cure confirmation and follow-hold release.
- OOM notification and automatic rest.
- Recovery persisting through Exotaru's combat and movement.
- Hawtsforyou being KO'd, accepting Raise, and returning to recovery.
- Recovery reaching full HP/MP before standing.
- Emergency Cure at 39%, followed by return to rest/recovery.
- Further Cure/rest cycles after recovery.

A transient cancellation while waiting for fresh target position/index data was followed by a successful retry. The capture does not establish that this was a defect. The user explicitly reported that the system felt better and that the tested behavior was working as intended.

### 1.3 Observation refresh work

The controller's serialized map loop and observation behavior were investigated. The implemented refresh optimization on the development worktree:

- Starts position refresh earlier, at 2 seconds, while retaining the 3-second position-validity gate and 1-second retry throttle.
- Starts vitals refresh earlier, at 9 seconds, while retaining the 10-second freshness gate and 5-second minimum request interval.
- Skips the ordinary pre-send sleep only for position and roster/vitals snapshot requests.
- Does not globally increase polling frequency or add an independent receive thread.
- Does not treat a request as a new observation; only valid inbound observations refresh timestamps.

Earlier capture analysis measured map-send/reply and observation intervals and found that requesting refresh only after the freshness threshold was a source of avoidable delay. It did not establish a server-side rate limit.

### 1.4 WHM capability model and diagnostic tooling

On `review/control-contract-phase-2`, the repository contains a WHM-only capability system:

- A game-neutral capability data model with explicit unknown states and separate mechanical, tactical, and controller-execution evidence.
- A pinned-source FFXI extractor and 302-entry WHM catalog.
- A WHM progression resolver and character snapshot support.
- A capability matrix and read-only diagnostic CLI.
- A proposed tactical annotation layer kept separate from mechanical eligibility.
- A shadow comparison engine for decisions, sends, and independently correlated server outcomes.
- Sanitized JSONL capture/replay with chronology and attempt-correlation validation.
- An optional diagnostic producer connection to the successor controller, disabled unless explicitly enabled.

The extracted catalog contains 302 rows: 114 spells, 9 job abilities, 25 shared weapon skills, 23 trait ranks, 9 trained skills, and 122 shared Trust rows. Only Cure has a modeled controller binding. The generated catalog and character snapshot are local/ignored data, not committed source artifacts.

The optional capture path is designed to be one-way: it observes and writes sanitized diagnostic events; it does not feed predictions back into gameplay or dispatch actions.

### 1.5 Local control interface and configuration scaffolding

The review branch also contains:

- A local Unix-domain-socket control interface with authentication, a versioned protocol, and an explicit operation allowlist.
- Typed status/read operations and typed mode-setting operations.
- A controller adapter that queues requests for processing by the existing controller/event loop.
- A journal for control decisions/events.
- A configuration model, panel, and overlay scaffolding.
- Documentation describing the intended control boundary and FFXI traceability.

The interface is designed so that the existing `Controls` object remains the sole gameplay decision-maker. The adapter does not expose shell execution, arbitrary Python, raw packets, or the FFXI network socket. Acceptance of a local request is distinct from controller execution and server-confirmed outcome.

These are engineering implementations on the review branch. They do not establish that the interface has been connected to or tested against the currently running live process.

### 1.6 Offline validation

The committed engineering checkpoint in `JOB_CAPABILITY_CHECKPOINT.md` records 158 offline tests passing with no skips, plus simulated map-loop payload-equivalence checks for capture enabled/disabled.

The later ChatGPT (8) conversation records a further Codex validation after the control-contract and healing-cycle work:

- 32 focused gameplay tests passed.
- 63 adjacent control-interface/cast-timing tests passed.
- 177 tests passed in full discovery.
- `git diff --check` passed.

Those 177 results are reported from the development worktree in the conversation. They have not been independently rerun in preparing this document and should not be misrepresented as the test count of the committed GitHub branch head.

## 2. What we DIDN'T do

### 2.1 We did not implement the whole CompAInion vision

The following remain design work or future product scope, not completed implementation:

- A production shared companion-intelligence core spanning multiple games.
- A second game adapter or a working AzerothCore integration.
- Cross-game identity/memory continuity in a running product.
- The portal, onboarding experience, companion creation flow, and persistent social UI.
- Multiple autonomous AI friends coordinating as a persistent group or guild.
- Full NPC social simulation, witness propagation, faction/settlement evolution, or world director.
- Cross-game campaigns, shared artifacts/objectives, and narrative progression.
- Production voice/personality/relationship systems.
- Community extension governance and a validated commercial/distribution model.

The original cross-game scope remains intact. The fact that current implementation is FFXI-only is a sequencing choice, not a narrowing of the product.

### 2.2 We did not verify an immediate party HP/MP query

No dedicated request that immediately returns current party HP/MP has been verified against the pinned LandSandBoat revision.

The candidate packet path involving outgoing `0xDD Check` and incoming `0xE2 Char Info` remains unverified for the target server/revision. The local server source for the pinned revision was not available during the investigation. The `0x76` and `0x78` interpretations also remain unverified against that server source.

No speculative packet query was implemented. The existing safe behavior evaluates healing on controller ticks when Cure becomes ready and uses the newest valid post-result vitals sample. Healthy samples suppress Cure; stale or pre-result samples do not authorize another cast.

### 2.3 We did not prove production readiness

Not established:

- Production reconnect and zone-transfer behavior.
- Multi-session scaling, resource savings, or operational capacity.
- A complete permission model for every possible future game action.
- Server-side acceptance of every modeled action.
- Runtime availability for the full WHM catalog.
- Complete acquisition/mechanics coverage for every WHM spell, ability, weapon skill, trait, or Trust.
- Live diagnostic trace evidence for every stage of the optional shadow lifecycle.

The catalog and matrix are deliberately conservative. Unknown means unknown; it is not permission to act.

### 2.4 We did not change the server or run an unapproved live launch

The documented engineering work did not require a server database change, service restart, or server-side modification. The latest live gameplay tests were operator-run. Codex did not launch the game/controller during the reported offline test runs.

The local control interface and shadow capture must not be treated as authorization to attach to or restart an already-running live process.

### 2.5 We did not merge the engineering branch into main

Repository state observed while preparing this update:

- `main`: `0caa844986e05677fcc91c02b91884cc0c4b9c76`
- `review/control-contract-phase-2`: `1fdd8e10b42794b0f553bc457c6ac19bbe7fbfe7`
- Merge base: `d3935d29130384a65889e5bd8ab049417199cee9`
- GitHub comparison reports the review branch as **4 commits ahead and 50 behind** main, with divergent histories.

The review branch contains the capability system, successor controller, control package, configuration scaffolding, tests, documentation, and its own reconciliation/checkpoint files. Main does not contain that complete implementation. The comparison is not a safe instruction to merge; reconcile the histories and local worktree state deliberately.

## 3. What we STILL need to do

### Priority 1 — Preserve and reconcile the current engineering state

1. On the Steam Deck, inspect `git status --short --branch` in both the main checkout and `/tmp/compainion-recovery-phase2`.
2. Preserve all dirty and untracked work. Do not use `git add -A`, reset, clean, force-push, or overwrite the main checkout.
3. Identify which post-checkpoint changes produced the reported 177-test result, and determine whether they are committed, uncommitted, or only described in the ChatGPT transcript.
4. Reconcile the 4-ahead/50-behind branch histories using an explicit file/commit comparison. Do not merge the review branch wholesale until the overlapping main-line work and all local changes are understood.
5. Keep the nine `blaineai.me` conversation pairs and their raw JSON exports intact as the account-specific historical source.

### Priority 2 — Obtain and analyze a real structured WHM trace

The next high-value engineering validation is a real, operator-authorized trace from the optional shadow capture path.

1. Confirm the exact successor controller/worktree and that no other Hawtsforyou process is running.
2. Have the operator explicitly launch the companion with a new local `--shadow-capture` path; do not launch it autonomously.
3. Run the documented offline replay after logout.
4. Inspect each attempt's preparation, final readiness check, actual send, correlated server result, cast completion, hold expiry, follow release, and first subsequent movement send.
5. Distinguish missing evidence from a failed action. A follow release does not guarantee movement if the leader is already within follow distance.
6. Keep traces and generated character data local and private.

The console transcript from the latest live test is valuable gameplay evidence, but it is not itself proof that a sanitized JSONL shadow trace was produced.

### Priority 3 — Finish the healing/observation timing investigation only where evidence warrants it

- Use a real trace to measure damage-to-observation delay and Cure readiness-to-next-decision delay.
- Verify that the first eligible controller tick after recast readiness evaluates the newest valid post-result HP sample.
- Keep the 10-second vitals freshness gate and target/position safeguards unless trace evidence demonstrates a specific problem.
- Do not add an immediate packet query without verifying the exact request/response behavior against the pinned LandSandBoat source or controlled packet evidence.
- Do not reopen already verified recovery, emergency Cure, cast-hold, or Raise behavior without contradictory evidence.

### Priority 4 — Complete and validate the local control contract

- Review the remediation plan and tests on `review/control-contract-phase-2`.
- Verify authentication, socket permissions, request validation, allowlist behavior, queueing, event-loop ownership, journaling, and error handling.
- Verify each mode setter changes only the intended local controller mode.
- Keep request accepted, controller applied, action sent, and server outcome as distinct states.
- Conduct a controlled launch only with explicit operator authorization; do not attach to an existing live process or silently restart it.
- Confirm the UI/configuration layer accurately reflects supported capabilities and does not imply unsupported actions.

### Priority 5 — Close known WHM evidence gaps

Keep the scope WHM-only for this phase. Investigate the documented unknowns individually, including:

- Effective deployment/server overrides.
- Asylum target rules.
- Diaga II acquisition.
- Full Cure handling.
- Protectra V and Shellra V merit requirements.
- Special weapon-skill unlock exceptions.
- Trust eligibility and rules.
- Missing or incomplete Lua handlers/effect formulas and dynamic recast modifiers.

Do not generate other job paths or add speculative controller bindings. Cure remains the only modeled controller binding until a separate action is explicitly implemented and tested.

### Priority 6 — Resume broader product architecture after the current FFXI validation checkpoint

Once the FFXI control/observation boundary is validated, return to the broader CompAInion architecture without redefining the product around FFXI.

The next architecture work should reconcile:

- Shared companion identity/personality/memory versus game-local character state.
- Individual AI friends versus the Orchestrator/portal voice.
- Personal relationship continuity versus save-local NPC relationships.
- What each companion can observe, remember, share, and act upon.
- Host/server authority and explicit player authorization across adapters.
- Event provenance, confidence, witness knowledge, rumor propagation, and memory importance.
- The boundary between player guidance, autonomous companion behavior, and world simulation.

No second game implementation is required to complete the current FFXI engineering phase.

## 4. Working rules for the next session

- Continue the existing CompAInion project; do not restart the design process.
- Preserve the cross-game product vision while keeping current implementation work on FFXI.
- Work in the isolated review worktree for its implementation changes; do not touch the main checkout casually.
- Inspect status before editing. Preserve dirty and untracked files.
- Do not commit, merge, reset, clean, or push unless explicitly instructed.
- Do not launch/restart the controller or modify server state without explicit operator authorization.
- Treat conversation claims, Codex test reports, repository artifacts, and live gameplay observations as different evidence classes.
- Do not label intended behavior or a safety cancellation as a bug.
- Update this document when material work is verified, and retain a clear distinction between completed, tested, live-tested, and merely proposed work.

## 5. Primary repository references

- [Account-specific conversation archive](extracted_chats/blaineai.me/)
- [Living reconciliation ledger on main](RECONCILIATION_STATUS.md)
- [Engineering checkpoint](https://github.com/blAIneaidotme/compAInion-game_substrate/blob/review/control-contract-phase-2/JOB_CAPABILITY_CHECKPOINT.md)
- [Control interface architecture](https://github.com/blAIneaidotme/compAInion-game_substrate/blob/review/control-contract-phase-2/docs/control-interface-architecture.md)
- [WHM capability guide](https://github.com/blAIneaidotme/compAInion-game_substrate/blob/review/control-contract-phase-2/docs/job-capabilities.md)
- [WHM shadow capture/replay guide](https://github.com/blAIneaidotme/compAInion-game_substrate/blob/review/control-contract-phase-2/docs/whm-shadow.md)
- [Control-contract remediation plan](https://github.com/blAIneaidotme/compAInion-game_substrate/blob/review/control-contract-phase-2/docs/control-contract-phase-2-remediation-plan.md)
- [FFXI controller traceability](https://github.com/blAIneaidotme/compAInion-game_substrate/blob/review/control-contract-phase-2/docs/ffxi-controller-traceability.md)
