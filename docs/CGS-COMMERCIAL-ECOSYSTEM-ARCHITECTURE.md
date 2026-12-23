# CGS / blAIne Commercial Ecosystem — Architecture Review

**Date:** December 22, 2026
**CGS baseline:** CGS-ARCH-001 v1.1
**Lifecycle baseline:** CGS-DATA-001 v0.3
**Governance refinement:** CGS-DATA-003 Checkpoint 03
**Status:** Independent research and proposed architecture; not implementation authorization

## Executive assessment

The creator economy is compatible with CGS-ARCH-001 if commerce stays outside the companion runtime. CGS should own companion identity, governed experience and knowledge semantics, compatibility checks, and the safe path from a companion's intent to a game adapter/controller. A future **CompAInion Exchange** should own listings, discovery, licensing workflows, transactions, payouts, refunds, and marketplace disputes. A future creator/developer platform should own authoring, package validation workflows, and developer tooling. Shared blAIne services may provide identity federation, signing roots, artifact distribution, and commercial infrastructure if those services are independently established and their contracts are defined. PSMS and PCM retain their current boundaries.

The repository already has useful foundations: stable companion IDs, versioned profile/evidence records in SQLite schema v2, provenance and verification fields, a game-specific capability catalog with source and game-revision metadata, a deterministic FFXI resolver, a versioned local allowlisted control protocol, and offline advisory formation/replay. These are not knowledge marketplace, transfer, licensing, extension, or payment systems. The capability `Bundle` is a static catalog/template package, not a product package contract. Formation replay does not dispatch movement.

Recommended path: first establish a portable **knowledge claim/package contract** that preserves source lineage, applicability, validation status, and privacy scope; then composition and declared compatibility; then separate declarative formation/configuration packages from executable extensions; only after a reviewed extension security boundary should marketplace licensing, accounts, payments, and payouts be designed. Companion transfer and duplication require their own identity/continuity contracts. Payment infrastructure is late in the dependency chain. The Exchange must remain optional for local companion creation, development, and use.

All new commercial and package recommendations below await owner review. CGS-DATA-003 Checkpoint 03 is treated as the latest owner-directed governance model: personal data, shared experiences, AI-generated information, and collective knowledge are separate domains; human participation is not blanket ownership/veto over AI-generated experience; human personal-data portability is required; and commercial decisions remain under owner governance. No AI legal personhood or independently acquired legal ownership is implied.

## Commercial model refinement — CGS-CRG-001

The owner has since established that subscriptions sell platform functionality, configuration, governance and management options—not artificially different intelligence. The four cumulative tiers are Free, Foundation, Advanced and Complete. Earlier gaming-hour tier ideas are not approved and must not be used as the tier architecture.

All tiers must offer a genuinely usable starter-to-full companion path and fundamental creator-economy access. Free users can create, publish, list, license, sell and receive proceeds for eligible knowledge, formations, configurations and extensions, subject to the same privacy, provenance, security, licensing and seller requirements. Paid authoring tools may add convenience/depth but cannot gate basic creator participation. The platform's agreed marketplace percentage is a transaction-ledger matter, separate from subscription revenue; exact rates and accounting remain open.

Keep three clocks/ledgers separate: (1) subscription paid-through calendar time, which is not paused by inactivity; (2) feature entitlements resolved through a proposed central Capability Entitlement Registry; and (3) mandatory inference/computational allowances enforced through a proposed Cognitive Resource Orchestrator. Tier changes cannot delete or silently rewrite companion data or creator products. Resource exhaustion is not simulated fatigue and does not alter subscription expiry. Details and a proposed feature matrix are in [CGS-CRG-001](CGS-CRG-001-COGNITIVE-RESOURCE-GOVERNANCE.md); no tier, billing or metering capability is implemented.

## 1. Evidence and current implementation mapping

The table distinguishes code that exists from a future product concept. Paths refer to the CGS checkout at the documented branch/HEAD.

