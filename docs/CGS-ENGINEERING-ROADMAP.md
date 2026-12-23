# CGS Engineering Roadmap — Proposed, Dependency-Aware

**Date:** 2026-12-22

**Authority:** Directional sequence aligned with owner-approved [CGS-ARCH-001 v1.1](CGS-ARCH-001.md); only individually authorized scopes may proceed

**Reconciliation:** [Repository evidence and discrepancy register](REPOSITORY-ARCHITECTURE-RECONCILIATION.md)

This roadmap does not authorize implementation beyond scopes explicitly approved by the owner. It preserves current engineering tracks and describes acceptance gates. The target is persistent individual companions first; games are environments they inhabit.

## Dependency overview

```text
Owner contract approval
  └─ Identity + ownership + purpose
       ├─ Personality / motivation separation
       ├─ Experience evidence and memory policy
       │    └─ Memory projection and retrieval
       └─ World embodiment reference
            └─ Governance/autonomy
                 └─ Individual decision context
                      ├─ Directional relationships
                      └─ Collective coordination and social contracts
                           └─ Game adapters and approved execution proposals

Shared inference optimization follows isolated contexts and measured demand.
FFXI controller, Trust validation, and offline formation replay continue in parallel.
```

## Product architecture phases

| Phase | Objective and reused components | New work and dependencies | Acceptance criteria | Validation and risks |
|---|---|---|---|---|
| **0 — Contracts and source authority** | Reuse CGS-ARCH-001 v1.1, `CompanionIdentity`, configuration, capability types, controller/API boundaries, original user conversations, and audit. | Owner review of seven contracts and the decisions listed in architecture. Establish source-of-truth and schema ownership. | Approved contracts distinguish identity/personality/motivation/memory/relationship/governance/cognition/embodiment. Every statement is labeled owner requirement, existing implementation, proposal, or unresolved. | Documentation review only. Risk: over-specifying before a small proof; keep schemas and invariants minimal. **Current state:** owner-approved directional baseline; the dependency order and proof limits are recorded in CGS-ARCH-001 v1.1. |
| **1 — Persistent identity and creation** | Reuse `CompanionIdentity`, `CompanionConfiguration`, existing validation/UI patterns. | CGS-owned versioned persistence, creator-purpose provenance, separate preference/motivation/state fields, load/save and restart recovery. | Two identities with stable IDs and independent configurations survive process restart; unknown schema fails safely; changing one identity does not affect the other. The authorized proof uses SQLite schema v1 and synthetic records. | Offline only. Risk: treating an account, character, role, or model as identity. The initial proof is not a complete identity lifecycle, deletion/export policy, or migration system. **Status:** implementation proof completed/validated in the task checkpoint. |
| **2 — Experience and memory foundations** | Reuse event provenance patterns, action outcome stages, sanitized capture, and replay techniques—not the volatile journal as memory storage. | New CGS durable experience journal and separate interpretation/memory projections. Depends on identity plus retention, privacy, correction, deletion, recovery, and provenance decisions. | A synthetic event can be captured as evidence, selectively promoted to an attributed experience, projected into a memory, retrieved later, and cited by a decision; source evidence remains unchanged; deletion/correction behavior is demonstrated. | Offline fault/restart tests. Risk: raw telemetry becoming autobiography or indefinite retention. No PCM dependency. |
| **3 — Individual context, personality, motivation, decision provenance** | Reuse configuration and `Tactics`/`Preference` as input examples, capability resolver and typed request/result envelope. | Separate personality, creator preferences, motivations/goals, temporary state, learned tendencies, and per-companion decision context. Depends on identity and memory reference contracts. | Two companions receive the same synthetic experience but retain distinct isolated context and produce separately attributable fixture decisions; each decision lists relevant sources and governance constraints. | Begin deterministic, no LLM. Risk: role or tactical preference mutating personality; assert separation in tests. |
| **4 — Directional relationships** | Reuse stable identity IDs, experience references, event provenance. | CGS relationship store with directional perspectives, separately typed dimensions, history, and safeguards. Depends on identity, experience, and owner-approved relationship semantics. | Two companions can have different A→B and B→A states; updates cite experiences; a tactical assignment does not alter a persistent relationship; safeguarded creator rules are independently enforced. | Offline only. Risk: one affinity score or model inference treated as relationship truth. |
| **5 — Autonomy and governance** | Reuse controller safety gates and local API’s explicit allowlist/outcome distinctions as execution-side patterns. | Product-level policy evaluation for autonomous/suggested/negotiated/approval/prohibited activities. Depends on identity, capability, motivation, creator purpose, and activity scopes. | Synthetic policy matrix proves willingness ≠ permission ≠ capability; unknown blocks or requests review as defined; no proposal bypasses controller validation. | Offline policy tests first. Live actions remain separately authorized. Risk: duplicating or weakening deterministic controller rules. |
| **6 — Collective coordination and social agreements** | Reuse formation proposals/replay, capability resolver, group snapshots, request lifecycle/journal patterns. | Deterministic party planner and ephemeral proposal/accept/counter/reject/revoke/expiry records. Depends on capability/preference/commitment semantics and autonomy. | Three synthetic companions negotiate capability-backed duties; individual veto is honored; expiry/roster/eligibility changes retire commitments; conflicts remain visible; safety has priority. | Synthetic parties; no distributed agents or message broker. Risk: coordinator replacing individual identity/autonomy. |
| **7 — World/embodiment adapters and cross-game continuity** | Reuse FFXI controller, capability catalog, control API, Trust research, and traceability. | Versioned game-neutral embodiment/observation/action contracts; gradually wrap FFXI; only later implement another game adapter. Depends on approved identity, governance, and adapter contract. | FFXI mappings retain source-specific semantics; a synthetic second game can represent different capability/progression; unsupported mappings remain unknown; companion ID survives embodiment replacement. | Offline contract fixtures first. FFXI live validation requires isolated environment and authorization. No FFXIV claim before actual adapter and tests. |
| **8 — Shared inference and resource scheduling** | Reuse separate decision-context envelope and profile/identity references; use existing local model assets only if a runtime is approved and available. | Optional inference adapter/scheduler after individual contexts exist. Compare independent requests, batching, and combined prompting as a negative/control case. | Zero cross-identity context leakage in defined tests; outputs and memory retrieval remain attributable; measured p50/p95 latency, throughput, peak RSS, and idle footprint meet owner-set budgets. | Local benchmark, no model download. Risk: introducing service complexity before demonstrated model need; combined prompt not accepted for autonomous independent decisions. |

