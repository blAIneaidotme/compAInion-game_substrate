# CGS-KNOW-001 — Knowledge Claim and Package Architecture

**Date:** December 22, 2026
**Repository baseline inspected:** `integration/cgs-unified` at `e952208c51feb8f343a84324306d7076231ec066`
**Architecture baseline:** [CGS-ARCH-001 v1.1](CGS-ARCH-001.md)
**Lifecycle baseline:** [CGS-DATA-001 v0.3](COMPANION-DATA-LIFECYCLE-POLICY.md)
**Governance reference:** [CGS-DATA-003 Checkpoint 03](CGS-DATA-003-DECISION-REGISTER.md) and [D03 contract](CGS-DATA-003-D03-PRIVACY-DISCLOSURE-CONTRACT.md)
**Status:** Proposed knowledge architecture for owner review; not implementation authorization

## December 30 interface update

The [Game Knowledge Substrate proposal](command-center-governance.md) carries these claim and provenance boundaries into disabled Knowledge entries for the party and each companion. Profile selection, source access, retrieval and persistent acquisition have no runtime implementation. No ingestion or retrieval work is authorized.

## Executive assessment

CGS needs a knowledge layer separate from both participant experience records and executable game capabilities. The existing persistence proof can preserve attributed experiences, and the existing capability catalog can describe game-specific actions and requirements. Neither structure currently represents a claim derived from one or more sources, a strategy assembled from claims, validation history, expertise evidence, or an independently portable knowledge product.

The recommended architecture is a small, provenance-first model with immutable revisions and explicit relationships. A companion can acquire claims and strategies without acquiring another companion's identity, personality, relationships, or autobiography. Acquisition adds an attributed knowledge source to that companion's available knowledge; it does not rewrite the companion's own experience history. Conflicting claims remain visible with applicability and evidence, rather than being silently merged into one answer.

Knowledge packages should be portable artifacts that CGS can verify and use locally without a marketplace. A future Exchange may provide a listing, license, entitlement, and distribution route, but it must not define knowledge semantics or authorize game actions. CGS validates the package and local use policy; capability resolution and deterministic game controllers continue to decide what can actually be attempted and whether an operation is authorized.

This design follows the latest owner-directed D03 model: human personal information, shared experience, AI-generated information, and collective intelligence remain separate domains; privacy filters personal information without blanket suppression of independently generated AI knowledge; the owner governs commercial authorization. D03 still has unresolved details. This document preserves those open questions and does not constitute final D03 approval.

## 1. Status and evidence conventions

- **Implemented:** present in the inspected source tree.
- **Verified:** covered by tests or a recorded validation artifact at the inspected revision. Verification is limited to that evidence.
- **Owner-established direction:** explicitly stated by the owner in the cited architecture/governance material.
- **Proposed:** this document's architecture recommendation; it awaits review.
- **Unresolved:** requires an owner choice or later domain/legal review.

This is a documentation investigation. No knowledge architecture described below is implemented by this document. No tests were run for this review.

## 2. Existing implementation mapping