| Product/architecture concept | Existing CGS evidence | Reusable foundation | Gap / disposition |
|---|---|---|---|
| Persistent companion identity | [`compainion_config/model.py`](../compainion_config/model.py) defines game-neutral `CompanionIdentity` and editable `CompanionConfiguration`; [`compainion_config/persistence.py`](../compainion_config/persistence.py) stores profiles in SQLite schema v2 with revision checks. | Stable identity key, versioned profile, separate purpose/preferences/motivation/temporary-state fields. | No Public/Private identity mode, transfer, duplication, visibility enforcement, marketplace identity, or import. Keep commerce identities separate from companion IDs. |
| Experience and provenance | `ExperienceRecord` includes companion/event/session references, five provenance classes, verification status/provenance, timestamps, fixture status, and same-owner correction/supersession links. [`COMPANION-PERSISTENCE-PROOF.md`](COMPANION-PERSISTENCE-PROOF.md) states limits. | Evidence provenance, immutable record IDs, independent participant attribution, verification/evidence distinction. | No claim-level privacy labels, memory projection, collective knowledge extraction, license, or deletion-aware packaging. Current payload may hold data but does not implement a claim graph. |
| Capability knowledge | [`compainion_capabilities/model.py`](../compainion_capabilities/model.py) defines `Capability`, `GameCatalog`, `JobTemplate`, `Bundle`, and `Bundle.restore()`. Restore checks schema, game, revision, job, key consistency, and required catalog references. | Schema/game/revision compatibility pattern, source lists, uncertainty strings, typed capability requirement records. | Bundle is a static catalog plus job template. It is not a marketplace package, learned knowledge, runtime extension, license, or cross-game portable intelligence contract. |
| FFXI source and resolver | [`compainion_capabilities/ffxi/extract.py`](../compainion_capabilities/ffxi/extract.py) builds a WHM catalog from pinned local LandSandBoat sources and records source paths/revision scope. [`resolve.py`](../compainion_capabilities/ffxi/resolve.py) performs pure eligibility/runtime checks and keeps unknowns distinct. | Source lineage, game-specific version pinning, fail-closed unknown-state handling, separation of evidence from decision. | Catalog source provenance is not independent gameplay validation or a license. No supported FFXIV/WoW adapters are implied. Knowledge translation needs a target adapter and evidence. |
| Gameplay action boundary | [`compainion_control/protocol.py`](../compainion_control/protocol.py) validates protocol v2 and an explicit read/set/action allowlist. [`compainion_control/ffxi.py`](../compainion_control/ffxi.py) projects state and delegates typed operations to existing controls on the owner loop. | Narrow typed interface, bounded operations, state-dependent validation, structured outcome/evidence. | FFXI-specific local control boundary, not a generic extension API. Extensions must not add arbitrary operation names or call game sockets/controller internals. |
| Formation product | [`tools/formation.py`](../tools/formation.py) validates layouts/preferences and emits advisory `Request` values. [`tools/formation_replay.py`](../tools/formation_replay.py) simulates ownership/freshness/replay checks; comments explicitly state no movement adapter can issue movement. | Declarative layout vocabulary, version field, deterministic planner, synthetic replay and safety tests. | No published formation package schema, compatibility registry, marketplace, or live movement authority. Formation definitions can be safer declarative products; dynamic behavior belongs to a separately reviewed executable extension model. |
| Diagnostics and evidence | `EventJournal`, CureCapture, shadow replay, and capability diagnostics provide bounded operational evidence and offline analysis. | Correlation IDs, explicit observed/unknown states, replayable synthetic traces. | Operational logs are not autobiographical memory or automatically commercializable evidence. Evidence capture must be separately selected, privacy-filtered, and authorized. |
| Companion transfer/duplication | The persistence proof demonstrates save/load and independent records; CGS-DATA-003 defines owner direction for immutable visibility and continuity. | Stable IDs and provenance could support transfer manifests and copy lineage later. | No transfer, duplication, import, relationship portability, consent, rights, or split-history implementation. |
| Marketplace/creator accounts/payments | No marketplace, listing, payment, payout, licensing, or commerce code was found in the inspected CGS tree. | None beyond product/version/provenance concepts. | New external service and commercial operations are required. Do not implement in `CompanionStore` or controller. |
| Extension runtime/SDK | No extension runtime, sandbox, permission broker, creator SDK, or signed executable package path was found. | Capability registry, strict protocol, deterministic controller and existing offline tests are useful constraints. | Entirely new high-risk subsystem, separately deployable and optional. Must precede executable marketplace distribution. |

### External ecosystem evidence and limits

Two local PSMS checkouts were read-only inspected and are not the same repository state: `blainesmith.33@gmail.com_repositories/private_server_management_system` is `main` at `c93de5b`; `blaineaidotme@gmail.com_repositories/psms-private_server_management_system` is `feature/ffxi-dual-benchmark` at `ed08e60`. PSMS README describes a game-independent private-server management hub; its provisional architecture explicitly says its architecture is proposed and not selected. `docs/integrations/PSMS-EXOSWOW-BOUNDARY.md` proposes immutable release/compatibility manifests and bounded lifecycle operations, but says no implemented API is implied. Neither checkout is modified here. No PSMS service should own CGS companion identity, memory, marketplace listings, or creator payouts.

The current CGS checkout documents PCM as a separate developer continuity tool. No shared blAIne identity, marketplace, payment, signing, or package-registry service was evidenced in the inspected CGS/PSMS files. Shared blAIne infrastructure below is therefore a possible future placement, not an existing service claim. The two PSMS checkout identities/branches should be reconciled by their owners before relying on one as canonical integration evidence.