## Parallel preservation tracks

These tracks can continue without waiting for identity persistence because they preserve current technical behavior and do not claim the full companion architecture:

1. **Formation:** multi-actor synthetic transition replay in `tools/formation.py` and `tools/formation_replay.py`, advisory only. Cover roster changes, stale observations, route conflicts, owner restoration, and assignment stability.
2. **Trust/F1:** continue isolated native validation preparation. Current evidence has zero qualifying live F1 trials and an opt-in C++ probe skipped unless `LSB_SOURCE` is set. Do not bind formation to live Trust movement from source evidence alone.
3. **Fields of Valor:** preserve merged manual interaction behavior and existing regressions; investigate confirmation/timeout/recovery only in its own bounded engineering task.
4. **Controller/API/WHM:** retain deterministic decision authority, capability provenance, unknown-state handling, protocol and regression coverage. No broad action dispatcher or architecture rewrite is implied.

## Validation gates

- Every phase has offline tests for its own schema and failure conditions before dependent integration.
- Persistence must test restart, malformed data, migration, duplicate events, and recovery.
- Memory must prove source evidence and interpretation remain separate and decision influence is traceable.
- Collective tests must verify individual rejection, expiration, capability invalidation, and deterministic execution gates.
- Cross-game claims require an implemented second adapter; FFXI evidence cannot stand in for FFXIV.
- Live validation is a separate owner-authorized gate with exact revision, environment, accounts, and outcome evidence. Offline passes never promote to live claims.

### CGS-DATA-002 synthetic lifecycle contract validation

