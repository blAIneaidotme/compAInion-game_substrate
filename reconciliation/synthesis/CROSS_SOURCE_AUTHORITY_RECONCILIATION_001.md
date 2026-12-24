# Cross-source authority reconciliation 001

**Checkpoint:** 2026-12-23  
**Scope:** Compare selected S039 owner directions with earlier project-foundation, FFXI-control, CGS-architecture and ecosystem-boundary evidence. This is a bounded first pass, not a complete S001–S038 reconciliation.  
**Evidence basis:** Source-local episode findings and boundary audits. Episode summaries are navigation/provenance aids; before a disputed or consequential item is treated as final, verify the exact primary user turn in the paired transcript.  
**Authority rule:** Preserve the distinction between long-term aspiration, historical target selection, scoped authorization, architectural decision, reported implementation and independently verified current state.

## 1. Shared cross-engine substrate versus concrete project scope

| Evidence | Classification | Reconciliation |
|---|---|---|
| S039 OB-001 / E039-005, E039-010: prioritize a shared cross-engine substrate; full-world scope is long-term, companion tutor is first proof. | Owner boundary/direction; S039's corrected interpretation supersedes the assistant's earlier misreading. | Retain as a long-horizon direction and first-proof concept. It does not define the production architecture or authorize all-game implementation. |
| S017 F017-004 / E017-003: user explicitly selected PS3 as first experimental platform and Diablo III as preferred first game target. | Historical owner selection. | Preserve as a real earlier target selection. The inspected later sources do not contain an explicit statement rescinding it. Do not silently erase it or assume it remains the current immediate target. |
| S018 F018-005–F018-009 / E018-004–005: user confirms a local FFXI controller architecture with `Controls` as sole decision-maker, transport-only adapter, and controller reads/writes on the existing event-loop thread. | Owner-confirmed, game-specific architecture. | This is a concrete FFXI implementation boundary. It is compatible with a broader cross-engine ambition only if the game-specific adapter does not displace controller authority or imply that a shared substrate is already implemented. |
| S029 F029-001–F029-005 / E029-001–003: user explicitly authorizes a controlled FFXI successor, selects `psms_ffxi_cast_retry_v3.py` as its repository baseline and names `psms_ffxi_control_v1.py` as successor entrypoint. | Explicit scoped implementation authorization and architecture direction. | This is stronger than an assistant proposal, but its authorization is limited to the controlled FFXI successor milestone and stated safety constraints. It is not blanket authorization for a generalized cross-game runtime. |
| S010 F010-003 / E010-001: owner approves CGS-ARCH-001 v1.1 as a directional architectural baseline; the first two-companion proof is persistence/isolation only, not cognition. | Explicit owner-approved architecture baseline with narrow proof scope. | This is a later, concrete CGS architecture baseline. It constrains what may be claimed as approved CGS scope; it does not establish that the complete S039 full-world ambition or every proposed subsystem was approved. |

**Disposition:** These records describe different levels of scope and different experiments, not a proven direct contradiction. Keep the S017 PS3/Diablo III historical selection, the S029 FFXI successor authorization, the S010 CGS directional baseline, and the S039 long-term cross-engine ambition as separate records. Whether the immediate first-game target was formally changed after S017 remains open unless a primary user turn explicitly does so.

## 2. Project boundaries and continuity systems

| Evidence | Classification | Reconciliation |
|---|---|---|
| S015 F015-019–F015-024 / E015-005: user defines PSMS as private game-server infrastructure, CGS as AI-character creation/governance/control, and PCM as Codex engineering continuity across accounts/sessions; projects remain independently useful and PCM is not a runtime dependency. | Explicit owner-stated project boundaries. | These are direct constraints on ecosystem interpretation. Do not treat PCM as companion memory, CGS as server management, or PSMS as the companion engine. |
| S010 F010-002 / E010-001: the reconciled CGS target retains the separation of ImAgInary Friends, CGS, PSMS and PCM; PSMS integration is optional and PCM is not a runtime companion-memory engine. | Later source-level confirmation and architecture refinement. | Confirms the S015 boundaries in the CGS architecture record. It does not prove that the optional integration or PCM implementation is complete. |
| S015 F015-021 / E015-005: PSMS–CGS integration mechanisms (descriptor, REST/local IPC, notifications, sidecar) remain candidates; neither direct database coupling nor an event bus/sidecar is established or authorized. | Explicitly open design question; assistant/model proposals remain proposals. | No integration mechanism should be promoted to a decision without a later owner approval. |
| S010 F010-034–F010-038 / E010-008: owner directs project-by-project historical reconciliation before ecosystem-wide synthesis; CICS is identified as intended conversation-ingestion/continuity system, with implementation readiness unverified. | Owner instruction and stated intended role; implementation status unresolved. | CICS must remain distinct from PCM absent explicit owner equivalence. S015's PCM scope is Codex engineering continuity; S010's CICS role is conversation ingestion/continuity. The available evidence does not establish that they are the same system or integrated. |
| S039 OB-007–OB-010 / E039-041–046: distinguish portal relationship/history from save-scoped in-game relational memory; portal AI and lore/context-filtered follower AI share recognizable identity/voice but have different context permissions. | Owner-stated product/data boundary. | This is a separate boundary inside the companion experience. It neither changes the PSMS/CGS/PCM project boundaries nor establishes that CICS/PCM owns portal memory. |