## 2. Product and service placement

```mermaid
flowchart LR
    Creator[Creator Workbench / SDK<br/>future developer platform] -->|publish candidate| Registry[Signed artifact registry<br/>future blAIne shared service]
    Exchange[CompAInion Exchange<br/>catalog, license, transaction] --> Registry
    Exchange -->|entitlement / authorized package reference| Client[Optional CGS package client]
    Registry -->|hash-pinned package| Client
    Client --> Gate[CGS local validation and policy gate]
    Gate --> Knowledge[Companion knowledge context<br/>identity stays in CGS]
    Gate --> ExtHost[Optional extension sandbox]
    ExtHost --> Intent[Typed proposal / result]
    Intent --> Capability[Capability resolver and governance checks]
    Capability --> Adapter[Game-specific adapter]
    Adapter --> Controller[Existing deterministic controller]
    Controller --> World[Game environment]
    PSMS[Optional PSMS environment operations] -. server metadata only .-> Adapter
    PCM[PCM developer continuity] -. no runtime connection .-> Creator
```

Arrows are proposed boundaries, not existing APIs. A companion can be created, learn from locally authorized experiences, and operate without the Exchange. Exchange access is needed only for marketplace services or acquiring hosted listings; signed packages may be imported locally if owner policy permits. Payment or network failure must not disable locally held companions or their installed, still-valid packages.

| Placement | Responsibilities | Deliberately out of scope |
|---|---|---|
| **CGS core** | Companion identity/visibility, governed experience and knowledge claims, provenance, privacy decisions, compatibility evaluation, local package installation state, extension permissions, result evidence, and deterministic handoff to adapters/controllers. | Storefront, payment processing, payout, seller accounts, market-wide review/dispute operations. |
| **CompAInion Exchange (future service)** | Product catalog/listings, discovery, offers, license/entitlement records, transaction state, creator payouts, platform fee ledger, refunds, marketplace fraud/disputes, withdrawals, and consumer-facing commerce records. | Companion runtime, game control, cognition, personal memory, server lifecycle. |
| **Creator/developer platform (future)** | Package authoring and validation tools, SDK/docs, test fixtures/replay harnesses, submission/review workflow, compatibility reports, signing/publishing request. May share Exchange account identity but is a distinct workflow. | Direct access to user companion stores or unrestricted production game action. |
| **blAIne shared infrastructure (future, if justified)** | Possible federation, publisher identity, signing roots, content-addressed artifact storage/CDN, entitlement verification, payment/payout provider integration, abuse/security signals. | Owning CGS identity semantics, granting gameplay capabilities, or making all projects require one cloud service. No such common service is evidenced today. |
| **PSMS** | Optional management of supported private game-server environments, processes, deployments, health, and infrastructure credentials. A later narrow descriptor may identify a permitted endpoint and environment/build. | Companion identity, creator commerce, knowledge, AI decisions, extension sandbox authority. No direct database sharing. |
| **PCM** | Codex transcript continuity for engineering. | Runtime companion identity/memory, Exchange dependency, package provenance of shipped product. |

## 3. Transference: three distinct operations

### 3.1 Individual companion transfer

Transfer moves the existing identity under an authorized change of creator or operating environment. It preserves the stable companion ID, immutable creation-time Public/Private visibility, provenance, personality development, eligible memory/knowledge, and appropriate continuity. Relationship records remain directional and are included only under the approved relationship/privacy/transfer scope. Transfer is not a license to republish every experience or all embedded knowledge.

Recommended model: a signed/verified transfer manifest references the identity and versioned record set, source/destination, authorization, included/excluded categories, privacy-filtering results, compatibility requirements, and lineage. Destination stages and validates it before activation; identity collisions and mismatched immutable visibility fail closed. A transfer does not reset identity. D03 fresh-context settings affect active retrieval, not transfer/deletion. Cross-installation authority, visibility-correction exceptions, revocation, consent of all relevant parties, and dispute handling remain owner decisions.

### 3.2 Authorized companion duplication

Duplication creates a **new identity**. It must not silently claim to be the source companion. The new identity links to a documented source snapshot/lineage and the exact package/license authorization. It may inherit only the approved set of configuration and eligible histories. Subsequent experiences and relationships are independently owned by the new identity; original and copy diverge.

Do not assume every relationship, private conversation, embodiment, credential, or memory can be copied. The duplication operation needs an explicit source snapshot, allowed categories, restrictions, consent/authorization, new identity ID, lineage references, compatibility, and whether copied knowledge remains licensed or revocable. Original identity and history remain unaffected. Whether duplication is a fork, time-bounded instance, or reusable template is an owner decision; the recommended default is a new, separately governed identity with no implicit access to future source updates.