The owner-authorized contract-validation task added an isolated in-memory model and 52 synthetic cases for CGS-DATA-001 v0.3 C01–C20 plus adversarial privacy, dependency, and recovery checks. It does not change CompanionStore or SQLite schema v2 and does not implement production lifecycle behavior. See [CGS-DATA-002 synthetic validation](CGS-DATA-002-SYNTHETIC-VALIDATION.md) for scope, results, and remaining contract ambiguities. Any production lifecycle implementation still needs separate authorization and must resolve the listed open decisions first.

The [CGS-DATA-003 register](CGS-DATA-003-DECISION-REGISTER.md) records D01 and D02 as owner-approved directions and D03 as an owner-directed model with detailed contract matters unresolved. Checkpoint 03 is the latest owner-directed information-governance model; it distinguishes human personal information, shared experience records, AI-generated information, and collective intelligence. The D03 documents are policy/contract materials, not production privacy functionality, and do not authorize lifecycle implementation.

Checkpoint 03 records an owner-directed distinction among human personal information, shared experience records, AI-generated observations/decisions, and collective intelligence. It requires human-readable personal-data portability, rejects participation as blanket ownership/veto over AI-generated experience, and places potential knowledge commercialization under owner governance without implying AI legal ownership. Public companion discovery is eligible, with listing as a separate opt-in; private companions may contribute eligible AI knowledge without exposing protected personal data. Detailed rules and implementation remain subject to owner review and separate authorization.

## Commercial ecosystem architecture path — proposed

The independent review in [CGS Commercial Ecosystem Architecture](CGS-COMMERCIAL-ECOSYSTEM-ARCHITECTURE.md) maps the proposed creator economy to actual repository components. No marketplace, transfer, knowledge-product, executable-extension, licensing, or payment capability exists in the inspected CGS implementation. Existing identity/provenance records, capability catalog and resolver, protocol-v2 FFXI adapter boundary, and advisory formation/replay are foundations only; they are not product or extension APIs.

Recommended dependency order:

1. Define a knowledge-claim/package contract that keeps experience evidence, derived claims, validation, and executable capability distinct.
2. Define privacy-safe packaging, provenance, corrections, withdrawal, and human personal-data export boundaries in line with D03 Checkpoint 03.
3. Validate local, portable knowledge import and expertise composition, preserving source attribution and conflicting claims.
4. Define declarative configuration and formation package formats separately from executable extensions; use offline replay to validate formations.
5. Specify a versioned game-adapter/extension contract while preserving deterministic controller authority.
6. Only after contract review, evaluate an isolated extension sandbox, least-privilege permissions, resource limits, package signing, revocation, and rollback.
7. Establish package trust, compatibility, validation, and licensing/authorization policies.
8. Specify companion transfer and authorized duplication as distinct identity-lineage operations.
9. Resolve commercial, legal, accounting, creator-payout, refund, and dispute policies.
10. Consider a separate Exchange service only after the preceding data, safety, authorization, and operating contracts are reviewable.

CGS must continue to operate without Exchange; local companion identity and permitted knowledge should not depend on marketplace availability. Exchange may own listings, discovery, transactions, entitlements, payouts, refunds, and marketplace disputes. A creator/developer platform may own authoring and validation workflows. Any shared blAIne identity, signing, artifact, or payment service is a future dependency only if independently established and justified. PSMS remains responsible for environments; it does not own companion cognition. PCM remains a developer continuity tool with no CGS runtime dependency.

This sequence is proposed, not implementation authorization. Owner decisions still include package evidence thresholds, privacy/dispute handling, transfer and duplication authority, extension sandbox/trust requirements, licensing scope, commercial terms, and the extent of any shared platform services. Applicable legal and contractual requirements need separate review. Existing FFXI, Trust, formation/replay, diagnostics, and Fields of Valor tracks remain independent and should not wait for commerce architecture.

## CGS-KNOW-001 knowledge architecture path — proposed

[CGS-KNOW-001](CGS-KNOW-001-KNOWLEDGE-CLAIM-PACKAGE-CONTRACT.md) defines a proposed knowledge hierarchy and contract. It confirms that current persistence stores participant-attributed experiences, not atomic knowledge claims or dependency graphs; `Bundle` is a static capability catalog/template, not a knowledge product. Preserve those meanings.