| Area | Actual implementation and evidence | Reusable pattern | Missing for knowledge architecture |
|---|---|---|---|
| Companion identity/configuration | `compainion_config/model.py` defines game-neutral `CompanionIdentity` and editable `CompanionConfiguration`. `compainion_config/persistence.py` stores `CompanionProfile` with purpose, preferences, current motivation, and temporary state. | Stable companion ID; separate identity/configuration and record revision. | No knowledge ownership/acquisition state, creator transfer, or package entitlement. Do not store imported knowledge as personality/configuration. |
| Experience/provenance | `ExperienceRecord` in `compainion_config/persistence.py` is independently owned by a companion and includes event/session reference, provenance class, evidence class, timestamps, verification status/provenance, and supersession linkage. SQLite schema is v2. | Stable record references, provenance classes, verification evidence, immutable correction/supersession history. | No atomic claims, claim-to-source edges, claim-level privacy, claim conflict model, or package distribution state. Experience payload is not a claim graph. |
| Persistence and integrity | `CompanionStore` provides local SQLite persistence and integrity checks; `tests/configuration/test_persistence.py` exercises the persistence proof. `tests/contracts/` contains a synthetic lifecycle model separate from production storage. | Local-first persistence, schema/version checks, isolated tests, evidence ownership. | No lifecycle API, backup/export, knowledge store, package import, or deletion propagation. Synthetic lifecycle tests do not implement production behavior. |
| Capability catalog | `compainion_capabilities/model.py` defines `Capability`, `GameCatalog`, `JobTemplate`, and `Bundle`. `Bundle.restore()` checks schema, game, revision, job, key consistency, and required catalog references. | Compatibility validation and typed requirements. | `Bundle` is a static catalog/template structure, not a knowledge package, strategy, license, or acquired expertise. Avoid duplicating capability facts in a new knowledge schema. |
| FFXI evidence/resolution | `compainion_capabilities/ffxi/extract.py` maps pinned local LandSandBoat source data with provenance; `resolve.py` deterministically checks declared requirements against supplied state and leaves unknowns explicit. | Source-scoped game facts, explicit uncertainty, deterministic eligibility. | No general claim validation, independent runtime authorization, or second-game adapter. FFXI semantics must remain in FFXI modules. |
| Control | `compainion_control/protocol.py` defines a bounded versioned local protocol; `compainion_control/ffxi.py` projects state and delegates typed operations to the controller owner loop. | Typed boundary and deterministic execution ownership. | No knowledge-driven dispatch path or extension API. Knowledge output must not bypass this boundary. |
| Formation | `tools/formation.py` creates advisory layout requests; `tools/formation_replay.py` performs offline ownership/freshness/replay checks and cannot dispatch movement. Existing formation tests cover synthetic behavior. | Declarative structures, replayable evidence, explicit advisory boundary. | No portable formation package contract or live movement proof. A formation recommendation is not a capability grant. |
| Commercial services | The commercial architecture review found no CGS marketplace, licensing, account entitlement, signing, or payment implementation in the inspected tree. | None that should be treated as an existing service. | Exchange and package registry are future optional services, not prerequisites for local CGS operation. |

### Reconciliation consequences

1. Keep `ExperienceRecord` as attributable experience/evidence. Add future claims and source relationships as a separate logical layer; do not reinterpret existing payloads as curated knowledge.
2. Reuse capability identifiers and compatibility vocabulary when a claim references an action. The capability catalog remains the source for what a game/character can technically expose.
3. Reuse provenance, revision, schema, and deterministic validation patterns, but do not clone the entire `Bundle` structure for knowledge products.
4. Keep the controller authoritative. A strategy can describe a desired approach; it cannot authorize or execute an action.
5. Existing SQLite is sufficient for an initial local model with normalized claim, evidence, and dependency tables. No graph database or separate service is justified by current evidence. A portable package can be a serialized snapshot; it need not dictate the runtime database schema.

## 3. Proposed knowledge hierarchy

```text
Observation / source evidence
          │ supports, contradicts, or contextualizes
          ▼
Participant experience ── supports/contradicts ──► Knowledge claim
                                                      │ prerequisite / evidence
                                                      ▼
                                                  Strategy
                                                      │ validated by
                                                      ▼
                                              Validation records

Knowledge claims + strategies + validation + applicability
                          │ selected into
                          ▼
                  Knowledge package

Knowledge and demonstrated outcomes ── evidence for ──► Expertise assessment

Capability catalog + current character/game state + permission
                          │ independently resolved by
                          ▼
                  Execution eligibility
```

### 3.1 Observation

An observation is a recorded statement about an event or state, with source and capture context. It may be a direct sensor/source observation, a participant report, or a synthetic fixture. Observation records describe evidence; they do not by themselves assert a general lesson. Existing operational diagnostics and `ExperienceRecord` evidence may be referenced, but raw telemetry is not automatically an autobiographical experience or marketable knowledge.

### 3.2 Experience

An experience is a participant-attributed account that a specific companion participated in, observed, was told about, or inferred an event. Existing `ExperienceRecord` is the nearest implementation. Experiences keep source and participant ownership distinct even when several companions refer to one shared event. Importing a package never adds an experience saying that the acquiring companion personally performed the source activity.