### 3.3 Knowledge-only transfer

Knowledge acquisition copies/imports selected knowledge claims or a versioned package without identity, personality, creator relationship, autobiographical history, or the source companion's relationship records. It preserves source attribution and restrictions through references or privacy-filtered provenance. The recipient can use the knowledge only within its license/permission and applicable game/version context.

Knowledge extraction must distinguish an experience record from derived claims and from demonstrated capability. A package may recommend a healing strategy; it does not make the recipient a healer, unlock an ability, prove an adapter, or authorize execution. Private source evidence may remain undisclosed while a safe, independently supported tactic is shared under D01/D03. If the tactic cannot be separated from protected personal information, withhold it pending review.

Cross-game portability should separate game-independent principles from game-specific instructions. A translation requires an explicit target-game adapter and compatibility/evidence record; no FFXI, WoW, or other game's mechanic is presumed equivalent.

## 4. Modular knowledge products and package contract

### 4.1 Product types are different security types

| Product kind | Examples | Execution risk | Proposed treatment |
|---|---|---:|---|
| **Knowledge package** | Boss phases, healing strategy, quest dependencies, crafting recipe, economy pattern, cooperative principle. | Low executable risk; high misinformation/privacy risk. | Declarative claims, applicability predicates, evidence/provenance, uncertainty, dependencies, validation history, privacy/licensing scope. Never grants capability or runs code. |
| **Configuration package** | Personality/configuration presets, policy defaults, feature set. | Can alter companion behavior or permissions if mishandled. | Typed values with strict schema and diff/preview; cannot alter identity visibility, governance ceilings, credentials, or consent. Reversible installation. |
| **Formation definition** | Slots, role positioning, spacing, constraints, replay fixtures. | Declarative definition can influence movement intent; unsafe if it bypasses controller gates. | Versioned typed layout consumed by an approved planner. No arbitrary code. Validate geometry, roster assumptions, freshness and safety. Formation exchange is a category, not a separate authority. |
| **Executable extension** | Encounter decision module, quest route calculation, advanced formation logic. | High: code can exploit runtime or manipulate actions/data. | Separate signed executable artifact, sandbox, explicit permission grants, resource limits, typed IPC, review/revocation. Never treat as knowledge. |
| **Companion transfer/duplication package** | Authorized identity transition or copy. | High privacy and identity impact. | Separate lifecycle operation and authorization manifest; not a generic knowledge file or marketplace download. |
| **Experience collection** | Selected provenance-backed histories. | High privacy, attribution, and governance impact. | Do not make raw shared history the default sellable product. Package only scoped records approved by policy; preserve personal/AI domain distinctions and source limitations. |

### 4.2 Proposed immutable product release manifest

An eventual package release should identify at least:

- globally unique package ID, product kind, semantic release/version, digest, schema, creator/publisher, and signing/provenance chain;
- target game(s), server/emulator or client builds, adapter/runtime compatibility, regions/rulesets where applicable, and explicit unknowns;
- prerequisites and dependency IDs/ranges with a lockable resolved set, conflicts, replacement/supersession, and rollback/withdrawal status;
- knowledge claims or typed definitions, each with provenance references, source/author attribution policy, confidence, evidence class, verification status, sample context, observation time, and known limitations;
- privacy/handling classification, permitted audience/purpose/channel, export/distribution restrictions, and privacy review state;
- license/entitlement reference separate from technical package content;
- validation evidence (synthetic replay, offline tests, controlled results, live outcomes), exact tested revision/build, and no stronger claim than the evidence supports;
- for executables only: requested capabilities, data scopes, resource limits, entry points, dependency SBOM/lock, sandbox/runtime ABI, test results, signature, and revocation policy.

The manifest should be canonical and signed for integrity. A signature proves the signer/bytes under a trust key; it does not prove truth, safety, privacy permission, or commercial rights. Knowledge package and executable signatures use distinct review and trust levels.

### 4.3 Knowledge claim lifecycle

Keep these stages separate:

1. **Experience:** a companion-attributed record of participation/observation/report/inference with source provenance.
2. **Knowledge claim:** a derived statement, tactic, dependency, or model with support links and applicability constraints.
3. **Validation result:** evidence from a stated test/run/build, classified as synthetic, observed, corroborated, verified, disputed, or unknown under an approved vocabulary.
4. **Demonstrated capability:** a target game's capability registry plus the specific character's progression/runtime state and execution evidence. A purchased claim does not advance this state.