Recommended dependency path:

1. Review the claim/revision, evidence-edge, applicability, validation, package, and acquisition vocabulary. Keep provenance, confidence, validation, privacy, collective eligibility, distribution authorization, and capability authorization distinct.
2. Continue lifecycle/provenance work in parallel. Before production claim persistence or package export, reconcile privacy classification, correction/deletion propagation, and recovery guarantees with D03 and CGS-DATA-001.
3. Validate a synthetic contract for claim conflicts, imported knowledge attribution, package integrity/compatibility, privacy-filtered export, and dependency invalidation.
4. If authorized, build a minimal local knowledge prototype separate from `ExperienceRecord` and `CompanionProfile`; defer schema migration until the prototype demonstrates the necessary persistent relations.
5. Add local package import/export and composition before Exchange integration. Packages must work offline under applicable local authorization and cannot grant game actions.
6. Define expertise assessments only after evidence types and outcomes are measurable; distinguish acquired, participated, successful, and repeatably demonstrated.
7. Add adapter-specific cross-game mappings only where game implementations and validation evidence exist. Keep FFXI capability resolution and deterministic controller gates authoritative.
8. Consider Exchange entitlements after local package semantics and privacy/authorization policy are established. Executable extensions remain a separate, later security track.

Stable claim IDs/revisions, source lineage, privacy/dependency propagation, immutable package releases, and separation from capability/permission are early architecture requirements. Marketplace topology, payment terms, signing provider, universal cross-game ontology, advanced search, and extension runtime can be deferred. No step above authorizes production work.

## CGS-VOICE-001 voice and presence path — proposed

[CGS-VOICE-001](CGS-VOICE-001-VOICE-PRESENCE-ARCHITECTURE.md) reconciles current source and provider documentation. CGS has no voice subsystem today; the FFXI controller is not a communication adapter and no FFXIV adapter was located in this checkout. Voice identity and communication intent belong to CGS; platform adapters transport presence/audio; PSMS and PCM remain outside this subsystem.

Recommended sequence:

1. Review a persistent provider-neutral voice-persona contract linked to companion identity, and settle listening, participation, voice-likeness, retention and consent rules.
2. Validate presence capabilities, participant identity versus audible voice identity, conversation arbitration, mute and quiet-time behavior in synthetic tests.
3. Prototype local shared TTS using two persona bindings and measure Steam Deck CPU, memory, latency, power and differentiation. Do not instantiate one model per companion.
4. Prototype consent-gated local ASR/VAD with transient audio, speaker attribution, echo suppression and explicit uncertainty handling.
5. If separately authorized, evaluate one Discord bot identity and DAVE-compatible outbound audio; test receive/transcription only with pinned compatible dependencies and explicit room consent. One bot account remains one platform-visible participant even when it uses several companion voices.
6. Treat TS3 as a time-bounded optional prototype only after commercial SDK terms and participant limits are confirmed; its planned EOL target is December 31, 2027. Request Ventrilo vendor guidance before considering a supported adapter because no public external audio API was located in official materials reviewed.
7. Consider an optional native CGS Communication Service only after persona, orchestration, privacy and resource behavior are established. It must remain separate from cognition and optional for external platforms.
8. Connect voice-derived experiences/claims only after the lifecycle and CGS-KNOW provenance/privacy dependencies are validated.

Voice persona can be designed independently of a game adapter or marketplace. Raw audio and transcripts must not become permanent memory by default. Provider accounts, remote ASR/TTS, platform registration and a native room service each need separate authorization. The current platform facts, evidence limits and future scenarios are recorded in CGS-VOICE-001; no voice code or live account use is implied.

## CGS-VOICE-001 voice and presence path — proposed

[CGS-VOICE-001](CGS-VOICE-001-VOICE-PRESENCE-ARCHITECTURE.md) reconciles the current repository and provider documentation. CGS has no voice/audio subsystem, and no FFXIV adapter was located in this checkout. Companion identity, communication intent, and conversational policy belong in CGS; external providers are optional transport adapters. PSMS and PCM remain outside the subsystem.