### 3.3 Knowledge claim

A claim is a versioned assertion that can be supported, contradicted, scoped, corrected, and composed. Examples: “interrupting cast X during phase Y reduces party damage” or “route B avoids the locked gate if item Q is already owned.” A claim may be factual, conditional, procedural, or probabilistic. Its provenance and validation are explicit; storing or repeating it does not make it verified.

### 3.4 Strategy

A strategy is an objective-scoped, declarative plan or decision pattern built from claims. It states preconditions, ordered or conditional steps, alternatives, expected outcomes, and known failure/recovery paths. It is not executable code. A strategy may refer to one or more actual capabilities, formation definitions, or separately installed extensions, but the reference does not install or authorize them.

### 3.5 Validation

Validation is an append-only record of evidence that supports, weakens, or disputes a claim or strategy under stated conditions. It has its own provenance, verifier/assessment method, game/server version, sample size, and outcome. “Verified” is not a permanent truth label: later evidence may supersede or contradict a validation. Confidence is an uncertainty estimate; validation status describes the evidence process. They are not substitutes for each other.

### 3.6 Capability

A capability describes a technical action or affordance in a game and its prerequisites. Execution eligibility additionally depends on current character progression, equipment/resources, runtime state, freshness, permissions, and controller support. A claim can describe how to use a capability without proving the companion has it. A purchased package cannot create a job ability, permission, adapter, or controller implementation.

### 3.7 Expertise

Expertise is an assessment assembled from attributed knowledge and performance evidence within a scope. It is a projection or assessment, not a claim of human-like mastery or a measure of hours played. It must state scope, conditions, evidence volume, failures/recovery, version, and limitations. “Has acquired a healer package,” “has participated,” “has succeeded,” and “has repeatably demonstrated competence” are different evidence tiers.

### 3.8 Knowledge package

A package is an independently identified, versioned collection of claims, strategies, validation records, and dependency references. It is a portable distribution boundary, not a marketplace listing, companion, memory, or capability catalog. Package versions are immutable; corrections publish a successor release.

## 4. Proposed knowledge claim contract

The following is a logical contract, not an approved database schema. A minimal claim revision should have these fields or equivalent references:

| Field/relationship | Purpose and requirement |
|---|---|
| `claim_id` | Stable identity for the assertion across revisions and packages. Never derive it solely from mutable prose. |
| `revision` and `supersedes` | Immutable revision number/reference. Corrections preserve lineage; old revisions are not silently overwritten. |
| `claim_kind` and `content` | Typed assertion plus structured content. Keep narrative presentation separate from machine-checkable conditions where possible. |
| `origin` | Who/what authored or generated the claim, when, by which method/provider if relevant, and whether locally authored or imported. Provenance is not ownership or license. |
| `evidence_edges` | Typed references to experience, observation, source, validation, or another claim, each marked support/contradict/context and with source lineage. |
| `applicability` | Game, server implementation, game/build version range, mechanic/encounter/quest/profession identifiers, prerequisites, and environmental conditions. Unknown values remain unknown. |
| `limitations` | Known exclusions, uncertainty, failure modes, or unsupported contexts. Required where applicability is conditional. |
| `confidence` | Optional calibrated estimate/range with method and basis. Uncalibrated numerical confidence must not imply probability or verification. |
| `validation_refs` | Links to append-only validation records. A current status is a derived summary, not an untraceable editable flag. |
| `privacy_labels` | Claim-level handling classifications and audience/purpose constraints, preserving D03 distinctions. Classification does not declare legal ownership. Mixed information should be split into claims when safe; otherwise retain restrictions on the aggregate. |
| `collective_eligibility` | Explicit governance disposition (eligible, ineligible, pending, restricted) and rationale/reference. Eligibility to contribute is distinct from distribution authorization. |
| `distribution_authorization` | Policy/authority reference and scope for export or distribution. Absence/unknown means no distribution grant. Provenance alone grants no rights. |
| `created_at`, `updated/revised_at`, `schema_version` | Audit and compatibility. Timestamps include confidence when event timing is uncertain; claim revision time is not the underlying event time. |
| `dependencies` | Typed references to claims, source evidence, and package components required for interpretation or use. Enables correction/deletion invalidation. |

