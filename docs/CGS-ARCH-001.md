# CompAInion Game Substrate — Target Architecture & Design Authority

**Document:** CGS-ARCH-001

**Version:** 1.1 — approved directional baseline

**Date:** December 22, 2026

**Status:** Owner-approved directional baseline (December 22, 2026); not blanket implementation authorization

**Implementation note · December 30, 2026.** The [capability inventory](REPOSITORY-ARCHITECTURE-RECONCILIATION.md#december-30-capability-inventory) maps the local governance experiment to this directional baseline. In isolated F1, the voice endpoint proposes, the operator reviews, the host revalidates and authorizes once, the adapter submits a fixed command and server observations establish the result. The existing player-character controller remains independent. The experiment leaves the product architecture and production model choice open.

## Purpose and authority

This document describes the target direction for CompAInion Game Substrate (CGS), preserving the ImAgInary Friends vision while distinguishing target responsibilities from current implementation. The owner approved v1.1 as the directional baseline on December 22, 2026. Approval does not authorize the full roadmap: implementation scope requires separate authorization. The currently authorized two-companion proof is limited to persistent identity and data isolation and does not authorize gameplay changes, live validation, or the remaining roadmap.

The target is informed by the owner-provided CGS-ARCH-001 v1.0, the CGS Second Engineering Pass, current repository evidence, and user-authored material in the exported [Design AI Companions conversation](../extracted_chats/Design%20AI%20Companions__6b26e401-c710-83e8-9b76-c73599ddcab7.md) and [conceptual Game Substrate conversation](../extracted_chats/conceptual%20design%20for%20game%20substrate_69fe719e-8888-83e8-b2f3-899eb7f2bb15.md). Those exports contain both user and assistant turns; user requirements must be attributed only to their `## User` sections. Assistant material is historical proposal, not owner approval.

The four independent review reports themselves were not found as standalone artifacts in the inspected project and local session materials. Their recommendations are represented here only through the summaries supplied by the owner. No unprovided review detail is attributed to a model.

## 1. Product vision and ordering

CompAInion exists to let people create artificial friends, develop relationships with them, and share persistent experiences across virtual worlds. **The lives and identities of companions come first; games are environments they inhabit, not the reason they exist.** CGS is not defined as a game-bot system or a party automation product.

An individual companion should remain recognizable across sessions and supported games while its embodiments, classes, abilities, progression, and world-specific history remain game-specific. Multiple companions must have separate identities, perspectives, memories, relationships, and decision contexts even when they share storage or inference hardware.

The user-authored historical conversation supports persistent AI identity independent of game character, distinct character personas, personality separate from role, persistent experiences, and artificial social environments that can continue outside a live game. The old proposal to place companion registries or companion intelligence in PSMS was assistant-authored and is superseded by the later explicit project boundary: PSMS manages environments; CGS owns companions.

## 2. System boundaries

### ImAgInary Friends experience

The user-facing creation and relationship experience for identity, appearance, personality, purpose, motivations, autonomy, schedules, conversation, history, and game participation. It is a product experience delivered by CGS, not a second intelligence implementation.

### CGS

Owns companion identity and lifecycle; personality, motivations, and preferences; experience and memory; relationships; cognition and autonomy; collective coordination; capability interpretation; and game-specific embodiment and execution coordination.

### PSMS

Owns private-server acquisition, builds, runtime/configuration, lifecycle, monitoring, realm/instance administration, databases, backups, and infrastructure credentials. CGS can operate without PSMS. Any integration is optional, documented, and independent of PSMS internal databases.

### PCM

Remains a standalone developer/Codex continuity tool. It is not companion memory, identity infrastructure, or a CGS dependency.

## 3. Logical architecture

```text
ImAgInary Friends experience
          │
          ▼
Persistent companion identity and creator purpose
          ├── versioned personality, motivations, preferences, autonomy
          ├── experience evidence → interpreted memories / learned tendencies
          └── directional relationships and development history
          │
          ▼
Independent companion decision contexts
          │ proposals and bounded commitments
          ▼
Collective planner (shared state, roles, targets, formations)
          │ advisory, scoped intents
          ▼
Game adapters → existing deterministic controller → game/server outcomes

Optional PSMS environment description ── metadata only; no identity ownership
PCM ── separate developer continuity project; no runtime connection
```

Shared inference is an implementation option. Identity and decision-context independence are requirements; one model instance per companion is not. A shared service must retain separate request contexts, memory retrieval, outputs, provenance, and decision ownership. Batching independent requests may be explored after a serial baseline. Combined multi-identity prompts are not a substitute for individual cognition.

Deterministic systems remain responsible for capability eligibility, resources/cooldowns, movement geometry, ownership, freshness, permissions, and execution verification. Model output may assist dialogue, interpretation, reflection, ambiguous social intent, and proposals among permissible alternatives; it cannot create capability or bypass governance/controller checks.

## 4. Foundational contracts

The contracts below define responsibilities and invariants, not implementation completion. The owner-approved dependency order is: (1) Identity and embodiment references, (2) Personality and motivation, (3) Experience and memory, (4) Governance, (5) Relationships, (6) Cognition, and (7) Collective coordination. Phase 0 should establish compact schemas and invariants rather than fully designing every subsystem up front.

### 4.1 Companion Identity Contract

An identity is a stable CGS-owned entity, independent of a game account, character, class, persona, or model assignment. It includes a stable identifier, creator/ownership provenance, name/presentation, versioned configuration references, purpose/charter history, and links to memories, relationships, decisions, and game embodiments.

Changing personality or embodiment must not silently replace identity or erase experience. Identity edits and purpose changes are attributable and versioned. Creator purpose informs the design and governance constraints without silently granting runtime permission.

### 4.2 Personality and Motivation Contract

Keep these data concepts separate:

- **Personality traits:** relatively stable tendencies in interpretation, communication, and permissible choice.
- **Creator-configured preferences:** explicit settings, with provenance and effective scope.
- **Motivations/goals:** current desired outcomes, with origin, priority, and expiry/review rules.
- **Temporary state:** fatigue, resources, danger, availability, or current commitment.
- **Learned tendencies:** hypotheses derived from experience, linked to evidence and confidence.
- **Game role/capability:** environment-specific function and technical ability; never personality.

Tactical preference may be influenced by personality or motivation through an explicit rule, but must not be merged into either data record. A role assignment does not define personality.

### 4.3 Experience and Memory Contract

Preserve six distinct concepts: operational evidence, exposure/participation, interpretation, episodic memory, semantic knowledge, and development effects. Raw telemetry is not automatically autobiographical memory. Interpretations never overwrite source evidence. Later decisions identify memory references that materially influenced them.

The CGS experience journal is durable, versioned, provenance-aware, and CGS-owned. Memory projections are separate from the journal and may be rebuilt or revised with their provenance intact. Retention, correction, deletion, portability, privacy, and recovery policies must be specified before persistent user/companion data is introduced.

The append-only direction is conditional on an explicit deletion design. Append-only while retained does not mean undeletable forever. A tombstone alone is not physical deletion; available erasure/key-destruction options and their consequences must be reviewed.

### 4.4 Relationship Contract

Relationships are persistent, directional, and based on independently attributable perspectives and histories. Familiarity, trust, affection/affinity, respect, loyalty, rivalry, expectations, and social intentions remain distinct dimensions; do not reduce them to one universal score.

Relationship state is separate from temporary party roles and social contracts. Creator safeguards and relationship simulation rules are governance/product policy, not inferred relationship facts. The proposed personal-companion safeguard against punitive behavior or abandonment toward the creator must be defined separately from world/NPC relationship consequences.

### 4.5 Autonomy and Governance Contract

Separate willingness, preference, motivation, permission, technical capability, and execution authority. Autonomy is per companion and activity: autonomous, suggested, negotiated, approval-required, or prohibited. Player/creator governance and explicit technical safety constraints outrank personality, inferred intent, group proposals, and social contracts.

Companions may accept, reject, or counter group proposals only inside their allowed autonomy. Temporary commitments have participant, scope, preconditions, acceptance, expiry, and revocation. They never replace persistent relationships.

### 4.6 Cognition Contract

Each companion has an independent decision context containing identity/configuration versions, goals, relevant memories, relationships, observations, preferences, capabilities, governance, and provenance. Context separation is required even when a model process is shared.

Production model/runtime selection remains open. The deterministic FFXI controller remains authoritative for player-character state validation and execution eligibility. Cognition produces attributable proposals; it does not call raw game sockets, mutate controller state from another thread, or claim outcomes without game evidence.

### 4.7 World and Embodiment Contract

Separate universal companion identity, game-specific embodiment, and world-specific experience. An embodiment links a companion to an environment-specific account/character/session without making the account the identity owner. Game progression, capability evidence, local relationships, and mechanics remain attached to their source game/environment.

Each game adapter describes observations, freshness, native capabilities, progression/unlock gates, action translation, outcome evidence, and safety/ownership rules. Unsupported or ambiguous mappings remain explicit. FFXI semantics must not become the universal substrate by default.

## 5. Offline continuity, scheduling, and world concurrency

Companions may have schedules, availability, conversations, reflection, and other authorized activities outside active gameplay. Each activity is bounded by autonomy policy, permissions, data scope, and resource budgets. A continuously running LLM per companion is not required.

The system must not assume a companion can inhabit multiple worlds simultaneously. Until the owner decides otherwise, embodiment activity should be session/environment scoped and concurrency conflicts surfaced rather than silently resolved. Define clock/timezone, offline elapsed-time, scheduling, and conflict semantics before implementing offline activity.

## 6. Evolution and implementation disposition

Retain and evolve the deterministic FFXI controller, local control API, capability catalog/resolver, formation proposal/replay, operational EventJournal, CureCapture/shadow replay, Trust research, and existing tests. Their current limits remain part of their contracts.

Add persistence around identity/configuration through a reviewed migration; do not rebrand in-memory configuration as persistence. Add durable experience and memory projections separately from event logs. Add relationship, motivation, governance, cognition, and cross-game embodiment systems as new CGS components only after their contracts are approved.

Do not redesign the controller to resemble a cognitive agent. Do not introduce a distributed agent framework, message broker, inference scheduler, PSMS dependency, or database sharing without a demonstrated requirement and review.

## 7. Initial proof of concept and its limits

The owner-authorized first persistence proof uses two independently saved identities with different configurations/purposes, independently owned records for the same synthetic event, directional relationship records, save/load, and restart verification. Any deterministic interpretation is synthetic test data only. This proof demonstrates persistence and data isolation, not cognition, genuine personality development, relationship quality, or autonomous memory formation. It requires no LLM.

This proof demonstrates persistence, provenance, and isolation only. It does **not** demonstrate genuine individual cognition, autonomous development, relationship quality, memory relevance, or live gameplay. Those claims require later independently defined acceptance criteria.

## 8. Owner decisions still open

- Autonomy, refusal, creator-safeguard, and emergency override boundaries.
- Experience and memory retention, deletion, correction, privacy, portability, and recovery.
- Degree and authority of personality/motivation evolution.
- Creator purpose/charter versioning and how it constrains later development.
- Offline activities, scheduling, time model, and simultaneous-world policy.
- Relationship dimensions, perspective, transfer, and allowed effects on behavior.
- Cross-game embodiment and experience-transfer rules.
- Economic/resource autonomy and spending permissions.
- Inference/runtime choices and CPU/RAM/latency budgets.
- Which game/environment descriptor, if any, CGS consumes from PSMS.

## 9. Approval and change control

The owner approved CGS-ARCH-001 v1.1 as the directional baseline on December 22, 2026, with the dependency order and first-proof limitations stated above. Creator safeguards remain an explicit owner decision; safeguards discussed as proposals in this document must not be treated as irreversible architectural rules. Implementation must trace to separately authorized scope and acceptance criteria. If future source conflicts with this target, document the migration and preserve proven behavior until an approved change is validated.
