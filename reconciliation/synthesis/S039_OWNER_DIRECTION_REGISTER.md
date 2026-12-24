# S039 owner-direction and authority register

**Checkpoint:** 2026-12-23  
**Scope:** S039, the original conceptual-design transcript, only. This is the first scoped authority register, not the final cross-source decision register.  
**Primary references:** `reconciliation/episodes/S039.md`; `S039_BOUNDARY_AUDIT.md`; cross-source index `EVOLUTION_THREADS.md`.  
**Authority rule:** A user statement is recorded at the strength actually expressed. An explicit option selection is stronger evidence of a selected direction than an exploratory preference, but neither automatically approves detailed assistant elaborations, implementation, roadmap, budget, or safety policy.

## Classification

- **Owner selection:** the source records an explicit choice between presented alternatives. Preserve the selected direction; do not import unselected details.
- **Owner boundary/instruction:** the user states a scope, authority, separation, or behavioral constraint.
- **Owner preference/direction:** a clearly expressed desired quality or future direction, without a complete decision contract.
- **Assistant proposal:** a model-originated design, mechanism, schema, threshold, implementation or interpretation. Repetition does not elevate it.
- **Open:** evidence is incomplete, boundaries are provisional, or the exact rule remains unspecified.

## A. Explicit selections recorded in S039

| ID | Source anchor | Recorded owner selection | What is not thereby approved |
|---|---|---|---|
| OD-001 | E039-034; T027 | Configurable AI governance: the user explicitly chooses option B and requires player-adjustable AI behavior. | The assistant's proposed settings domains, policy schema, profile-sharing model, enforcement mechanism, or a complete governance/safety contract. |
| OD-002 | E039-035; T032 | Governed modding/content extensibility: the user explicitly chooses option B. | Creator schemas, package formats, validation pipeline, compatibility rules, marketplace, or moderation design. |
| OD-003 | E039-040; T039 | Bounded relational evolution of the portal companion: the user explicitly chooses option B; familiarity may develop while core identity remains bounded and recalibratable. | Exact evolution variables, rates, triggers, persistence format, rollback, or implementation. |
| OD-004 | E039-040; T040 | Canon-aware flexible world model: the user explicitly chooses option B—preserve authored identity/lore while allowing governed adaptation and player-directed divergence. | A canon policy, rights/permissions model, divergence mechanics, adapter enforcement, or unrestricted alteration of game worlds. |
| OD-005 | E039-047; T051 | Bounded offline continuity: the user explicitly chooses option B; worlds may continue evolving while the player is away within governed limits. | Event classes, simulation budgets, irreversible-outcome rules, server authority, or a production background simulation. |
| OD-006 | E039-051; T059 | Bounded experiential surprise: the user explicitly chooses option B; surprise/emergent continuity is desired within calibration and trust boundaries. | An unpredictability algorithm, surprise budget, hidden-state policy, or permission for uncontrolled outcomes. |

## B. Owner-stated boundaries and instructions