### Claim invariants

- Claim identity is stable; every meaningful edit creates a revision with traceable supersession.
- Sources and validation records are independent records, not copied into a claim as if the claim authored them.
- Repetition by one or more models is not independent corroboration. Source ancestry is preserved so correlated derivatives do not inflate support.
- Reported, observed, inferred, synthetic, and verified evidence remain distinguishable. Synthetic fixtures cannot support a live-validated label.
- Applicable context is part of meaning. Claims for different game builds or server implementations remain separate or explicitly scoped; no implicit “latest” compatibility.
- Privacy classification and deletion are different. A restricted source can be filtered from a package while independent support remains, under D03. If safe reconstruction is not established, withhold the affected derived claim.
- A claim or strategy cannot mutate companion identity/personality, confer execution permission, or change capability state.
- Corrections, restrictions, and deletion propagate to dependent claims, projections, package releases, indexes, and caches under the approved policy. Distribution outside CGS cannot be universally recalled by a local deletion.

### Validation record

Use a separate validation entity with stable ID, target claim/strategy revision, result (supports, contradicts, inconclusive), method, assessor identity/type, evidence references, time, game/build/server scope, conditions, sample count, outcomes, and limitations. A replay is only as strong as its fixture provenance and realism. Human or independent-system review must be distinguishable from the claim author's self-report. The status displayed in a UI is computed from these records using a still-unresolved policy; do not set universal thresholds in this document.

## 5. Package contract

### 5.1 Manifest and immutable release

Propose a common envelope across package categories, with typed content inside. Minimum manifest concepts:

- stable `package_id`, immutable `release_id`/version, package schema version, and content digest;
- title/description, package kind, declared scope, author/attribution, creation/release time;
- claim/strategy/validation membership by stable ID and exact revision;
- dependency IDs and compatible version ranges, including optional dependencies;
- game/server/build applicability and known incompatibilities;
- privacy/collective eligibility review references and export filtering statement;
- integrity/signature metadata when a trust/signing service is established;
- license/authorization reference when applicable, without embedding a marketplace listing as package identity;
- supersedes/replacement/withdrawal metadata and compatibility notes.

The manifest does not assert that content is truthful, safe, licensed, or executable. Integrity hash proves byte identity, not publisher identity or correctness. A signature can attest to a signing key, not to truth. Validation evidence must separately support quality claims.

### 5.2 One contract, typed product content

The same release envelope can contain one boss encounter, a dungeon collection, quest graph, healing expertise, crafting knowledge, declarative formation definitions, cross-game principles, or curated claims. Do not create a different persistence database per category. Type-specific schemas validate contents:

- Encounter/quest packages: scoped claim and strategy graph with prerequisites and alternatives.
- Expertise packages: domain taxonomy plus attributed claims and validation records; no companion identity needed.
- Formation packages: declarative layouts/preferences, compatible roster/adapter assumptions, and offline replay evidence; no executable movement control.
- Cross-game principles: game-neutral concept plus explicit per-game interpretation references, preserving unsupported mappings.
- Curated collections: membership and dependency manifest; originals keep their own attribution and revisions.

Executable extensions remain a separate package contract and security class. Configuration packages are also separate from knowledge. A knowledge strategy may reference these by identifier/version as optional requirements. Missing or unauthorized extension means “strategy unavailable/needs alternative,” never auto-install or auto-authorize.

### 5.3 Package lifecycle and portability

Local authoring and import must work without Exchange. An export is a deterministic snapshot of selected eligible claim revisions, dependencies, attribution, validation, and privacy-filtered content. If filtering removes necessary evidence or changes meaning, do not emit a misleading package: split/rebuild with lineage or block export pending review. Human-readable personal-data export remains a distinct flow under D03.