Recommended sequence:

1. Review a persistent provider-neutral voice-persona contract linked to companion identity; settle participation/listening consent, voice-likeness, transcript retention and human controls.
2. Validate adapter capability declarations, one platform identity versus multiple audible companion voices, turn arbitration, mute and quiet-time behavior with synthetic tests.
3. Prototype local shared TTS using two personas and measure Steam Deck latency, CPU, RAM, GPU/power and voice differentiation. Do not load one speech model per companion.
4. Prototype consent-gated local ASR/VAD with transient audio, echo suppression, speaker attribution and explicit uncertainty.
5. If separately authorized, evaluate one Discord bot identity with current DAVE-capable dependencies; validate outbound audio first, then receive/transcription under explicit room consent. One bot remains one visible participant.
6. Consider TS3 only as a time-bounded licensed compatibility prototype; the current EOL target is December 31, 2027. Seek Ventrilo vendor clarification before any implementation because no supported public external audio API was located in the reviewed official material.
7. Consider a native CGS communication service after local voice persona, orchestration, privacy and resource behavior are validated; keep it optional and separate from cognition.
8. Connect conversation-derived experiences/claims only after D03 and CGS-KNOW-001 provenance/privacy dependencies are reviewed and tested.

Voice identity and turn orchestration may be researched in parallel with lifecycle and knowledge work. Recording, provider registration, SDK licensing, external integration and a native room service are separate owner-authorized steps; no code is authorized by this roadmap.

## CGS-CRG-001 commercial and resource-governance path — proposed

[CGS-CRG-001](CGS-CRG-001-COGNITIVE-RESOURCE-GOVERNANCE.md) records the revised owner direction: Free/Foundation/Advanced/Complete are cumulative feature/configuration tiers; intelligence architecture is common across tiers; Free has meaningful choices in every major category; and all tiers participate in the creator economy. Earlier gameplay-hour tier proposals are not approved. No commercial/inference governance implementation exists in the inspected repository.

Treat three independent mechanisms as separate contracts and ledgers:

1. **Subscription clock:** absolute paid-through calendar time, not paused by gameplay inactivity.
2. **Capability Entitlement Registry:** central, versioned feature grants; components declare feature requirements instead of scattering tier checks.
3. **Cognitive Resource Orchestrator:** mandatory authorization, budget reservation, scheduling, metering and reconciliation for inference/audio/model operations, independent of subscription expiry and feature entitlement.

Creator participation (basic authoring, validation submission, publishing/listing, licensing, sale and payout eligibility) is available at every tier. Higher tiers may add authoring and management convenience, never the sole ability to create/sell. Downgrade preserves companion identities, configurations, history, products, earnings and transaction records; exact feature fallback/read-only behavior remains for owner review. Resource allowances may differ by tier but do not imply a different intelligence quality. Resource exhaustion must be disclosed, never role-played as fatigue.

Recommended dependency order: define feature/entitlement and usage-event contracts; test tier monotonicity, universal creator access, independent clocks, concurrent reservations and downgrade preservation synthetically; prototype a mock/local CRO before adding multiple inference providers or background cognition; benchmark shared model/audio workloads on target consumer hardware; then validate local entitlement handling. Billing, provider credentials, marketplace changes and payment integration require separate authorization and commercial/legal decisions.

## Decisions blocking later product phases

Owner decisions remain required for identity ownership/portability; purpose/charter lifecycle; memory deletion/retention; personality development; relationship dimensions and creator safeguards; autonomy/refusal/offline activity; simultaneous-world/time semantics; cross-game transfer rules; resource budgets; and any live movement authority. Shared inference runtime is not selected.

## Resumption point

The owner-authorized Phase 1 persistence proof is recorded in [COMPANION-PERSISTENCE-PROOF.md](COMPANION-PERSISTENCE-PROOF.md). The next new product step should be selected after its review and the remaining owner decisions; the offline group-transition formation replay remains an independent preservation track and does not depend on companion cognition.
