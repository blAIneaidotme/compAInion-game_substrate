# CompAInion Project Status

## December 30, 2026 · Development baseline

The [reconciliation checkpoint](docs/ffxi-governed-checkpoint-2026-12-30.md) records branch history, tests and outstanding work. The [capability inventory](docs/REPOSITORY-ARCHITECTURE-RECONCILIATION.md#december-30-capability-inventory) supersedes earlier absence claims for Trust movement, local inference and speech.

**Verified on isolated map 06** — [one voice-driven Spread transition](docs/voice-f1.md) with an explicit click, revalidation and two settled samples. The default console remains preview-only. Direct voice-only dispatch is incomplete. The [controller rehearsal](docs/command-center.md) now supports six simulated layouts, a radial menu, configuration and HUD. A virtual controller and scripted GTK tour passed. Shared input is blocked. The [December 31 physical rehearsal](docs/desktop-controller-acceptance.md) verified one Bluetooth DualSense Edge in a standalone window. In-game overlay, Gaming Mode and live radial execution remain unverified. [Communication and knowledge](docs/command-center-governance.md) reserve disabled settings only.

## Local cognition on isolated F1, 2026-12-30 Phoenix

[Live results, timing correction and specialist comparison](docs/local-cognition-f1.md) record two server-confirmed layout changes under the revised submission guard. Deck-local Nomic selected Roles and Spread. SmolLM2 supplied bounded local acknowledgements. The XPS route was synthetic only. General intent, combat and unattended gameplay remain outside this demonstration.

## Isolated FFXI Trust acceptance build, 2026-12-30

[Runtime checkpoint R003](docs/ffxi-governed-f1.md) records the native baseline, live player-relative formations, verification and limits. The opt-in implementation is restricted to roaming on the F1 test map. Earlier offline-only and unrun statements below describe historical checkpoints.

## CGS-CRG-001 commercial and cognitive-resource review · 2026-12-22

Owner-authorized architectural research/documentation only. Starting checkout verified as `integration/cgs-unified` at `e952208c51feb8f343a84324306d7076231ec066`, tracking `origin/integration/cgs-unified`. Preserve existing changes and untracked files. No production code, schema, billing, external accounts, provider credentials, PSMS/PCM changes, game-controller changes, commits or pushes.

### Revised owner direction recorded

This review supersedes earlier hour-based tier proposals. The owner establishes four cumulative tiers (Free, Foundation, Advanced, Complete), subscriptions for feature/configuration breadth rather than intelligence, a genuinely useful free tier, universal creator-economy participation on every tier, and three independent mechanisms: calendar subscription duration, feature entitlements, and mandatory inference/resource allowances. Exact allocation, prices, allowances and downgrade handling remain research/decision work.

### Repository reconciliation started

Reviewed the existing commercial ecosystem, CGS-KNOW-001, CGS-VOICE-001, architecture baseline, roadmap, README and project status. Existing commercial documentation is a proposal and does not implement tiering, entitlements, metering, billing, inference scheduling or marketplace operations. CGS-KNOW-001 and D03 Checkpoint 03 remain the knowledge/provenance/privacy references; no established architecture decision is being overwritten.

### Commercial/resource model established for review

Drafted [CGS-CRG-001](docs/CGS-CRG-001-COGNITIVE-RESOURCE-GOVERNANCE.md) with a cumulative feature matrix for Free/Foundation/Advanced/Complete. Free has starter options in every major category and the same fundamental creator economy path as paid tiers. The draft keeps subscription paid-through time, feature entitlements, and inference/resource allowances separate; it proposes a central Capability Entitlement Registry and mandatory Cognitive Resource Orchestrator. It recommends dimensioned usage accounting instead of an opaque universal “intelligence credit,” preserving provider expense, allowance debit, customer charge, and local device use as separate records.

Updated [CGS-COMMERCIAL-ECOSYSTEM-ARCHITECTURE.md](docs/CGS-COMMERCIAL-ECOSYSTEM-ARCHITECTURE.md) and the [engineering roadmap](docs/CGS-ENGINEERING-ROADMAP.md) to reflect the revised owner direction. Exact tier allocations/prices, resource pools, grace/refund rules, premium-configuration behavior and marketplace terms remain open. The tier matrix and all registry/orchestrator behavior are proposed only.

### Completion checkpoint

README was inspected and left unchanged because no implemented capability changed. No tests or resource benchmarks were run; this pass is architectural documentation only. `git diff --check`, trailing-whitespace checks and local-link checks passed. Existing dirty/untracked work was preserved. No subscription, entitlement, CRO, marketplace, billing, account, provider, PSMS/PCM or controller implementation was made.

- **Next recommended action:** owner review the tier matrix and the open resource/downgrade decisions, then authorize synthetic tests for tier monotonicity, creator access, independent clocks, resource reservations and downgrade preservation. Do not begin billing or provider integrations before these contracts are accepted.
- **Files changed in this task:** `docs/CGS-CRG-001-COGNITIVE-RESOURCE-GOVERNANCE.md`, `docs/CGS-COMMERCIAL-ECOSYSTEM-ARCHITECTURE.md`, `docs/CGS-ENGINEERING-ROADMAP.md`, and `PROJECT_STATUS.md`.

## CGS-VOICE-001 voice and presence architecture review · 2026-12-22

Owner-authorized platform research and documentation only. Starting checkout verified as `integration/cgs-unified` at `e952208c51feb8f343a84324306d7076231ec066`, tracking `origin/integration/cgs-unified`. Preserve all existing working-tree changes and untracked files. No code/schema, accounts, credentials, live recordings, gameplay, PSMS, PCM, commits, or pushes.

### Investigation started

Inspected current identity/configuration and schema-v2 persistence, controller/capability boundaries, knowledge architecture draft, lifecycle/D03 governance materials, commercial architecture, README, roadmap, and status. No voice, speech, audio, voice-profile, or provider-adapter subsystem exists in the inspected CGS sources. Research was performed against current official Ventrilo, TeamSpeak, and Discord documentation; platform SDK behavior and policy are distinguished from third-party wrappers.

### Platform findings established

Official Ventrilo materials confirm a Linux client, client-side TTS and phantom-channel listening, but the reviewed official material did not expose a supported external raw-audio/API/SDK contract; phantom participation is not another companion identity. TeamSpeak 3 separates ServerQuery, client plugins, and the embedded ClientLib/ServerLib SDK; raw audio/custom-device and 3D capabilities exist in plugin/SDK docs, but commercial terms need confirmation and the current EOL target is December 31, 2027. Discord bot voice is the supported automation route; self-bots are forbidden, DAVE E2EE is required for voice since March 1, 2026, and receive support must be checked per pinned library. These are provider constraints, not tested CGS integrations.

### Voice architecture drafted

Added [CGS-VOICE-001](docs/CGS-VOICE-001-VOICE-PRESENCE-ARCHITECTURE.md) with repository mapping, platform comparison, persistent voice persona, input/output and conversational orchestration, privacy and CGS-KNOW integration, resource strategy, provider-neutral capability contract, native-service assessment, VOICE-AC-01–20 scenarios, implementation dependencies, sources, and unresolved owner decisions. Updated the [engineering roadmap](docs/CGS-ENGINEERING-ROADMAP.md) with a proposed local-first sequence. README remains unchanged; no capability is implemented or claimed.

### Completion checkpoint

The [engineering roadmap](docs/CGS-ENGINEERING-ROADMAP.md) now includes a voice/presence path and dependencies. README was inspected and left unchanged because no implemented capability changed. No tests or live platform/audio operations were run. Final diff, whitespace, and local-link checks are recorded after completion below. The architecture remains a proposal. External account creation, SDK licensing, voice-provider selection, voice cloning, recording, and platform integration all remain outside this authorization.

- **Validation:** `git diff --check`, trailing-whitespace checks, and local-link checks passed. No tests were requested or run.
- **Next recommended action:** owner review of CGS-VOICE-001, prioritizing voice identity portability, per-room listening/recording consent, one-platform-identity versus multi-companion UX, and target Steam Deck resource budgets. Then authorize a synthetic adapter/orchestration contract phase before any platform registration or runtime implementation.
- **Files changed in this task:** `docs/CGS-VOICE-001-VOICE-PRESENCE-ARCHITECTURE.md`, `docs/CGS-ENGINEERING-ROADMAP.md`, and `PROJECT_STATUS.md`.

## CGS-KNOW-001 knowledge architecture review · 2026-12-22

Owner-authorized architectural research/documentation only. Starting checkout verified as `integration/cgs-unified` at `e952208c51feb8f343a84324306d7076231ec066`, tracking `origin/integration/cgs-unified`. Existing working-tree modifications and untracked files are preserved. No production code, schema, gameplay, PSMS, PCM, marketplace, licensing, or extension runtime changes are authorized.

### Investigation started and evidence boundary

Read the approved CGS architecture/lifecycle materials, D03 Checkpoint 03, commercial ecosystem review, roadmap, README, and actual identity/configuration/persistence, capability, FFXI resolver/adapter, formation, replay, and test sources. Current SQLite schema v2 stores profiles, per-companion experience evidence, and directional relationships; it does not store atomic knowledge claims, claim dependencies, package releases, acquired knowledge, expertise assessments, or entitlements. Existing `Bundle` means a static game catalog plus job template, not a knowledge product. These remain distinct from claims about the intended architecture.

### Contract findings established

The proposed design separates observation/evidence, attributed experience, knowledge claim, strategy, validation, execution capability, expertise assessment, and portable package. No package import may create personal experience or grant an action capability. D03 Checkpoint 03 supplies the current owner-directed privacy/governance model; unresolved D03 matters remain explicitly open. The main compatibility requirement is to add claim/package lineage beside existing experience records rather than repurpose their schema or inflate `CompanionStore` into commerce.

### Knowledge contract drafted

Added [CGS-KNOW-001](docs/CGS-KNOW-001-KNOWLEDGE-CLAIM-PACKAGE-CONTRACT.md), covering existing implementation mapping, claim/package contracts, conflict and acquisition behavior, validation/expertise evidence, privacy/collective knowledge, local/Exchange boundary, cross-game scope, KN-AC-01–16 synthetic scenarios, gaps, dependencies, sequence, and owner decisions. Updated the [engineering roadmap](docs/CGS-ENGINEERING-ROADMAP.md) to reflect knowledge-specific dependencies and correct the D03 status: Checkpoint 03 is the latest owner-directed model; remaining details are unresolved, and policy text is not runtime privacy functionality.

### Completion checkpoint

README was inspected and left unchanged because no implemented capability changed. No tests were run; validation was documentation-only. `git diff --check`, trailing-whitespace checks, and local-link checks passed. The existing claim/package design is proposed, not approved or implemented. Lifecycle/provenance work should proceed alongside the contract; production claim persistence/export depends on reconciling privacy classification, deletion/correction propagation, and recovery with D03/CGS-DATA-001.

- **Next recommended action:** owner review of CGS-KNOW-001, especially claim granularity/privacy classification, evidence and expertise validation thresholds, package import/update defaults, and distribution authorization. Then authorize a synthetic contract test phase before any production claim persistence or package export.
- **Files changed in this task:** `docs/CGS-KNOW-001-KNOWLEDGE-CLAIM-PACKAGE-CONTRACT.md`, `docs/CGS-ENGINEERING-ROADMAP.md`, and `PROJECT_STATUS.md`.

## Commercial ecosystem architecture review · 2026-12-22

Owner-authorized research/documentation only. Starting checkout verified as `integration/cgs-unified` at `e952208c51feb8f343a84324306d7076231ec066`, tracking `origin/integration/cgs-unified`. Existing dirty/untracked files are preserved. No code, schema, payment, marketplace, transfer, extension-runtime, PSMS, PCM, or gameplay changes are authorized.

### Repository evidence reviewed

CGS has `CompanionIdentity`/`CompanionConfiguration` and SQLite `CompanionStore` schema v2 for profiles, provenance-bearing experience records, and directional relationships. It has no visibility/transfer/duplication APIs, modular knowledge products, marketplace, license, payout, or extension runtime. `Bundle` in `compainion_capabilities/model.py` has schema/game/revision/job compatibility checks for a static catalog/template; FFXI `extract.py` records source provenance and `resolve.py` performs deterministic eligibility checks. The local protocol-v2 FFXI adapter exposes a bounded allowlist. `tools/formation.py` produces offline proposals; `formation_replay.py` has no movement dispatch. These are reusable evidence foundations, not marketplace implementations.

PSMS local repositories are not a single verified working checkout: `blainesmith.33.../private_server_management_system` is on main at `c93de5b`; `blaineaidotme.../psms-private_server_management_system` is on `feature/ffxi-dual-benchmark` at `ed08e60`. The latter's PSMS–ExosWoW document describes a proposed manifest/boundary, not an implemented CGS API. CGS-ARCH-001 keeps PSMS optional and PCM developer-only. I found no shared blAIne identity, marketplace, billing, signing, or extension service in the inspected CGS/PSMS docs/code.

### Commercial ecosystem review completed · 2026-12-22

The proposed architecture and source-to-component mapping are documented in [CGS Commercial Ecosystem Architecture](docs/CGS-COMMERCIAL-ECOSYSTEM-ARCHITECTURE.md). CGS retains identity, experience/knowledge semantics, compatibility checks, and deterministic adapter/controller gates. A separate future Exchange owns commerce; a creator platform owns authoring and validation workflows. PSMS remains environment infrastructure and PCM remains developer continuity. Knowledge, configuration/formation, and executable extensions are separate package classes. All new product and service capabilities remain proposals, not implemented behavior.

The roadmap now includes a dependency-aware commercial path. Existing FFXI controller, capability resolver, formation planner/replay, diagnostics, and game-specific adapters are preserved as foundations and parallel tracks. No code, schema, runtime, transaction, marketplace, package distribution, extension, PSMS, PCM, or gameplay changes were made for this review. README was left unchanged because no implemented product capability changed.

Validation was documentation-only: no test suite was run. `git diff --check` and trailing-whitespace checks passed for the documentation changed in this review. Starting checkout remains branch `integration/cgs-unified`, HEAD `e952208c51feb8f343a84324306d7076231ec066`, tracking `origin/integration/cgs-unified`; all pre-existing changes and untracked files are preserved.

- **Outstanding owner decisions:** approve or revise the proposed service boundary and product categories; define knowledge evidence/validation labels; set package/privacy and dispute rules; decide transfer/duplication authorization; choose extension trust/sandbox expectations; establish licensing, creator payout, refund and marketplace operating terms; and decide which shared blAIne infrastructure, if any, may be relied upon. Legal, contractual, game-publisher, privacy, tax, and consumer obligations need appropriate review.
- **Next recommended action:** owner review of the commercial architecture and decision register, prioritizing the knowledge package contract and the boundary between CGS-local policy enforcement and Exchange entitlements. Do not begin marketplace or extension implementation before those contracts and separate implementation authorization.
- **Files changed in this review:** `docs/CGS-COMMERCIAL-ECOSYSTEM-ARCHITECTURE.md`, `docs/CGS-ENGINEERING-ROADMAP.md`, and `PROJECT_STATUS.md`.

## CGS-DATA-003 checkpoint 03 · 2026-12-22

Owner-authorized documentation and synthetic analysis only. Preserve CGS-ARCH-001 v1.1, CGS-DATA-001 v0.3, and all existing work. No production code, schema, privacy/disclosure API, deletion, memory, export, marketplace, gameplay, PSMS, or PCM changes are authorized.

Starting state verified: `integration/cgs-unified`, HEAD `e952208c51feb8f343a84324306d7076231ec066`, tracking `origin/integration/cgs-unified`; pre-existing modifications and untracked files remain preserved.

### Owner clarification recorded

The owner directed a four-domain model: human personal information; shared experience records; AI-generated observations/decisions/interpretations; and collective intelligence. Human personal privacy controls do not confer blanket ownership or veto authority over independently generated AI experiences. People must be able to retain/export their own personal information in human-readable form. Owner governance controls AI/collective knowledge and potential commercial exchange; no AI legal ownership or personhood is asserted.

### Shared experience and collective knowledge contract

The revised D03 contract separates personal claims from AI observations and reusable knowledge, keeps provenance and verified-vs-inferred status, and states that name redaction does not automatically suppress an AI experience. It distinguishes companion transfer, duplication, knowledge licensing, experience collections, and collective-intelligence commercialization. Public companions are eligible for public discovery, while directory listing is a separate opt-in. Private companions may contribute independently generated knowledge without exposing protected personal information.

Added proposed future synthetic scenarios D03-A21–D03-A30. D03-A01–A20 and C01–C20 identifiers remain unchanged. These are requirements for future validation, not implemented behavior.

### Final checkpoint and open issues

Updated [CGS-DATA-003 D03 Privacy and Disclosure Contract](docs/CGS-DATA-003-D03-PRIVACY-DISCLOSURE-CONTRACT.md), [decision register](docs/CGS-DATA-003-DECISION-REGISTER.md), and roadmap. README was not changed. No tests were run. Diff/whitespace checks passed. Owner review remains required for human export scope, classification mapping, consent/transfer rules, dispute authority, public discovery fields, commercial approvals/licensing, duplication, and applicable legal/third-party requirements. No commit or push.

- **Next recommended decision:** owner review of Checkpoint 03's four-domain and collective-knowledge contract, especially commercial authorization, human-data export boundaries, and dispute/classification authority.
- **Files changed in this task:** D03 contract, decision register, roadmap, and PROJECT_STATUS.

## CGS-DATA-003 lifecycle decision checkpoint 01 · 2026-12-22

Owner-authorized documentation-only recording of D01–D03. No runtime, persistence, privacy, disclosure, memory, deletion, or gameplay functionality is authorized. CGS-ARCH-001 v1.1 and CGS-DATA-001 v0.3 remain the existing baselines; this register refines them without rewriting either.

Starting state verified: branch `integration/cgs-unified`, HEAD `e952208c51feb8f343a84324306d7076231ec066`, tracking `origin/integration/cgs-unified`. Existing modifications and untracked files remain preserved.

### Decisions recorded

- **D01 — Owner-approved direction:** claim-level privacy precedence, dependency-aware reconstruction from permitted claims, preservation of independent support, fail-closed withholding where safe separation is uncertain, and privacy filtering distinct from deletion.
- **D02 — Owner-approved direction:** companion independent recall of eligible experiences; recall and disclosure are separate; fresh-context restrictions apply to ordinary retrieval; privacy restrictions remain authoritative.
- **D03 — Owner-directed architectural decision; detailed contract required:** immutable creation-time Public/Private identity visibility, claim-level information labels, and configurable disclosure controls with global redaction default ON plus granular categories. D03 does not settle permission hierarchy or label/control precedence.

### Proposed future acceptance scenarios

Added unique D03-A01–D03-A10 scenarios in the decision register and D03-A11–D03-A20 in the contract for immutable visibility, discovery, conflicts, public/private interactions, granular controls, disputes, private export/import, and previously exported information. These are proposed future acceptance requirements, not implemented behavior.

### D03 privacy/disclosure contract drafted

Added [CGS-DATA-003 D03 Privacy and Disclosure Contract](docs/CGS-DATA-003-D03-PRIVACY-DISCLOSURE-CONTRACT.md). It separates immutable visibility, claim classification, active context, recall, disclosure, recipient permission, controls, and deletion. Recommended—but not owner-approved—rules include multi-label claim restrictions, deny-wins precedence, minimal profile-only public discovery, preservation of visibility on import/transfer, temporary restrictions during credible disputes, and dependency-aware reconstruction. Legal/privacy considerations and open owner decisions are explicitly separated.

### Final checkpoint

The decision register is [CGS-DATA-003](docs/CGS-DATA-003-DECISION-REGISTER.md). Open issues include recall hierarchy, shared personal history, classification-change authority/audit, public/private transfer and discovery rules, dispute review, disclosure precedence, copies of previously published information, claim correction/deletion, visibility migration, and mapping between old/new privacy labels. No tests were run because this task changed documentation only. `git diff --check` passed and trailing-whitespace checks passed for the task-touched documents. README was not changed. No commit/push.

- **Next recommended decision:** owner review of the proposed D03 privacy/disclosure contract and decisions in its §13, especially public-directory semantics, claim-label mapping, control authority/precedence, transfer consent, and dispute handling. Keep lifecycle implementation separately gated.
- **Files changed in this task:** `docs/CGS-DATA-003-D03-PRIVACY-DISCLOSURE-CONTRACT.md`, `docs/CGS-DATA-003-DECISION-REGISTER.md`, `docs/CGS-ENGINEERING-ROADMAP.md`, and `PROJECT_STATUS.md`.

## CGS-DATA-002 synthetic lifecycle contract validation · 2026-12-22

Owner-authorized contract-model and synthetic-test work against owner-approved CGS-DATA-001 v0.3. Production scope is explicitly excluded: preserve CompanionStore and SQLite schema v2; do not add runtime lifecycle APIs, deletion, retention, transfer, export/import, backup/restore, memory projection, or gameplay behavior.

Starting repository state: branch `integration/cgs-unified`, HEAD `e952208c51feb8f343a84324306d7076231ec066`, tracking `origin/integration/cgs-unified`. Pre-existing modifications/untracked files were preserved. Initial full-suite run inside sandbox: 215 passed, 16 failed because local Unix socket bind was denied by sandbox policy, 1 skipped, 236 subtests. Reran the same no-cache offline command outside sandbox with approval: **231 passed, 1 skipped, 236 subtests passed**; the skip is the opt-in native F1 C++ probe requiring `LSB_SOURCE`.

### Contract model design underway

Use a test-only in-memory synthetic model under `tests/contracts/`, independent of `CompanionStore`. It will represent identity/configuration versions, claim-level privacy and provenance, beliefs, directional relationships, context exclusion/recall, typed dependency nodes, queued work, deletion outcomes, and staged recovery. The model is a proposed executable interpretation of policy invariants, not production behavior or a storage schema.

### Validation progress

- Baseline captured before test changes as above.
- C01–C20 and adversarial synthetic cases remain to be added and executed.
- No roadmap or README changes yet; synthetic validation must not be represented as a runtime capability.

### C01–C20 and adversarial model completed

Added `tests/contracts/lifecycle_model.py` and `tests/contracts/test_lifecycle_contract.py`. The model is in-memory and test-only; it does not import or modify CompanionStore. It represents stable IDs, versioned configuration, claim-level privacy, experiences, current interpretation artifacts, directional relationships, context exclusion/recall, dependency nodes, queued work, deletion outcomes, and ordered staged recovery.

All policy scenarios C01–C20 have executable assertions, plus 32 adversarial cases (52 passing focused cases total). Coverage includes mixed claim privacy, successive transfers, duplicate identity, cycles/invalid dependency edges, transitive invalidation across indexes/embeddings/caches/queued jobs, cross-companion review, correction/deletion races, and every staged-recovery gate failing closed.

The initial focused run exposed four test-model gaps: retrieval of mixed-private artifacts, cross-companion rebuild review, corrupt-manifest rejection, and an insufficient cross-companion test setup. The model/tests were corrected; an intermediate focused run passed 44/44, then recovery-gate fault injection expanded the final suite to 52/52. These were test-model failures, not production failures. Remaining ambiguities are documented rather than decided, including privacy precedence for derived summaries, recall authority, claim-level deletion scope, cross-companion review outcomes, operation concurrency, and deletion-state trust.

### Final validation and resumption checkpoint

- **Final full offline suite:** **283 passed, 1 skipped, 236 subtests passed**. Compared with the baseline of 231 passed, this adds 52 passing synthetic cases. The skip is the opt-in native F1 C++ probe because `LSB_SOURCE` was unset. The baseline attempt inside sandbox had 16 Unix-socket bind failures due sandbox restrictions; rerunning outside sandbox with approval passed.
- **Production boundary preserved:** `compainion_config/persistence.py`, CompanionStore behavior, SQLite schema v2, controllers, PSMS, and PCM were not changed. No lifecycle runtime API or real data/backup/restore was used.
- **Documentation:** Added `docs/CGS-DATA-002-SYNTHETIC-VALIDATION.md`; updated `docs/CGS-ENGINEERING-ROADMAP.md` to record this synthetic validation gate; README unchanged because no runtime capability was added.
- **Validation status:** Focused synthetic suite 52 passed; full suite as above. `git diff --check` and trailing-whitespace checks passed for task-touched files. No commit or push.
- **Next authorized boundary:** stop after validation. Any production lifecycle component, CompanionStore/schema migration, deletion/retention/transfer/export/backup, projection, or retrieval change requires separate authorization and resolution of the policy ambiguities listed in the validation report.
- **Files added/updated by this task:** `tests/contracts/lifecycle_model.py`, `tests/contracts/test_lifecycle_contract.py`, `docs/CGS-DATA-002-SYNTHETIC-VALIDATION.md`, `docs/CGS-ENGINEERING-ROADMAP.md`, and `PROJECT_STATUS.md`.

## CGS-DATA-001 v0.3 refinement · 2026-12-22

Owner-authorized documentation-only refinement of CGS-DATA-001 v0.2. Scope: correct L-01–L-12 approval labels; specify historical privacy categories; refine context exclusion and authorized recall; define granular future memory dependency invalidation; and make recovery fail closed without authoritative deletion state. Preserve the lifecycle matrix, lifecycle operations, existing C01–C10 scenarios, decision register, and roadmap. No runtime/schema/database/README changes, tests, or implementation are authorized.

Starting state verified: branch `integration/cgs-unified`, HEAD `e952208c51feb8f343a84324306d7076231ec066`, tracking `origin/integration/cgs-unified`. Pre-existing modifications to README/PROJECT_STATUS and untracked code/docs/cache files remain present and are preserved. CGS-DATA-001 v0.2 is a proposal, not approved policy; CGS-ARCH-001 v1.1 remains the approved directional baseline.

### Owner-decision classifications complete

In v0.3, L-06 is marked **explicitly owner-confirmed**. L-01–L-05 and L-07–L-12 are marked **owner-directed; details unresolved** because the owner set direction but actor permissions, periods, formats, mechanisms, and related details still need decisions. Proposed defaults are in a separate column and are not promoted to owner policy. Agreement to the reconciliation itself is not treated as approval.

### Privacy and context-reset refinements complete

The proposal defines five historical privacy classes: shareable experiences, shared personal history, creator-private information, third-party confidential information, and companion interpretations. It distinguishes these handling labels from provenance classes and legal ownership. Context is now separated into retention, active-context exclusion, authorized historical recall, and permanent deletion. Reset preserves identity/personality/history and remains subject to privacy filters; recall cannot override a fresh-context preference or disclose restricted prior-creator data.

### Dependency and recovery refinements complete

The proposed memory dependency model tracks source experiences/claims, interpretations, summaries, relationship implications, indexes/embeddings, and cached artifacts with granular derivation edges. Correction/deletion invalidates affected material before retrieval; independent support can survive recomputation, unsupported projections are removed, and cross-companion effects require review. Recovery now has a nine-step staged sequence and fails closed when authoritative deletion state is absent, corrupt, unauthenticated, or inconsistent. No graph, projection, deletion manifest, backup, or recovery implementation exists.

### Final v0.3 proposal checkpoint

CGS-DATA-001 v0.3 preserves the existing matrix, retention/deletion comparisons, L-01–L-12 register, lifecycle operation contract, C01–C10, and roadmap, and adds C11–C20. The document remains proposed for final approval; all assistant/Codex defaults and unresolved details remain unapproved. README was not changed because no implemented capability changed. No tests or runtime commands were run; documentation whitespace and tracked diff checks are the only validation.

- **Still unresolved:** L-01–L-05 and L-07–L-12 details, especially actor permissions/legal roles, retention periods, definitions/access rules for creator-private content, transfer approval/revocation, third-party permissions, deletion scope, authoritative deletion-state integrity/availability/retention, export/import conflict behavior, backup protection/expiry, and companion preference precedence.
- **Next recommended task:** owner review and final approval of CGS-DATA-001 v0.3 and resolution of the listed blocking details. Do not implement lifecycle functionality or memory projections before approval.
- **Files changed in this task:** `docs/COMPANION-DATA-LIFECYCLE-POLICY.md` (v0.3) and `PROJECT_STATUS.md`. No README, code, schema, database, PSMS, PCM, or controller changes. No commit/push.

## Companion data lifecycle and ownership policy review · 2026-12-22

Owner-authorized documentation and analysis only. Review ownership/control, retention, correction/deletion, continuity, portability, backups, recovery, and cross-companion privacy before memory projections or cognition. Do not implement runtime/schema/crypto changes, delete data, change controllers, or modify PSMS/PCM. CGS-ARCH-001 v1.1 remains approved directionally; recommendations below must remain proposed until owner decisions.

Starting state: `integration/cgs-unified`, HEAD `e952208c51feb8f343a84324306d7076231ec066`, tracking `origin/integration/cgs-unified`. Existing modified files and untracked architecture docs/cache directories are preserved. Actual current persistence is SQLite schema v2 with provenance/version checks, same-owner supersession links, transaction writes, and read-only integrity checks; it has no expiry, delete, export, backup/restore, encryption, or memory projections. Prior full suite: 231 passed, one skipped, 236 subtests.

### Owner directions reconciled

CGS-DATA-001 v0.2 now marks owner-confirmed directions separately from proposed implementation details. Confirmed: layered stewardship; companion disposition independent from account deletion; category-specific retention and no automatic significance deletion; scoped/verifiable deletion without universal-erasure claims; invalidate/recompute/remove unsupported dependent memories with cross-companion review; full individual continuity by default on transfer with optional fresh context and privacy restrictions; independent directional relationships; structured machine-readable export with human-readable views; backups required before dependable long-term memory; deletion-aware restore; provenance plus minimum authorized source copies; and future companion retention preferences subject to governance. L-06 full-continuity and fresh-context decision is explicit; context reset, archival, and deletion are distinguished.

### Lifecycle contract and synthetic acceptance scenarios prepared

The proposed contract specifies preconditions, proposed actor, affected/dependent records, expected result, reversibility, audit/provenance, and future tests for creation, active operation, ingestion, correction, supersession, retention, context reset, archival, transfer, deactivation, retirement, deletion, export, import, backup, and recovery. Ten synthetic scenarios cover transfer, fresh context, reset versus deletion, privacy, FFXI-to-Skyrim continuity, independent relationships, account deletion, correction/invalidation, and deletion-aware restore. No scenario is claimed as implemented or tested.

### Policy review complete

The revised [CGS-DATA-001 v0.2](docs/COMPANION-DATA-LIFECYCLE-POLICY.md) is proposed for final owner approval; legal/jurisdiction-dependent questions and technical implementation details remain explicitly open. No runtime, schema, database, deletion, backup, export, or memory functionality changed. README was not changed during this task because no implemented capability changed. No tests were run; `git diff --check` and trailing-whitespace validation were performed on documentation.

### Final v0.2 owner-review checkpoint

- **Owner decisions:** L-01 through L-12 directions are reconciled; L-06 full continuity is the default. See the status column for what is confirmed versus unresolved.
- **Still unresolved:** actor-specific access and legal roles; numeric retention periods; deletion eligibility/exception and all-copy scope; private previous-creator information definition; transfer consent/revocation; cross-party shared-content rules; export manifest and import conflict policy; backup frequency, encryption, RPO/RTO, expiry, and deletion manifest; source-provider terms; precedence of companion retention preferences.
- **Next recommended task:** final owner review/approval of CGS-DATA-001 v0.2 and decisions on the blocking details before lifecycle implementation or memory projections.
- **Files changed in this task:** `docs/COMPANION-DATA-LIFECYCLE-POLICY.md` (revised v0.2) and `PROJECT_STATUS.md`. README, CGS-ARCH-001 v1.1, source, and databases were not changed. No commit/push.

### Ownership and lifecycle analysis complete

The proposed ownership matrix separates authorship, logical stewardship, subject, and custodian for identity, creator settings, experiences, source evidence, memories, directional relationships, embodiments, derived indexes, exports, and backups. It covers account deletion, creator transfer, deactivation, retirement, cross-game movement, experience deletion, and ended relationships. No single party is assumed to control all records; one companion cannot automatically erase another companion's independently owned perspective. These are policy alternatives, not approved rights.

### Retention, deletion, portability, and backup analysis complete

The policy document compares indefinite, configurable, category-specific, significance-based, archive, automatic-expiry, and user-controlled retention. It recommends a category-specific direction for owner review, with diagnostics separate from durable experiences and no significance scoring initially. It distinguishes corrections from supersession, deletion of a source from invalidation/recalculation of derived understanding, and physical deletion from cryptographic erasure or restricted historical retention. Export and backup proposals include provenance, integrity checks, selective scope, staged import, backup expiry, and deletion-aware restore. No `.comp` format, numeric retention duration, encryption scheme, deletion behavior, or backup system was selected.

### Decision register and documentation complete

`docs/COMPANION-DATA-LIFECYCLE-POLICY.md` contains 12 owner decisions with options, trade-offs, recommendations, architectural effects, and memory-blocking status, plus a phased implementation roadmap. README was not changed because this review adds no implemented runtime capability. CGS-ARCH-001 v1.1 remains untouched as the approved directional baseline. This task made documentation changes only; no tests or runtime commands were run. `git diff --check` passed, and the new policy document has no trailing whitespace.

### Final lifecycle-policy review checkpoint

- **Repository:** branch and HEAD remain as recorded above; all pre-existing modified and untracked work is preserved. No commit/push or runtime/database operation occurred.
- **Completed:** actual implementation review; ownership matrix; retention/deletion alternatives; continuity, relationship privacy, source deletion and derived-memory analysis; export/import proposal; backup/recovery progression; 12-item owner decision register; proposed safe implementation sequence.
- **Not implemented:** all lifecycle APIs, deletion/erasure, retention enforcement, export/import, backup/restore, memory projections, encryption, schema changes, and README capability changes.
- **Owner approval required:** all decisions L-01 through L-12 in the policy document, especially data stewardship, account/companion deletion, category retention periods, derived-memory invalidation, transfer, relationship privacy, export scope, and backup/deletion propagation.
- **Next recommended task:** owner review and resolution of the lifecycle decision register, then authorize a dependency-aware lifecycle contract and synthetic policy tests before implementing memory projections.
- **Files changed in this task:** `docs/COMPANION-DATA-LIFECYCLE-POLICY.md` and `PROJECT_STATUS.md`. README and CGS-ARCH-001 v1.1 were not changed. No tests were run because this task was architectural research/documentation only; prior verified baseline remains 231 passed, one skipped, 236 subtests.

## Experience provenance, retention, and recovery · 2026-12-22

Owner-authorized scope: define explicit experience provenance and verification, preserve per-companion ownership and shared-event distinction, specify correction/conflict/supersession semantics, document retention/deletion/export/backup consequences, and strengthen integrity/recovery checks and tests. Preserve CGS-ARCH-001 v1.1 as the approved directional baseline. No autobiographical memory, interpretation, cognition, LLM, live gameplay, PSMS/PCM changes, controller changes, or irreversible deletion/encryption mechanism is authorized.

Starting state verified: branch `integration/cgs-unified`, HEAD `e952208c51feb8f343a84324306d7076231ec066`, tracking `origin/integration/cgs-unified`. The existing persistence implementation, untracked architecture/proof docs, modified README/PROJECT_STATUS, and untracked Python caches were present and preserved. The starting database schema was v1, with `ExperienceRecord` carrying only an `evidence_class` value (`synthetic`/`observed`), generic provenance, event ID, and ambiguous `occurred_at`. At task start there was no explicit provenance class, verification state, correction/supersession, deletion API, or integrity-report API. Prior full suite: 222 passed, one skipped, 236 subtests.

Milestones and final validation will be recorded below as completed.

### Provenance contract and schema v2 implemented

`ExperienceRecord` now distinguishes direct participation, direct observation, reported information, inference, and unverified claims. Evidence source class (`synthetic`/`observed`) is separate. Records support source identity, optional event/session refs, observation timestamp, event-time confidence, verification status/provenance, fixture classification, and append-only supersession links. Missing references are permitted only for unverified claims; every non-unverified verification status requires explicit verification provenance. Inference is never promoted by storage. SQLite schema v1 migrates to v2 while keeping old rows and classifying their ambiguous provenance and timestamp semantics conservatively. Focused tests currently pass **22 tests and 27 subtests**. No retention or deletion mechanism has been added.

### Retention and deletion analysis complete

The prototype has no application expiry/delete/export/backup API. Its explicit interim behavior is to keep records while the local database exists; this is not a production retention commitment and does not provide a user-requested deletion path. Corrections append a supersession link and retain the original, so correction is not erasure. Physical deletion from SQLite would not prove removal from free pages, snapshots, backups, exports, or SSD remapping. Cryptographic erasure would require an owner-approved key and backup design and has not been implemented. No derived memory projection exists; future deletion must account for derived records, exports, backups, and replicas independently. Owner decisions remain open for retention duration, deletion rights/meaning, export format, backup policy, and post-deletion recovery.

### Recovery and integrity validation complete

Schema v1-to-v2 migration, unknown future-version rejection, append-only correction lineage, ownership foreign keys, malformed-record detection, and `check_integrity()` are covered by isolated SQLite tests. `check_integrity()` reports SQLite structural results, FK violations, and application record decode/version failures; it does not repair or reconstruct records. Failed FK writes leave no record and the database passes integrity checks. Focused persistence/configuration validation: **22 passed, 27 subtests passed**. Full offline suite: **231 passed, 1 skipped, 236 subtests passed**. The native F1 C++ probe is skipped because `LSB_SOURCE` is unset. No server or gameplay was used.

### Final current-task checkpoint

- **Completed:** five-class provenance contract; independent event/observation/record timestamps and confidence; explicit verification/provenance; fixture classification; same-owner append-only correction/supersession; conservative migration of legacy records; integrity and ownership checks; retention/deletion/export/backup analysis; focused documentation and README update.
- **Not implemented:** memory projection, interpretation, cognition, automatic verification, retention expiry, user deletion, secure erasure, export, backup/restore, automatic repair, or data replication.
- **Owner decisions:** retention duration and scope; deletion meaning/rights; derived-memory invalidation; export format; backup contents/retention and deletion/recovery behavior; whether/when cryptographic erasure is needed. Existing creator-safeguard and other v1.1 decisions also remain open.
- **Next recommended task:** owner approval of a retention/deletion/portability policy before adding a user-facing deletion or memory projection feature. No memory interpretation work should start first.
- **Files changed in this task:** `compainion_config/persistence.py`, `compainion_config/__init__.py`, `tests/configuration/test_persistence.py`, `docs/COMPANION-PERSISTENCE-PROOF.md`, `README.md`, and `PROJECT_STATUS.md`. Existing untracked architecture/reconciliation/roadmap docs and cache directories remain preserved. No commit or push.

## Two-companion persistence proof · 2026-12-22

Owner approval records CGS-ARCH-001 v1.1 as the directional baseline and authorizes only the two-companion persistence and identity-isolation proof. Clarifications: contract dependency order is Identity/embodiment references → Personality/motivation → Experience/memory → Governance → Relationships → Cognition → Collective coordination; the first proof demonstrates persistence and isolation only, with any interpretations limited to synthetic fixtures; creator safeguards remain an explicit owner decision and are not being made irreversible architectural rules.

Authorized scope: persist two independent identities and configurations, distinct purpose/preferences/motivation/temporary-state fields, separate synthetic experience records for a shared event, and directional relationship records; verify restart recovery and modification isolation. Excluded: cognition/LLM, personality or relationship evolution, autonomy implementation, game integration, controller changes, live gameplay, and all remaining roadmap work.

Starting state verified for this task: branch `integration/cgs-unified` at `e952208c51feb8f343a84324306d7076231ec066`, tracking `origin/integration/cgs-unified`. Existing modified `README.md` and `PROJECT_STATUS.md`, untracked architecture/reconciliation/roadmap documents, and untracked Python cache directories were present; all are preserved. The notes below record progression from design selection through implementation and validation.

The selected design, implementation milestones, and test results will be appended here as the work proceeds.

### Persistence design selected

The repository had no existing persistent companion store: `compainion_config/model.py` provides immutable in-memory identity/configuration values, and `compainion_control/journal.py` is a bounded operational journal. The proof adds a CGS-owned SQLite store using Python's standard library, explicit schema versions, foreign keys, and transaction-backed record writes. SQLite was selected for atomic writes and independently keyed records with no runtime dependency. The default location is a user-local CGS data path, with explicit path injection for isolated tests. Experience records are separate from EventJournal and carry synthetic/observed evidence classification and provenance; relationship keys are directional. This is a narrow persistence foundation, not a cognition or memory engine.

### Identity/configuration persistence implemented

`compainion_config/persistence.py` now stores versioned `CompanionProfile` records around the existing identity and configuration value objects. Creator purpose/provenance, preferences, current motivation, and temporary state are distinct fields. Companion updates use revisions to reject stale writes. The first focused run passed 13 tests and 27 subtests, including the existing configuration model tests. The two-companion experience/relationship case is implemented and covered by a subprocess restart test.

### Experience and relationship persistence implemented

`ExperienceRecord` and `RelationshipRecord` are stored in separate tables. The two experience records can reference the same synthetic event while retaining distinct IDs and companion foreign keys. Directional relationship pairs have separate source-to-target keys and reject conflicting duplicate writes. Schema/version errors, malformed JSON, missing records, foreign-key failures, duplicate evidence IDs, and stale profile revisions have focused coverage. A fresh subprocess test verifies recovery from the same temporary SQLite file. The focused suite passed 13 tests and 27 subtests; the full-suite result is recorded below.

### Final implementation checkpoint · 2026-12-22

- **Repository:** `integration/cgs-unified`, HEAD `e952208c51feb8f343a84324306d7076231ec066`, tracking `origin/integration/cgs-unified`. No branch switch or commit occurred. The prior untracked Python caches remain untouched.
- **Completed:** SQLite schema v1 and store; stable identities and versioned profiles; separate purpose/provenance, preferences, motivation and temporary state; independently owned experience records; directional relationship records; revision/conflict handling; fresh-subprocess restart recovery; focused technical documentation; README and architecture/roadmap/reconciliation updates.
- **Validation:** focused persistence plus configuration tests: **13 passed, 27 subtests passed**. Full offline suite: **222 passed, 1 skipped, 236 subtests passed**. The skipped native F1 C++ probe requires `LSB_SOURCE` (unset). The first full run hit 16 Unix socket fixture bind denials in the sandbox; the escalated rerun passed. `git diff --check` passed. No live server/gameplay or production data was used.
- **Synthetic boundary:** both experience entries and all relationship values in proof tests are synthetic. The `observed` evidence option is not validated against telemetry; no operational journal or CureCapture data becomes an experience.
- **Not completed:** cognition, personality development, autonomous activity, actual autobiographical memory, relationship evolution, creator governance/safeguards, backup/deletion/export policy, schema migration, production UI integration, game adapter use, and live gameplay.
- **Owner decisions:** creator safeguards remain open. Other architecture decisions remain listed in CGS-ARCH-001 v1.1; this proof does not settle them.
- **Exact next recommended action:** review the persistence proof and decide whether to authorize a contract-focused design and test for experience provenance, retention, and recovery before any interpretation or cognition work. Keep formation replay independent. No wider roadmap scope is authorized by this task.
- **Files changed:** `compainion_config/persistence.py`, `compainion_config/__init__.py`, `tests/configuration/test_persistence.py`, `docs/COMPANION-PERSISTENCE-PROOF.md`, `docs/CGS-ARCH-001.md`, `docs/CGS-ENGINEERING-ROADMAP.md`, `docs/REPOSITORY-ARCHITECTURE-RECONCILIATION.md`, `README.md`, and `PROJECT_STATUS.md`. Existing untracked cache directories were present before this task and were preserved.

## Unified development checkpoint · 2026-12-22

`integration/cgs-unified` combines the preserved Trust/formation and manual Fields of Valor branches without merge conflicts. This task reproduced the combined offline baseline: 213 passed, one skipped, 236 subtests passed. The skipped test is the opt-in native F1 C++ probe; it requires `LSB_SOURCE`, which was unset. The successful run used the repository `.venv`, disabled Python bytecode and pytest cache, and ran outside the sandbox because sandbox socket binding is denied. The original branches remain preserved; canonical main has not been merged. Formation remains advisory/offline; live navigation, FoV registration confirmation, event timeout/recovery and leader-action observation remain open. Historical counts below refer to earlier checkpoints.

**Status snapshot:** 2026-12-22
**Repository:** `blAIneaidotme/compAInion-game_substrate`
**GitHub main at resumption** — `7a3badb`
**Documentation work:** PR #4, `docs/project-readme-and-status`, remains an open documentation branch targeting `main`. The local resumption branch also includes the recovered [WHM review](docs/whm-capability-and-state-investigation.md). All 302 inventory rows matched the pinned extractor.

This is the concise current-state and resumption record. [CGS-ARCH-001 v1.1](docs/CGS-ARCH-001.md) is the owner-approved directional baseline; only separately authorized scope may proceed. The [repository reconciliation](docs/REPOSITORY-ARCHITECTURE-RECONCILIATION.md) distinguishes the audit snapshot from the persistence implementation. These do not replace the detailed [orientation](PROJECT_ORIENTATION.md), [reconciliation ledger](RECONCILIATION_STATUS.md), [capability checkpoint](JOB_CAPABILITY_CHECKPOINT.md), or source conversations.

## FFXI Trust research

[Resumption record](JOB_CAPABILITY_CHECKPOINT.md#trust-resumption--2026-12-22) · [Source findings](docs/ffxi-trust-checkpoint-02.md) · [Validation ledger](docs/ffxi-trust-live-results.md)

The source audit covers 122 scripts and 440 gambit registration sites. Nine requests fail the assigned NPC spell-list check. The PC matrix remains at 302 rows. All 12 live cases are unrun. The [native F1 audit and diagnostic](docs/ffxi-trust-live-validation.md#native-execution-path) supersede the manual predecessor comparison. The [isolated map build](docs/ffxi-trust-live-validation.md#isolated-native-build) linked successfully and passed the native capture checks. All 12 synthetic movement states matched the original controller. The next step is a separate test environment with its own database, services and zone meshes for startup and capture verification. The [PC baseline](docs/ffxi-trust-evidence.md#player-comparisons-for-checkpoint-03) now covers the turn and return and a cropped Cure replay. The local integration suite passed 182 tests and 61 subtests, including 13 restored regressions. The native link test passed separately. Manual Fields of Valor work has since been preserved and merged into the unified development branch.

## Formation System · offline validation

[CGS-114](RECONCILIATION_STATUS.md#formation-capabilities) records five player-centered layouts and a Native option where supported. The [architecture](PROJECT_DIRECTION_AND_PROGRESS.md#formation-system) separates slot assignment, spacing, movement, preferences and game integration. Existing PC follow and native Trust behavior remain unchanged. No formation UI, persistence or movement binding exists. The [source comparison](PROJECT_DIRECTION_AND_PROGRESS.md#formation-adapter-capabilities) found no safe mixed-group dispatch. The [offline prototype](PROJECT_DIRECTION_AND_PROGRESS.md#offline-formation-validation) passed 25 tests across configurable layouts, preferences, protected ownership and replay. This checkpoint passed 207 tests including the existing C++ probe. OPEN-059 remains open. Next is group transition replay without dispatch. Native F1 remains a separate, unrun validation task.

## 1. Project objective and repository role

CompAInion's long-term direction is a persistent, configurable cast of AI companions with distinct identities, personalities, roles, relationships, and continuity, able to guide or participate in supported games. The intended product includes a reusable Game Substrate, game-specific adapters, player-governed permissions, persistent companion continuity, an Orchestrator, a portal/out-of-game experience, and multiple companions.

**FFXI is the current proving ground, not the product definition.** This repository currently implements a prototype and evidence boundary for FFXI companion control and WHM capability evaluation. It is not yet the production shared companion-intelligence runtime or a multi-game platform.

PSMS server management and CGS are independent projects; CGS must not depend on private-server hosting. The owner-approved v1.1 directional architecture treats ImAgInary Friends as the companion experience delivered through CGS, while detailed product/runtime/Orchestrator implementation boundaries remain unresolved. Personal companions and simulated world NPCs are distinct concepts.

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
- [docs/CGS-ARCH-001.md](docs/CGS-ARCH-001.md) — owner-approved v1.1 directional target architecture; implementation remains separately scoped.
- [docs/REPOSITORY-ARCHITECTURE-RECONCILIATION.md](docs/REPOSITORY-ARCHITECTURE-RECONCILIATION.md) — code/test evidence, seven-contract mapping, discrepancy register, and preservation rules.
- [docs/CGS-ENGINEERING-ROADMAP.md](docs/CGS-ENGINEERING-ROADMAP.md) — dependency-aware proposed migration and validation sequence.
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

## Architecture reconciliation audit snapshot · 2026-12-22

- Audited at the starting revision `e952208c51feb8f343a84324306d7076231ec066` on `integration/cgs-unified`, tracking `origin/integration/cgs-unified`. No implementation or Git state was changed. Existing untracked Python cache directories were preserved.
- Verified Trust commit `db3af11` and Fields of Valor commit `e7df928` are ancestors of the unified checkout. The current unified branch preserves both; the Trust resumption worktree remains available. Missing worktree paths remain recorded as prunable and were not cleaned.
- Reproduced offline suite: **213 passed, 1 skipped, 236 subtests passed**. Skip: opt-in native F1 C++ probe requires `LSB_SOURCE`; it was unset. No live game or server was contacted. The pass does not validate the proposed architecture or live Trust formation.
- The audit produced the v1.1 target architecture, repository evidence/contract mapping, discrepancy report, and dependency-aware roadmap. The owner later approved v1.1 as the directional baseline and clarified its dependency order and proof limits; see the current checkpoint above.
- The four model reviews were available only as summaries supplied in the request; standalone full reports were not found in inspected repository/session material. The exported original design conversations include user and assistant turns; their user requirements and assistant proposals are kept distinct.
- Owner decisions still include identity ownership/portability, purpose/charter authority, personality development, memory retention/deletion, relationship dimensions and safeguards, autonomy/refusal/offline scope, simultaneous-world/time semantics, cross-game transfer, and resource budgets.
- **Next action at that historical checkpoint:** owner review of CGS-ARCH-001 v1.1. The subsequent authorization and completed persistence proof supersede that recommendation; the current next step is listed above.
- **Files changed in that earlier audit:** `README.md`, `PROJECT_STATUS.md`; added `docs/CGS-ARCH-001.md`, `docs/REPOSITORY-ARCHITECTURE-RECONCILIATION.md`, and `docs/CGS-ENGINEERING-ROADMAP.md`.

## Ecosystem responsibility boundaries

| Project | Owns | Does not own |
|---|---|---|
| PSMS | Private game-server infrastructure, acquisition, installation, builds, configuration, databases, backups, lifecycle, monitoring, realms and infrastructure administration | Companion identity, personality, memory, tactics or AI character decisions |
| CGS | Persistent AI-character identity, personality, memory, relationships, autonomy, capabilities, tactical coordination and game-specific character control | Private-server lifecycle, host administration, infrastructure credentials or server database ownership |
| PCM | Codex transcript discovery, indexing, task and session continuity, evidence-linked recovery and Git-state reconciliation | Game runtime, companion memory, PSMS operations or general-purpose AI orchestration |

CGS and PSMS remain independently useful. Neither requires a shared runtime or mandatory dependency on the other. PCM remains outside both runtime architectures.

Game-specific adapters translate CGS intent into supported observation and action interfaces. Native game and server outcomes remain authoritative. Requested, transmitted and confirmed actions must remain distinguishable.

These responsibility boundaries describe architectural ownership, not completed implementation or authorization for new development.

## Unified repository reconciliation — 2026-12-23

- Verified implementation revision: `e1b4e5e` on `integration/cgs-unified`.
- Conversation archives organized by source account.
- Architecture, governance contracts, persistence proof, and FFXI engineering work preserved.
- All fetched remote branches reconciled.
- Local and remote unified branches synchronized.
- Regression command: `.venv/bin/python -m pytest -q -rs`.
- Results: **283 passed, 1 skipped, 236 subtests passed in 6.72 seconds**.
- Skipped test: `tests/test_native_trust_probe.py:102`, requiring `LSB_SOURCE` for the pinned native C++ probe.
- No failed tests.
- No outstanding main-exclusive commits at verification.
- Offline verification does not establish live-game behavior or production readiness.
- Existing architecture approvals, proposed contracts, and implementation authorization boundaries remain unchanged.