On import, CGS should stage/quarantine, parse a declared schema, verify digest and any available signatures, validate dependency references and compatibility, run privacy/distribution policy checks, and show a preview before making claims available. The package’s evidence and author remain attributed. Marketplace entitlement is checked separately if the selected license requires it. For locally authored and noncommercial packages, a local governance policy may authorize use without Exchange; the exact policy remains owner-directed/unresolved.

Installed releases are not edited in place. A package update is a new immutable release with a diff, dependency revalidation, and explicit update policy. Withdrawal/revocation can block future installation or use according to policy, but offline copies may persist. Corrections publish successor claim/release revisions and invalidate affected derived artifacts. Do not promise universal erasure of already exported products.

## 6. Acquisition, composition, and removal

### 6.1 Acquisition without identity import

An acquisition record should identify recipient companion, package/release, acquisition source (local author, exchange, transfer from a person/system), authorization evidence, import time, and local enable/disable state. It is separate from `CompanionProfile`, personality, personal experience, and relationships. The source package remains attributable after acquisition.

At retrieval time the companion context can include eligible imported claims alongside personal experience and locally developed claims. The context should label each source and allow the companion to express “I learned this from package/source X” versus “I experienced this.” Acquired knowledge may affect later recommendations under the companion's own personality and governance; it must not fabricate memories or rewrite the companion's history.

### 6.2 Deduplication and conflict

- Exact same claim revision arriving through two packages can share a canonical claim reference while preserving both acquisition/licensing paths and attribution.
- Similar wording is not enough to merge claims. Claims with differing source, scope, evidence, conditions, or privacy may be distinct.
- Contradictions are represented as explicit conflict edges or alternatives, with version and precondition distinctions shown. No silent last-write-wins.
- Identical objective with different viable strategies remains a set of strategies. A future cognition policy may choose among them; the knowledge layer preserves differences and evidence.
- Stale versions are not discarded automatically. They are marked incompatible/stale for the current adapter/game state and may remain historically inspectable.

### 6.3 Updating and removing acquired knowledge

Updates are explicit new package releases. Recipient policy can pin, review, or accept updates; default behavior is not established. Removing an acquisition stops ordinary use of that source in the recipient's active knowledge view. It does not claim deletion of the source package, and it does not erase independently supported local claims or personal experiences. If local projections were derived from imported claims, dependency tracking invalidates/rebuilds them; claims with no valid support are withheld or removed according to the approved lifecycle policy.

## 7. Experience and demonstrated expertise

Potential evidence ladder (proposed vocabulary; thresholds unresolved):

1. **Acquired knowledge:** package/release is installed and provenance validated. Says nothing about personal participation or performance.
2. **Participated:** an attributable companion experience record establishes participation under known conditions. Does not imply success.
3. **Observed outcome:** outcome evidence exists and is classified by source/verification; a self-reported success is not equivalent to independently verified completion.
4. **Successful execution:** one or more scope-matched outcomes support a result claim. Record failures and recovery, not only success.
5. **Repeatable demonstrated competence:** multiple suitably independent trials across declared conditions, with measured success/failure, recovery, and version compatibility. Sample adequacy and independent verification criteria require policy.

Assessment must identify subject (companion/adapter/package/strategy), objective, game/server version, role, environment, trial count, outcome definition, source independence, and limitations. A hundred hours of play without outcome evidence does not qualify. Replays, synthetic tests, operator reports, and live server-confirmed outcomes have different evidence strength and must be labeled accurately. “Expert” or commercial quality badges require owner-approved criteria, not a seller assertion or sales/review score.

## 8. Privacy, collective knowledge, and governance

Apply the four D03 domains: human personal information; shared experience records; AI-generated observations/decisions/interpretations; and collective intelligence. Participation does not grant blanket ownership or veto over independently generated AI experience/knowledge. Protect personal claims without automatically suppressing independently supported knowledge. The owner governs AI and collective information and commercial authorization; this does not imply legal personhood or independently held AI legal rights.