Release versions should be immutable. Updates publish a new release and link `supersedes`/`compatible-with`/`conflicts-with`; they must not silently rewrite consumer history. Stale game versions can be marked incompatible or deprecated; critical safety/privacy revocation must be distributed through a revocation channel. Offline installs need a bounded policy for stale revocation information. Owners must decide whether delisted artifacts remain available to existing licensees and how refund/update obligations work.

Confidence should not be represented by one seller-controlled star score. Preserve evidence type, trial count/coverage, version, failures, source independence, and uncertainty. Reviews measure user opinion; they do not convert inference to verified fact.

## 5. Expertise composition

Treat an acquired knowledge package as an **expertise source** attached to the companion's available knowledge, not as a personality replacement, capability grant, or silent merge into autobiographical memory. The companion keeps its own identity, personality, motivation, relationships, and independent experiences.

Composition should:

- retain each claim's publisher, source lineage, version, license, privacy scope, evidence status, and applicable game/build;
- resolve applicability first (game, version, role, party/state prerequisites); unknown applicability means do not recommend it as fact;
- identify duplicate and contradictory claims while preserving each contributor's version and supporting evidence;
- present competing strategies as alternatives with conditions/evidence rather than flattening them into a single falsely authoritative answer;
- allow a companion to combine a veteran healer package, raid-leader encounter knowledge, route optimization, and crafting expertise without combining the source companions' identities or relationships;
- record a recipient companion's later observations separately. Its successful or failed use creates new attributed experience/evidence; it does not rewrite a package's source or automatically change confidence for all consumers;
- update or withdraw each dependency independently; a package that depends on incompatible versions must fail compatibility review or expose the conflict.

The CGS resolver/controller remains the execution eligibility authority. Any strategy that proposes an operation must pass the recipient's actual character capability, progression, permissions, state freshness, adapter, and deterministic controller checks.

## 6. CompAInion Extensions architecture

### 6.1 Boundary and execution flow

Extensions are optional game-specific or cross-game modules. They should execute out-of-process in a restricted host and communicate only through versioned, typed intent/observation interfaces. The path is:

`extension proposal → schema and permission validation → applicable capability resolver → autonomy/governance evaluation → existing game adapter/controller → observed result`

No extension may write directly to the identity database, access arbitrary memory, issue raw network/packet commands, read credentials, alter policy, add operations to the protocol allowlist by itself, or bypass the deterministic controller. Results must distinguish proposed, accepted, sent, confirmed, failed, and unknown; only the game adapter/controller can establish execution evidence.

### 6.2 Security and package controls (proposed requirements)

- **Sandbox:** use a process boundary with OS-enforced filesystem/network/CPU/memory/time limits. WASM could be evaluated as one option, not assumed sufficient or selected. Restrict syscalls and disable network by default.
- **Capability-based API:** grant per-extension, per-companion, per-game, per-session, least-privilege access. Expose sanitized observations and explicitly scoped data; never issue general database or filesystem access.
- **No secrets:** credentials are opaque broker references for explicitly approved operations, never readable by extension code. No payment/account tokens in runtime context.
- **Permissions:** user/owner authorization is separate from technical capability. Install and each elevated data/action scope require previewable consent; revoke immediately and fail closed if authorization cannot be checked.
- **Supply chain:** immutable version/digest, publisher provenance/signature, dependency lock/SBOM, reproducible build where possible, static/dynamic review, malicious-input tests, security review and compatibility evidence.
- **Resources:** enforce CPU, memory, wall-clock, output-size, storage and invocation budgets; quotas per companion/session and aggregate. Shed or disable noncritical extensions rather than destabilizing the controller.
- **Controller protection:** extension outputs are suggestions/intents. Use existing allowlists and controller state checks. A signed extension is not inherently safe or entitled to execute.
- **Revocation/rollback:** maintain signed revocation/status metadata; support disable, rollback to known compatible release, and preserve evidence explaining removal. Offline revoke behavior needs a maximum staleness policy.
- **Privacy:** extension data scopes exclude private personal information and unrelated companions by default. Every response is claim-filtered. Audit access with minimization; do not log raw personal content unnecessarily.
- **Governance:** marketplace/creator review cannot replace runtime permission checks. Disputes or revoked authorization block use even if previously purchased.

### 6.3 Developer workflow

A future creator workbench can offer a local SDK, simulated game/party fixtures, compatibility tests, privacy/provenance linting, resource tests, signing workflow, and staged submissions. It should not require the Exchange to write or test a local extension. Publication submits a pinned artifact for review. Extension authoring does not require modifying CGS core, but interfaces and safety gates are CGS-governed contracts.

## 7. Marketplace and creator economy

### 7.1 Service responsibilities