**Disposition:** S015 and S010 provide the clearest owner-grounded project responsibility boundary. S039 adds product-level separation of portal and in-game relationship/context. These boundaries are complementary; no evidence here authorizes collapsing the systems or their data scopes.

## 3. Authority, safety and adapter design

| Evidence | Classification | Reconciliation |
|---|---|---|
| S039 OD-001 and OB-004–OB-006 / E039-034–035: player-adjustable AI governance; interpretations of player motivation must remain advisory/editable; calibration is changeable; host is preferred as shared-world governance authority. | Owner selection and boundaries, with detailed contract open. | This governs player-facing AI behavior and shared-world policy direction. It does not by itself define the local controller's API, security protocol or implementation permissions. |
| S018 F018-005–F018-009 / E018-004–005: `Controls` is sole controller decision-maker; adapter is a transport boundary; typed writes and snapshots stay on the existing event-loop thread; lifecycle stages distinguish request, authorization, controller acceptance, transmission and server confirmation. | Owner-confirmed architecture plus documented lifecycle requirements. | This is the concrete FFXI controller boundary. Preserve it independently of S039's broader AI-governance direction. |
| S018 F018-008 and F018-010–F018-011: Unix socket, JSONL, frame/queue limits, peer credentials, permissions, capability discovery and package layout are proposals. | Assistant-proposed technical details. | Do not classify exact protocol values or capability discovery as owner-approved solely because they appear in the architecture note or assignment. |
| S029 F029-007–F029-011: user relays initial transport implementation and a reported deep-copy/claim-cancel refinement; assistant identifies remaining integration and response-semantics checks. | Historical reported implementation and review findings. | This is not proof of completed event-loop integration, test coverage, live behavior or current code state. The source itself leaves those checks open. |
| S029 F029-013 / E029-001: explicit prohibition on launching/restarting/signaling/attaching/injecting into or connecting to the live Hawtsforyou process/session; work is constrained to fake events and a fake send boundary. | Explicit owner safety boundary. | Retain as a hard constraint for that milestone. It is more specific than general S039 governance aspirations and must not be weakened by them. |

**Disposition:** The two authority layers are compatible but non-interchangeable: S039 describes player/host governance direction; S018/S029 define a concrete controller/transport boundary and a specific live-session safety restriction. Assistant-suggested security mechanisms remain proposals unless independently approved.

## 4. Corrections, non-equivalence and open questions

1. **S039 correction remains controlling within S039:** full-world ambition is long-term; the companion tutor is the first proof. Do not repeat the assistant's superseded interpretation.
2. **S017 target selection is historical, not automatically current:** PS3/Diablo III was explicitly selected in S017. S029 later authorizes a specific FFXI successor. The evidence inspected here does not establish a formal project-wide target-selection supersession.
3. **S010 approval is narrow:** CGS-ARCH-001 v1.1 is approved as a directional baseline; the two-companion proof demonstrates persistence/isolation, not cognition. It is not approval of the whole S039 feature landscape.
4. **S015/S010 project boundaries stand:** PSMS, CGS and PCM are separate; CICS is separately named in S010 as intended ingestion/continuity system. No equivalence or integration between PCM and CICS is established.
5. **Portal versus in-game context is a distinct product boundary:** S039's portal/follower separation does not grant either mode unrestricted access to the other's memory or context.
6. **No blanket implementation authority:** none of these sources authorizes turning all S039 proposals into the CGS roadmap or a generalized cross-game runtime.
7. **Open:** identify any later primary user turn that explicitly changes the S017 first-target selection; establish the exact current status of the FFXI successor from repository history/source/tests; verify the approved CGS-ARCH-001 v1.1 artifact and its current implementation separately; inspect the actual CICS and PCM artifacts before making readiness/integration claims.

## 5. Limits and next increment

- This pass covers selected findings from S017, S018, S029, S010, S015 and S039. It is not a comprehensive reconciliation of S001–S038.
- It relies on indexed source findings. Exact primary user turns should be checked before resolving any disputed authority claim.
- No source IDs were changed. No owner decision was inferred from assistant repetition, model consensus, implementation report or repository documentation alone.
- No project implementation, runtime, README or PROJECT_STATUS was changed.
- Next focused increment: reconcile S039's player calibration, personality/identity, relationship and memory boundaries against the explicit CGS owner decisions in S010 and the project separation in S015, distinguishing direct confirmation from adjacent but non-equivalent decisions.