For each claim and each source edge, preserve classification, provenance, and handling scope. Source identity can be retained in restricted lineage while public content uses an approved attribution form. Name removal alone is not sufficient if details enable re-identification. A “generalized” claim is not automatically safe; privacy review must assess direct and likely indirect disclosure. Conversely, private details do not automatically make an entire shared experience unusable. Split claims when meaning and support remain sound; otherwise restrict the dependent claim.

If one source is restricted or corrected, reconstruct claims from other valid independent evidence. Do not count copies or model paraphrases as independent evidence. If a claim loses support, mark it unsupported/withheld; derived summaries, indexes, and caches must be invalidated before retrieval. Deletion and redistribution consequences, classification-change authority, human export scope, prior external copies, and disputes remain governed by D03/lifecycle decisions, not resolved here. Packages must not bypass those decisions.

Collective knowledge may include knowledge contributed by private companions without exposing their identity or protected personal information, according to owner-directed D03. Collective eligibility is not the same as entitlement to distribute a particular release. Commercial release requires an explicit governance authorization record; package provenance does not grant commercial rights.

## 9. CGS / future Exchange boundary

| Responsibility | CGS local/runtime side | Future Exchange side |
|---|---|---|
| Knowledge | Claim semantics, attribution, applicability, conflict view, local composition and correction dependency handling. | Catalog metadata and product discovery; no authority to rewrite the knowledge truth model. |
| Package integrity | Parse/schema validation, content digest, available signature checks, local quarantine, compatibility and privacy policy. | Artifact hosting/distribution and publisher/listing records. |
| Authorization | Enforce local permissions/governance and evaluate presented license/entitlement evidence. Keep capability and action checks local. | Purchase/licensing workflow, entitlement issuance, refunds, account/product records, dispute/payout systems. |
| Runtime | Make knowledge available to individual contexts; resolve actual capability and route permitted proposals through deterministic adapter/controller. | No companion cognition, direct game command, credential access, or controller authority. |
| Availability | Use local/authorized packages when network is absent, subject to recorded policy and entitlement validity. | Online discovery, transaction and account services; outages do not stop companion existence or local knowledge use that remains authorized. |

An authorization proof might eventually be a signed, scoped, time-bounded license/entitlement assertion. No token format, key service, expiration period, revocation window, or offline grace period is selected. CGS should fail closed for use that requires a missing/invalid commercial entitlement; this must not accidentally prohibit locally created or explicitly noncommercial knowledge. Refund, chargeback, revocation, cached access, device transfer, and license portability semantics require owner/commercial decisions. Marketplace account is not companion identity.

## 10. Cross-game applicability

Use a game-neutral claim envelope and explicit applicability selectors; keep mechanic identifiers and execution mappings adapter-specific. A general principle such as “reserve a resource for a predictable damage spike” can be represented as a reusable conceptual claim. Its FFXI, WoW, and FFXIV interpretations identify each game's resource, encounter event, adapter mapping, version, and evidence separately. A shared concept does not make Cure, a WoW spell, or an FFXIV action interchangeable.

If an adapter cannot interpret a package component, retain it as unbound knowledge or report unsupported mapping. Never invent a native identifier, assume game mechanics align, or pass an unrecognized action to a controller. FFXI `GameCatalog` remains valuable source-scoped capability evidence, but it cannot stand in for WoW/FFXIV compatibility. Cross-game package validation requires actual adapter-specific evidence before claiming execution applicability.

## 11. Proposed synthetic acceptance scenarios

These are future requirements, not tests run or implemented in this task.