A future Exchange should be a commerce/catalog service, not an AI runtime. It holds publisher/customer accounts, listings, product-version pointers, offers, entitlements, transaction records, platform fee calculations, creator payable balances, payment-provider references, refunds, chargebacks, marketplace review/dispute state, and listing withdrawals. It should not hold unfiltered companion memories or private identity databases.

The local CGS client verifies artifact digest/signature, compatibility, privacy/license scope, revocation state, and required entitlement before staging. A listing is not an install authorization. An entitlement does not grant a capability. The Exchange cannot command a companion or game controller.

Possible storefront views—CompAInion Exchange, Knowledge Exchange, Extension Exchange, Formation Exchange, and Experience Collections—should initially be categories/filters over a shared catalog, with distinct policy/security review by product kind. Separate storefronts/services are justified only by demonstrated independent governance or operational requirements.

### 7.2 Commercial models and accounting

Possible offers include one-time license, subscription, time/seat scoped access, usage-based access, bundles, maintenance/update plan, and approved companion transfer/duplication. Each needs a clear grant scope, duration, updates, refund/revocation rules, compatibility representation, and whether a license is personal, household, server, or organization scoped.

The platform percentage is a product direction only. No rate or commercial term is selected. At minimum distinguish:

`gross customer charge → refunds/chargebacks/taxes/payment processing → platform fee → creator payable → payout/withholding/adjustment`

Accounting policy must state whether fees apply to gross or net, how tax/payment costs are handled, payout timing/minimums, negative balances, refunds after payout, currency conversion, fraud reserves, and creator disputes. Those require business, accounting, jurisdictional, and owner decisions—not a CGS data schema guess.

Potential value propositions include gamers monetizing verified encounter experience, formation specialists selling validated layouts, healers offering expertise or a safe extension, speedrunners packaging quest routes, and creators offering authorized companion copies. Multi-creator bundles need revenue splits and dependency/license compatibility. This can broaden participation, but commercial success depends on enough supply, reliable validation, strong search, trustworthy attribution, fair terms, compatible games, and clear consumer recourse. It is not guaranteed by network effects alone.

### 7.3 Reviews and quality signals

Separate seller reputation, customer satisfaction, compatibility, security review, and technical validation. Ratings cannot certify game truth. Reviews need anti-brigading, verified purchase/usage labels, moderation/appeals, and a way to report stale/unsafe releases. High sales rank must not override compatibility or privacy gates.

## 8. Governance, privacy, and commercialization

Apply CGS-DATA-003 Checkpoint 03:

- Human personal information, shared event records, AI-generated observations/decisions/interpretations, and collective intelligence are separately classified. Human personal-data export is distinct from companion or knowledge export.
- Participation is not blanket ownership/veto of AI-generated experiences or conclusions. A privacy restriction can remove a name/detail without suppressing independently supported AI knowledge.
- A package must retain provenance, source-version and verification/inference status. Knowledge can be commercially considered under owner governance, but not every experience is automatically eligible.
- Public companion identity mode and directory opt-in are separate from product listing. Public visibility does not publish a companion's memories. Private companions may contribute eligible AI knowledge without public exposure of their identity or private personal information.
- Commercial authorization belongs to owner governance. The companion does not independently approve a sale or license and is not assigned legal personhood here.
- Applicable privacy, contracts, copyright/database rights, game publisher terms, third-party data rights, consumer law, tax/payment rules, and jurisdictional requirements need qualified review. No architecture document resolves them.

Knowledge extraction should store separate claims for the tactic, observed outcome, personal details, and source attribution. Packaging may preserve private provenance references without exporting source text. Before publication, a privacy/rights gate assesses whether the packaged content or its dependencies reveal protected information directly or by likely inference. A “generalized” package is not automatically safe or legally clear. Keep a trace from product claim back to source evidence under restricted access so corrections and disputes can be followed.

Withdrawal can stop new purchases/distribution and mark a release revoked. Existing installations, offline copies, licensed customer use, and derived packages need policy. Corrections should publish a new release and identify downstream dependents; privacy claims may require temporary restrictions and revalidation. The platform cannot promise universal deletion of independent copies.

## 9. Service interfaces and operating modes

These are proposed boundaries only; no interface is implemented.

### Creator platform ↔ Exchange

Publish request contains authenticated publisher, signed immutable artifact, manifest, validation bundle, license proposal, privacy/rights declarations, and dependency pins. Exchange returns a review state and listing/version IDs. It does not rewrite the artifact or infer rights from upload.

### Exchange ↔ artifact registry

Catalog records point to content-addressed immutable artifacts and signed manifests. Registry supplies bytes and revocation/status metadata; Exchange supplies catalog, entitlement, and transaction authority. Downloading bytes alone grants no license.

### Exchange ↔ CGS client