| ID | Source anchor | Owner statement / boundary | Remaining specification |
|---|---|---|---|
| OB-001 | E039-005, E039-010; T007 | Prioritize the shared cross-engine substrate before individual game implementations. Full-world scope is the long-term ambition; a companion tutor is the first proof. | The substrate contract, first target, vertical-slice acceptance criteria and sequencing beyond the tutor proof. |
| OB-002 | E039-010, E039-015; T003 | Assistance should be immersive and contextual, not forced or annoying tutorial delivery. | Hint cadence, escalation thresholds, opt-out and per-game presentation. |
| OB-003 | E039-019; T007/T009 | The user's answer is recorded as closer to option C than A on the long-term authority question. | The exact authority semantics. Do not treat the answer as approval of every authority implication in the assistant's option C. |
| OB-004 | E039-034; T028 | The AI must not silently decide it understands player motivations without a player-adjustable correction path; interpretations remain advisory/editable. | Confidence representation, override workflow, retention, and how corrections affect future behavior. |
| OB-005 | E039-034/035; T027/T029 | Calibration preferences remain modifiable at any time; recalibration is continuous, not a one-time setup. | Versioning, rollback, migration, storage and conflict resolution. |
| OB-006 | E039-034; T031 | The user agrees the host is the cleanest authority for shared-world governance. | Exact host powers, player-local exceptions, offline behavior and trust model. The assistant's full host-authoritative/local-personalization synthesis is not wholly approved by this statement. |
| OB-007 | E039-041; T042 | Portal relationship continuity may remember context but should not be changed by in-game actions; in-game relational memory belongs to the save. | Data ownership, cross-save boundaries, import/export, retention and deletion. |
| OB-008 | E039-042; T043 | The user wants in-game access to the portal AI, then a return to a lore/context-filtered follower AI. The two modes share recognizable identity/voice but have different knowledge and context permissions. | Exact permission matrix, transition UX, data exposure rules and whether both modes share any live state. |
| OB-009 | E039-045; T047 | Game-specific walkthrough/build examples are demonstrations of a generic cross-world contextual-guidance capability, not commitment to one title. | Generalized capability contract and per-game adapter feasibility. |
| OB-010 | E039-046; T049 | Distinguish broad persistent portal relationship/history from in-game compAInion memory limited to the current game. | Retention, privacy, deletion, ownership, save boundaries and synchronization. |
| OB-011 | E039-047; T052 | Portal quests are optional, calibration-controlled campaigns orchestrated by an AI/DM layer across otherwise distinct games. They are not hard mechanical dependencies or literal canon merging. | Campaign state model, consent, adapter support and failure/continuity semantics. |
| OB-012 | E039-051; T058 | The framework should remain perpetually extensible; the user rejects a terminal narrative/entity end-state and describes it as replay-first while still fully functional for first-time play. | Compatibility/versioning, onboarding for first-time players, and how replay continuity coexists with fresh starts. |

## C. Owner preferences and directions (not complete decisions)

| ID | Source anchor | Recorded direction | Open detail / qualification |
|---|---|---|---|
| OP-001 | E039-016; T009 | The user emphasizes security rigor appropriate to critical systems and engineering scale. | The assistant's authority tiers, deny-by-default, capability manifests, policy gates and replayable logging remain proposals, not a certified contract. |
| OP-002 | E039-008; T010 | Personality should be distinct from role; the user likes BG3-style approval/disapproval feedback. | Personality model, role schema and feedback mechanics. |
| OP-003 | E039-018; T013 | The user asks for auditory prompts/voice presence. | Sparse communication, memory-aware tone and the proposed telemetry-to-TTS pipeline are assistant proposals. |
| OP-004 | E039-023; T016 | The user favors hybrid persistent/ephemeral actors. | Promotion/demotion mechanism, authority and persistence criteria. |
| OP-005 | E039-025; T018 | The user favors a hybrid objective/subjective truth model and scalable tiered perception. | Provenance rules, perception tiers and objective/subjective reconciliation. |
| OP-006 | E039-026; T019 | The user rejects unbounded personality drift and agrees to stable anchors with event-bounded opinion modifiers. | Event qualification, modifier bounds, decay and auditability. |
| OP-007 | E039-027; T020 | The user endorses lightweight procedural generation evolving toward selective world orchestration, not all at once in the first deliverable. | Phase details and generation authority. |
| OP-008 | E039-029; T022 | The user endorses limited autonomous continuity with selective deeper simulation and importance weighting. | Autonomy tiers, budgets, irreversible action constraints and scheduling. |
| OP-009 | E039-030; T023 | The user wants adaptation to preferred gameplay types and agrees to non-manipulative experiential emphasis. | Preference inference, player control and anti-manipulation tests. |
| OP-010 | E039-031; T024 | The user favors a hybrid meta-visibility model leaning toward full exposure, with optional inspection at minimum. | UI, access control, privacy and exact visibility defaults. |
| OP-011 | E039-043; T045/T046 | The user endorses progressively more direct hints and player-defined relevance filters, so guidance stays immersive and omits steps the player has marked irrelevant. | Escalation timing, source reliability, and exact preference semantics. |
| OP-012 | E039-048/049; T053–T055 | The user describes a rediscovery purpose, player-shaped onboarding and a companion that feels uniquely theirs. | Mythos, causal explanation, rewards, tagline, onboarding sequence and any progression mechanics. |
| OP-013 | E039-050; T056/T057 | The user favors branching continuity profiles and contextual treatment of failure/drama based on player preferences. | Branch lifecycle/isolation, copying, emotional inference and permanence rules. |
| OP-014 | E039-052/053; T060 | The user wants an owned-game inventory to identify practical modding/adaptation test subjects; Final Fantasy and Myst/Uru are explored. | No first target is approved by this exploration; modding claims and adapter feasibility require technical verification. |