| ID | Scenario | Acceptance invariant |
|---|---|---|
| **KN-AC-01** | Import one boss-specific package | Exact package/claim revisions, game/build scope, evidence, and dependencies remain inspectable after offline import. |
| **KN-AC-02** | Import an optimized quest chain | Prerequisites, branches, alternatives, and game version are preserved; unresolved prerequisites are not treated as met. |
| **KN-AC-03** | Combine expertise from several contributors | Contributor and source attribution stays independent; companion identity/personality/history are unchanged. |
| **KN-AC-04** | Conflicting strategies for one objective | Both remain available with applicability/evidence and explicit conflict; no silent overwrite. |
| **KN-AC-05** | Stale game-version information | Package/claim is marked incompatible or stale for current environment; no current applicability claim leaks through. |
| **KN-AC-06** | Invalid or forged provenance | Integrity/signature/provenance validation failure quarantines/rejects the affected package and reports why. |
| **KN-AC-07** | Acquire knowledge without identity modification | Stable companion ID, personality, purpose, relationships, and configuration remain unchanged. |
| **KN-AC-08** | Acquire knowledge without fabricated personal memories | Imported source experience remains attributed to its original participant; recipient does not claim participation. |
| **KN-AC-09** | Acquire knowledge without capability authorization | An absent/unavailable/unauthorized game capability remains unavailable after package acquisition. |
| **KN-AC-10** | Privacy-filtered distribution | Protected human detail is excluded while independently supported eligible AI knowledge remains, or the dependent claim is withheld if safe separation cannot be shown. |
| **KN-AC-11** | Independent support after source restriction | Correcting/restricting one source recomputes dependencies; an independently supported claim survives with accurate provenance. |
| **KN-AC-12** | Package correction and supersession | New immutable release links superseded claim revisions and invalidates affected local projections without rewriting old provenance. |
| **KN-AC-13** | Local use during Exchange outage | An already authorized locally available package remains usable within approved policy; no account/network call is required for ordinary retrieval. |
| **KN-AC-14** | Unauthorized commercial distribution | A package lacking required distribution authorization is blocked from commercial release even if its bytes and claims validate. |
| **KN-AC-15** | Strategy references unavailable extension | Knowledge may display the recommendation and missing dependency; it does not install, execute, or grant extension permission. |
| **KN-AC-16** | Cross-game principle needs adapter interpretation | General principle is retained, while unsupported FFXI/WoW/FFXIV mappings remain unbound and cannot dispatch actions. |

## 12. Architectural gaps and migration risks

1. **No claim model:** Treating experience payload as a claim store would conflate event evidence, interpretation, and reusable knowledge, and make correction/deletion difficult.
2. **No dependency graph:** Claim-to-evidence, claim-to-claim, strategy, projection, and package lineage must be explicit before derived memory or export is built. A graph database is not currently required; relational edge records and recursive traversal can express this.
3. **No privacy fields:** D03's claim-level restrictions and dependency reconstruction need to exist before external package export. Retroactive extraction from mixed experience payloads will be costly; keep payload evidence separate and define claim granularity early.
4. **No validation history:** A single editable confidence/status field would lose evidence and invite status inflation. Append-only validations plus derived status avoid that.
5. **No acquisition ledger:** Importing directly into `CompanionProfile` or an experience record would merge knowledge with identity/autobiography. Keep installations/acquisitions separate.
6. **Capability duplication:** Recreating FFXI spell/job state as knowledge creates contradictory sources. Claims reference capability IDs and applicability; capability catalog remains technical truth for its supported scope.
7. **No entitlement semantics:** Keep license evidence and local authorization separate from claim/package content. Do not bind CGS to a specific Exchange before package import/export is useful locally.
8. **Unsettled privacy/commercial decisions:** Packaging can proceed as a contract, but distributable implementation needs D03/lifecycle policy for classification authority, privacy disputes, export rights, deletion of derivatives, and external copies.

### Lifecycle work relationship

The current lifecycle work should **proceed alongside this knowledge architecture contract**, not be paused or replaced. Existing work defines trustworthy experience provenance, retention/deletion, privacy, and recovery; the knowledge contract defines how claims and packages depend on that evidence. Before production claim persistence or package export, reconcile both contracts and test their dependency/invalidation behavior together. Existing CompanionStore schema v2 should remain unchanged unless a separately authorized migration proves necessary.

## 13. Recommended implementation sequence

This is a dependency proposal, not implementation authorization.