CGS requests a specific package/version for an identified local companion or environment, subject to local consent/policy. Exchange returns an entitlement/reference and signed package metadata; CGS locally validates package, mode/privacy constraints, compatibility, and revocation. Use short-lived scoped tokens if remote authorization is selected; never pass payment secrets to companion runtime.

### CGS ↔ game adapters / PSMS

CGS should retain its local adapter/controller boundary. A future versioned environment descriptor from PSMS may state game/build, realm/instance, endpoint reference, availability, and supported environment operations. PSMS does not supply companion identity or authorize AI action. No direct DB coupling or broker is needed absent a concrete event-delivery requirement. CGS operates without PSMS; PSMS operates without CGS.

### Offline and portability

Local companion identity, memory, existing valid packages, and offline authoring should not depend on Exchange availability. Marketplace checkout, listing discovery, account verification, and payouts generally require network services; cached offline entitlement behavior and revocation freshness remain owner decisions. Package formats should be portable without the Exchange where license permits. Avoid vendor-specific IDs as the sole package or provenance identity.

## 10. Architectural risks and proposed controls

| Risk | Proposed control | Remaining decision |
|---|---|---|
| Malicious executable extension | Isolated sandbox, no default network/filesystem, typed least-privilege capabilities, resource quotas, signing/review, revoke/rollback. | Runtime/sandbox technology, acceptable risk, review obligations, offline revocation window. |
| Malicious/misleading knowledge | Immutable provenance, evidence classes, compatibility, uncertainty, user reports, validation independent of seller rating. | Evidence bar for “verified”, reviewer model, liability and correction SLA. |
| Stale mechanics | Game/build applicability and release supersession, expiry/review metadata, incompatible state blocks recommendation. | Update cadence, unsupported private-server divergences, continued-use policy. |
| Conflicting expertise | Preserve competing claims, context preconditions and evidence; surface alternatives. | When/if a resolver may select one, and whose policy defines tie-breakers. |
| Forged provenance or duplication | Signed publisher chain, source references, authorization records, immutable IDs, audit/duplicate detection. | Trust anchors and identity/copy approval process. |
| Privacy leakage in derivative knowledge | Claim-level labels, dependency tracking, extraction review, no paraphrase escape, revoke affected derivatives. | Safe-inference threshold, dispute adjudicator, third-party permissions. |
| Fraud and review manipulation | Verified transaction/use labels, rate limits, anomaly review, refunds and appeal path. | KYC, moderation, escrow/reserve, jurisdictional operation. |
| Licensing conflicts | Versioned machine-readable license reference, dependency/license compatibility review, explicit scope. | License templates, sublicensing, commercial rights, revocation effect. |
| Capability confused with knowledge | Resolver/controller checks actual game/job/progression/runtime state; knowledge purchase never mutates capability. | How extensions can make new capability available while preserving evidence/safety. |
| Vendor lock-in/centralization | Portable signed packages, independent local operation, exportable creator records, multiple registries where feasible. | Open format commitments, service continuity, escrow and marketplace migration. |
| CGS-commerce coupling | Local CGS operates independently; Exchange owns transaction state only; narrow package/entitlement contracts. | Availability and cache policy, shared identity provider decision. |
| Resource abuse | Package limits and runtime quotas; benchmark on target consumer hardware; stop extension safely. | Per-extension budgets, hardware baseline, aggregate scheduler policy. |

## 11. Recommended dependency-aware roadmap

This is a proposal, not authorization. It preserves current FFXI/controller/formation work in parallel.