## D. Corrections and interpretive cautions

1. **E039-010 / T007:** the user explicitly corrects the assistant's interpretation of the answer “1”. The corrected record is: long-term full-world ambition, tutor as first proof. The assistant's earlier interpretation is superseded; do not retain it as the user's decision.
2. **E039-013 / T011:** the user corrects a companion-centric interpretation of overextension, distinguishing player type from environment and suggesting player-selected difficulty change. The assistant's expedition-pressure profile remains a proposal; implementation was deferred.
3. **E039-017:** the assistant's historical recap is derivative cross-reference, not new user evidence and not blanket approval.
4. **E039-034:** the user explicitly frames Personal AI Calibration preferences as player preferences, not universal substrate doctrine. Do not globalize one player's selected philosophy into mandatory system behavior.
5. **E039-041 / T041–T043:** save-scoped in-game relationships and the detached portal relationship must remain distinct. Do not collapse portal AI and follower AI into one unrestricted knowledge context.
6. **E039-044 / T060:** Elden Ring modding is a feasibility inquiry, not a target selection or approved implementation commitment.
7. **E039-052/053 / T060:** Final Fantasy and Myst/Uru discussion identifies research candidates, not a committed first game or verified modding path.

## E. Assistant proposals explicitly not elevated to owner decisions

The following remain proposal-level unless independently approved in another source:
- Observe/reason/propose/approve/act boundaries; authority tiers; deny-by-default; capability manifests; policy gates; replayable audit logging (T009).
- Adapter/event-ledger architecture, normalized cross-engine schemas, substrate contract and vertical-slice implementation details (T007).
- Detailed cognition/stat mappings, seeded bounded rolls, deterministic-mechanics/LLM-expression split (T015).
- Relationship graph schema, importance-weighted graph depth, social detective mechanics and claimed efficiency (T017/T025).
- Hardware tiers, thresholds, temporal processing and importance-weighting mechanisms (T026).
- Profile schemas, creator packages, compatibility/validation pipelines, campaign data model, canon enforcement and persistence implementation.
- Detailed commercial model, studio-integration tiers and player-led adoption mechanics (T012/T050).
- Specific onboarding taxonomies, progression/reward mechanics, failure taxonomies and pacing algorithms (T053–T057).

## F. Limits and next reconciliation

- This register is deliberately limited to S039. It does not yet establish whether later or earlier sources refine, supersede, narrow or contradict any item.
- The S039 episode table is provisional in several late ranges; exact opening user-turn anchors are in `S039_BOUNDARY_AUDIT.md`, but those anchors are not final semantic boundaries. Cite episode IDs as navigation references, not as proof that every line in an approximate range has been semantically adjudicated.
- `EVOLUTION_THREADS.md` is a provisional cross-source index. Its summaries help locate evidence but are not substitutes for the primary user turn.
- S039's 84 legacy `B001-Fnnn` findings are crosswalked to episodes by line overlap in `SOURCE_FINDING_COVERAGE.md`; that mapping is not a semantic one-to-one classification.
- No S039 statement authorizes implementation, current roadmap expansion, live operation, or changes to CGS/PSMS/CICS/PCM.
- Next: compare each direction against S001–S038 in chronological order; add explicit confirmation, narrowing, correction, supersession and contradiction references without changing source IDs. Then create distinct proposal/open-question and supersession registers.