1. **Owner contract review:** settle minimum claim vocabulary, privacy/export constraints from D03, and which open lifecycle decisions block durable derivations.
2. **Synthetic data contract:** model claim revisions, typed evidence edges, validation, applicability, package manifest, acquisition, and conflicts in isolated fixtures. No production persistence changes.
3. **Local declarative prototype:** if separately authorized, persist a small number of synthetic/curated claims and package releases using existing local-first Python/SQLite conventions. Keep claims separate from `ExperienceRecord`; define migration path only after test evidence.
4. **Integrity and lifecycle gates:** test correction, source restriction/deletion, dependency invalidation, malformed package, incompatible versions, and restore policy before retrieval/export.
5. **Local import/export:** implement offline portable package artifacts and quarantine/preview, only after privacy filtering, authorization, and provenance requirements are approved.
6. **Composition and retrieval:** add attributed claim selection, alternatives/conflicts, and evidence-aware strategy retrieval without LLM requirement. Preserve identity and experiences.
7. **Expertise evidence:** define outcome collection and assessment thresholds from real/synthetic evidence; label synthetic, replay, observed, and live-confirmed results separately.
8. **Adapter mapping:** add game-specific applicability only where an actual adapter and tests exist. Preserve deterministic capability resolver and controller gates.
9. **Optional Exchange integration:** only after the local package contract works independently and owner-approved authorization/business/legal rules exist. Do not make Exchange a runtime dependency.
10. **Executable extensions remain a separate later track:** define extension interface, sandbox, permissions, security review, and rollback before any package can execute code.

### Decisions needed early versus deferrable

Needed before production claim/package data: stable ID/revision and supersession semantics; evidence/provenance separation; privacy-label propagation and dependency invalidation; status semantics that distinguish confidence from validation; package/claim attribution; and the hard boundary between knowledge and capability/permission.

Can be deferred until evidence or a commercial need exists: final marketplace topology; payment processor and fee percentage; specific signing vendor/key infrastructure; exact confidence/quality thresholds; global cross-game ontology; advanced search/vector indexing; extension language/runtime; and a graph database. Defer does not mean ignore; package/schema fields must leave room for versioning and explicit unknowns.

## 14. Unresolved owner decisions

1. What are the approved claim kinds and minimum content granularity, especially when a single claim mixes personal and AI-generated information?
2. Who may create, correct, restrict, approve, or dispute a claim and its privacy classification? What temporary restrictions apply while a dispute is reviewed?
3. What exact authorization is needed for local sharing, noncommercial exchange, public distribution, and commercial licensing? Does it vary by origin or package kind?
4. What are the human-readable personal-data export boundaries when a human detail appears inside shared experience evidence or supports an AI knowledge claim?
5. What evidence and independence rules qualify a claim as corroborated/verified, a strategy as validated, and a companion as repeatably expert? What sample sizes and confidence calibration are acceptable?
6. Should claim revisions be immutable records in all cases, and what correction/supersession format is required for severe privacy corrections?
7. What is the default for imported package activation, updates, stale packages, dependency failure, and removal? Is review required before an update changes recommendations?
8. How should removal of an acquired package affect a locally inferred but independently supported claim, and who approves cross-companion dependency effects?
9. What offline entitlement expiry, revocation window, refund/chargeback, device transfer, and license portability behavior is acceptable?
10. What package-signing trust roots, publisher identity assurances, and external registry continuity are required before wider distribution?
11. How much attribution can a public package expose, and when is restricted source lineage sufficient? What game publisher/private-server terms apply to each category?
12. How should confidence and contradictory strategies be presented to companions and people without implying one source is authoritative?

These questions do not reopen D03's owner-directed principles. They refine authority, thresholds, and operational details that D03 left unresolved. Applicable legal and contractual conclusions require appropriate review.

## 15. Scope and claims

The repository was inspected at the branch/revision listed above with pre-existing modifications and untracked files. They were preserved. README was inspected and not changed; no implemented knowledge capability changed. No tests were run because this was documentation-only. No production behavior, database schema, package format implementation, privacy enforcement, marketplace, entitlement, extension runtime, or cross-game adapter is claimed.

The architecture remains a proposal for owner review. It does not replace CGS-ARCH-001 v1.1, CGS-DATA-001 v0.3, or D03 Checkpoint 03, and it does not finalize outstanding D03 or commercial decisions.