| Phase | Objective | Reuse | Gate / acceptance evidence |
|---|---|---|---|
| **0. Governance and vocabulary** | Resolve or explicitly scope D03 information domains, public/private rules, commercialization authority, claim provenance, and applicable owner decisions. | CGS-DATA-003, CGS-DATA-002 scenarios. | Owner-approved contract distinguishes personal data, shared event, AI knowledge, collective intelligence, authority, privacy, and evidence. |
| **1. Knowledge claim contract** | Separate experience, claim, validation result, and demonstrated capability; define package identity/version and dependency lineage. | Experience provenance schema, `Capability`, `Bundle`, pinned FFXI source metadata. | Offline synthetic contract verifies provenance, confidence, game/build scope, privacy propagation, immutable versions, and no capability grant from purchase. |
| **2. Privacy-safe knowledge packaging** | Specify selection, source attribution, redaction/reconstruction, human personal-data export separation, corrections and withdrawal. | D03 claim-level model and dependency rules. | Synthetic mixed-event tests preserve AI observations/independent knowledge while protecting personal claims and tracing evidence. |
| **3. Knowledge-only portability and composition** | Design signed declarative package and local import/quarantine; compose independent expertise without identity merge. | Capability Bundle schema checks and correction/provenance patterns. | Synthetic incompatible/contradictory/stale/duplicate claims remain attributed; offline import does not need Exchange. |
| **4. Declarative product types** | Define configuration and formation package schemas separately from knowledge; validate layouts against offline planner/replay. | `tools/formation.py`, `formation_replay.py`, config model. | Schema/version, safety constraints, replay evidence, no movement dispatch or arbitrary code. |
| **5. Adapter/extension interface** | Define typed observations, proposals, results, permissions, capabilities, and compatibility independent of FFXI semantics. | Protocol-v2 allowlist and FFXI adapter as examples, not a generic implementation. | Contract proves adapters/controllers retain authority; unknown, stale, unauthorized outputs block. |
| **6. Extension sandbox prototype** | Only after interface approval, test process/WASM/OS isolation options and least privilege. | Existing deterministic state checks and isolated test harnesses. | Threat model, penetration/fault/resource tests, no identity/credential access, bounded CPU/RAM/time, complete revoke/rollback path. |
| **7. Package trust and validation service** | Establish publisher verification, signing, artifact registry, review, dependency/SBOM, revocation, compatibility and evidence workflow. | Static catalog provenance and package digest patterns. | Supply-chain threat model; tampered/stale/revoked packages reject; test/live evidence labels remain accurate. |
| **8. Companion transfer/duplication contract** | Define transfer vs copy, identity lineage, history/relationship scope, visibility, consent, license and revocation. | Stable identity/provenance, D03. | Synthetic independent histories, immutable mode, authorized copy lineage, no silent identity substitution. |
| **9. Commercial/legal authorization** | Define license scopes, experience/knowledge commercialization, consumer rights, fees, refunds, creator shares and disputes. | Owner governance and product categories. | Owner-approved business/legal policies; separate gross, fees, taxes, refund, payout accounting. |
| **10. Exchange MVP** | Implement service only after prior gates: listings, version catalog, entitlement, transactions, payout and moderation. | Future shared blAIne identity/artifact services if established. | Security, privacy, ledger, reconciliation, outage, refund, dispute and portability tests; no effect on local CGS availability. |

**Parallel preservation:** continue deterministic FFXI controller/capability validation, Trust research, formation planner/replay, diagnostics, and Fields of Valor work within their existing boundaries. Marketplace work must not delay or rewrite them. Current formation remains advisory; no live movement authority is implied.

## 12. Unresolved owner decisions

1. Which blAIne entity operates the Exchange and creator/developer platform, and are these one service or separate products?
2. Is a shared blAIne account/identity service already planned, and what are its trust, recovery, privacy, portability, and offline guarantees?
3. How are Public/Private companion visibility, directory opt-in, and product listing represented in transfer, duplication, exports, and package-derived knowledge?
4. Who may authorize companion transfers/copies, which records and relationships may be included, and how are creator/participant consent and revocation handled?
5. Which knowledge claims may be extracted, licensed, sold, sublicensed, bundled, or reused, and what provenance/validation and privacy review is required?
6. What human personal-data export rights and mixed-record extraction rules apply? How should rights and governance vary by jurisdiction?
7. What knowledge package formats, compatibility rules, verification vocabulary, confidence semantics, and cross-game translation responsibility are acceptable?
8. How should expertise conflicts be presented/resolved, and may a companion choose between packages under its personality/governance without obscuring disagreement?
9. What extension runtime/sandbox, supported languages, permission scopes, hardware/resource budgets, and security review depth are acceptable?
10. How long may an offline extension/package run without refreshed revocation or entitlement state?
11. What commercial models, platform percentage, creator split, fees, refund/chargeback/tax accounting, payout timing, currencies, and dispute obligations are intended? No percentages are selected here.
12. What happens to buyer access and creator revenue when a package is withdrawn, corrected, superseded, or found to violate privacy/security/license requirements?
13. Does the Exchange need public cloud hosting, or should a self-hosted/local catalog be supported? Which functions require network access?
14. What game publisher, private-server, data/database, user-content, and third-party licensing restrictions apply to each package category?
15. What signature authority, publisher identity, transfer lineage, and registry continuity controls prevent forged or unauthorized companion copies?

## 13. Scope and claims

This review is based on the CGS repository at the documented branch/HEAD, the two locally inspected PSMS checkouts, and their available architecture/boundary documents. The inspected state had existing modifications/untracked work; none was changed by the inspection. No marketplace, extension runtime, transfer service, knowledge packaging, shared blAIne account, signing, or payment capability was found in the reviewed CGS sources. Broader blAIne services outside the inspected files may exist and were not assumed absent.

No tests were run because this task is documentation-only. No runtime capability is claimed. This architecture does not select a payment processor, percentage, commercial contract, legal position, sandbox technology, or production service topology.
