# CGS Architecture Reconciliation — Repository Evidence

**Review date:** 2026-12-22

**Target:** [CGS-ARCH-001 v1.1](CGS-ARCH-001.md), owner-approved directional baseline

**Repository revision audited:** `e952208c51feb8f343a84324306d7076231ec066` (`integration/cgs-unified`)

> **Implementation addendum · 2026-12-22:** The inventory and discrepancy matrix below record the architecture audit snapshot before the owner-authorized persistence proof. The current repository now includes the narrowly scoped implementation documented in [Two-Companion Persistence Proof](COMPANION-PERSISTENCE-PROOF.md). That proof closes only basic local persistence/isolation for identity/configuration, fixture experience records, and directional relationship records; it does not close the broader contract gaps or establish cognition, memory quality, autonomy, social intelligence, or live gameplay.

This document records repository facts and migration implications. Proposed target language is not a claim that functionality exists.

## December 30 capability inventory

Use this update with the [development checkpoint](ffxi-governed-checkpoint-2026-12-30.md). The original audit below is historical, particularly D-06, D-09 and D-11. Each result is limited to its evidence.

| Capability | Evidence and boundary |
|---|---|
| Native Trust follow | **Observed and replayed.** [R001/R002](ffxi-governed-f1.md) include 734 complete decisions and two traversals across both summon orders. Eleven other native cases remain unrun. |
| Isolated Trust adapter | **Observed and replayed.** [R003](ffxi-governed-f1.md) covered File, Columns, Arc, Close, Spread, Roles and return to Native with two Trusts. No general PC route control, combat formation or production deployment. |
| Local integrated governance | **Experimental with verified outcomes.** [Engine](../compainion_cognition/runtime.py), [formation policy](../compainion_cognition/formation.py) and [map 05](local-cognition-f1.md) constrain Nomic proposals by context, policy, freshness and resources. Scout remained advisory. SmolLM2 selected bounded replies. Both revised Guard submissions met the send deadline and settled. |
| Private voice | **Experimental with one verified outcome.** [Map 06](voice-f1.md) required an explicit click for Spread. The default desktop only previews. Direct addressing does not grant execution. Direct speech-only execution remains absent. |
| Retrieval and inference placement | **Synthetic.** Example ranking, small owner-filtered fixtures and XPS comparison have measurements. No remote gameplay, persistent learning, game-knowledge RAG or general language qualification. |
| PC and WHM | **Separate controller.** The [302-row catalog](whm-capability-inventory.csv) still has only the Cure binding. Trust layouts add no spell bindings. [Persistence](COMPANION-PERSISTENCE-PROOF.md) covers fixture records independently of the trial ledger. |
| Operator interface | **Experimental.** The [controller rehearsal and inventory](command-center.md) cover a virtual SDL gamepad, isolated GTK interface, eight categories and six simulated presets. A [physical Edge rehearsal](desktop-controller-acceptance.md) passed. Shared-input isolation, game overlay, Gamescope and server acceptance are open. |
| Supervisory policy | [Behavior, execution, knowledge and communication](command-center-governance.md) have separate locations. Dispositions exist in configuration. Runtime policy changes, synchronized conversation and knowledge retrieval are disabled. |

## 1. Evidence and authority

### Available source material

- Owner-provided CGS-ARCH-001 v1.0 and CGS Second Engineering Pass in the conversation that initiated this review.
- User/assistant exports under [`extracted_chats/`](../extracted_chats/). In particular, [Design AI Companions](../extracted_chats/Design%20AI%20Companions__6b26e401-c710-83e8-9b76-c73599ddcab7.md) identifies its scope as human-visible turns on the active branch and labels `## User` and `## Assistant`; only user turns establish user requirements. The [conceptual Game Substrate export](../extracted_chats/conceptual%20design%20for%20game%20substrate_69fe719e-8888-83e8-b2f3-899eb7f2bb15.md) also includes both roles and is not uniformly owner-approved design.
- Current source, tests, checkpoint documentation, and local Git history.
- Owner-supplied summaries of reviews by Qwen3, Gemini 3 Flash, Grok 4.1 Fast, and Claude Haiku 4.5.

Standalone full-text reports from all four models were not available in the inspected repository/session materials. This review evaluates only their supplied summaries. Assistant-written historical proposals are retained as proposal evidence, not promoted to approved decisions. The explicit later user boundary—PSMS manages environments and CGS owns companions—takes precedence over older assistant-authored diagrams that placed companion registries in PSMS.

### Repository baseline

- Branch: `integration/cgs-unified`; HEAD `e952208c51feb8f343a84324306d7076231ec066`; upstream `origin/integration/cgs-unified`.
- Before this task, no tracked changes were present. The following untracked Python cache directories were already present and preserved: root, capability, configuration, control, and test `__pycache__` directories.
- Worktrees: canonical unified checkout; `/tmp/cgs-trust-resumption-20261222` at `db3af11`; two missing/prunable worktree paths recorded for recovery-review and Trust-research branches. No worktree was removed.
- `64a1e37` merges Fields of Valor; Trust `db3af11` and Fields of Valor `e7df928` are ancestors of current HEAD. Trust and Fields of Valor work remain integrated. Main is not the active branch.
- Baseline reproduced with `.venv/bin/python -B -m pytest -q -p no:cacheprovider` and `PYTHONDONTWRITEBYTECODE=1`: **213 passed, 1 skipped, 236 subtests passed**. The single skip is `NativeProbeTest.test_roam_calls_and_capture`, gated on `LSB_SOURCE`; the variable was unset. The first run inside the sandbox had 16 Unix-socket bind failures due to the sandbox boundary; the same suite passed outside the sandbox. The successful run disabled bytecode and pytest cache creation. No code changes were made.
- The current status checkpoint’s 214 collected = 213 passed + 1 skipped is reproduced. The skip reason is now identified. No test here validates live Trust formation, FFXIV, persistent companion identity, memory, relationships, or inference.

### Four review summaries reconciled to code

The table uses only the owner-provided summaries; full provider reports were unavailable.

| Review | Main recommendations in supplied summary | Repository result and disposition |
|---|---|---|
| **Gemini 3 Flash** | Shared inference, separate identities, tiered cognition, portable experience, PSMS telemetry, tactical/ghost formations. | Identity/configuration is an in-memory seed; inference and cognition tiers are absent; no PSMS telemetry interface exists. Formation is offline and advisory. Preserve independence and defer inference/telemetry until contracts and demand exist. |
| **Qwen3** | Shared Inference Pod, Companion Pods, digital person files, append-only experience journals, tactical intent negotiation, portable identity. | No pods or persistent person files. Current `EventJournal` is bounded/volatile; diagnostics are not memory. Capability and formation structures are reusable, but commitment/negotiation are absent. Prefer in-process contracts and CGS-owned memory; no distributed architecture yet. |
| **Grok 4.1 Fast** | Individual versus collective intelligence, reuse of controller/formation, capability negotiation, ephemeral social contracts, shared inference, relationship development from experiences, PCM task segmentation. | Existing controller and formation are real but separate: one deterministic FFXI controller and offline/advisory formation. Capability negotiation and contracts are absent. PCM task segmentation remains an independent PCM task, not a CGS subsystem. |
| **Claude Haiku 4.5** | Separate skill/personality/decision, configurable autonomy, shared tactical context, context-sensitive formations, graceful degradation, evidence-driven development. | Capability vs profile separation has partial data-model foundations; autonomy and cognition are absent. Formation accepts preferences but has no tested graceful degradation or live navigation. Keep evidence levels explicit and add governance before execution expansion. |

These are reviewer recommendations, not owner decisions. The owner-provided product vision and boundaries govern v1.1; where the summaries suggest broader runtime infrastructure, this audit defers it pending evidence.

## 2. Implementation inventory

| Area | Evidence | Classification and limit |
|---|---|---|
| Deterministic FFXI controller | `psms_ffxi_control_v1.py`; `tests/control/test_companion_gameplay.py`, `test_cast_timing.py` | Implemented; offline tested. User-reported/live historical observations are revision-bounded. This remains the only current gameplay controller. |
| Local control API | `compainion_control/protocol.py`, `server.py`, `ffxi.py`, `cli.py`; `tests/control/` | Implemented; offline protocol, queue, lifecycle, and socket tests passed in the reproduced suite. FFXI-specific, narrow allowlist; not a general cross-game action system. |
| Capability contracts and WHM | `compainion_capabilities/model.py`, `ffxi/{extract,resolve,matrix,observations,white_mage}.py`, `docs/whm-capability-inventory.csv`; `tests/capabilities/` | Implemented and offline tested as a read-only evaluator. Pinned 302-row WHM route; not a general action dispatcher. Catalog presence does not prove character availability or action success. |
| Companion identity/configuration | `compainion_config/model.py`, `panel.py`, `overlay.py`; `tests/configuration/test_model.py` | In-memory prototype and offline tested. Stable ID can be constructed, but default construction makes a new UUID; no save/load or persistence. |
| Formation | `tools/formation.py`; `tests/test_formation.py` | Offline geometry/configuration prototype, synthetic tests. No game access or movement execution. |
| Formation replay | `tools/formation_replay.py`; `tests/test_formation_replay.py` | Offline ownership/evidence replay, synthetic tests. Not a multi-actor runtime executor. |
| Operational journal | `compainion_control/journal.py` | Implemented bounded in-memory event journal and health tracking. Volatile and operational, not durable companion memory. |
| Cure capture/shadow | `compainion_capabilities/ffxi/live.py`, `shadow.py`; `tests/capabilities/test_live_capture.py`, `test_shadow.py`; ignored local files in `generated/` | Sanitized diagnostic capture/replay, disabled unless launched with capture configuration. Diagnostic evidence only; not autobiographical memory. |
| Trust/native research | `docs/ffxi-trust-*`, `docs/ffxi-controller-traceability.md`, `tools/native_trust/`, `tests/test_native_trust_*.py` | Source analysis, opt-in synthetic/native probe, and unrun live validation worksheet. The single skipped native C++ test needs `LSB_SOURCE`. F1 has zero qualifying live trials; 12 native validation cases await isolated-environment evidence. |
| Fields of Valor | `compainion_control/ffxi_events.py`, controller event handling in `psms_ffxi_control_v1.py`, `tests/control/test_fields_of_valor.py` | Integrated offline-tested manual interaction and repeat-selection flow. Event/registration confirmation, timeout, and live recovery remain open per project checkpoint. |
| FFXIV/other games, persistent social systems, cognition, model serving | No corresponding active modules or tests identified | Missing. Historical discussion and model-review proposals do not establish implementation. |

## 3. Seven-contract mapping

| Contract | Existing implementation and reusable components | Missing functionality / conflict | Dependency and migration recommendation | Validation gate |
|---|---|---|---|---|
| **1. Companion Identity** | `CompanionIdentity` in `compainion_config/model.py` separates companion ID/name from FFXI character/account. In-memory config UI and model tests provide a seed. | No durable store, creator/ownership provenance, version migration, purpose/charter history, embodiment links, or recovery. Default UUID creation alone is not persistent identity. | After owner approval, add a CGS-owned save/load layer around the existing value object. Keep game account/character IDs as embodiment references. Version schema and preserve current constructor/UI behavior through an explicit migration. | Offline create two identities, save/load/restart, stable IDs, independent config; test malformed/versioned data and recovery. No game required. |
| **2. Personality and Motivation** | Configuration traits/disposition in `compainion_config/model.py`; `Tactics` and formation `Preference` in capability/formation models. | No motivation/goals, user preference provenance, learned tendency, purpose charter, or connection between identity configuration and behavior. Tactical role/preferences can be confused with personality unless explicitly separated. | Retain configuration fields as an initial personality/preferences input, not a complete personality engine. Add separate versioned types for personality, configured preferences, goals/motivation, temporary state, and learned tendencies. Make influence rules explicit. | Offline invariant tests proving role/capability do not mutate personality; configured preference wins/combines only by documented policy; learned tendency retains evidence reference. |
| **3. Experience and Memory** | `EventJournal`, request IDs/outcome stages, FFXI event handling, sanitized `CureCapture` and shadow replay. | Journal is bounded/volatile; captures are diagnostics. No durable experience journal, interpretation, episodic/semantic memory, retrieval, reflection, decision-memory references, deletion, or retention policy. Raw diagnostic rows are not safe memory input. | Keep operational logs and capture unchanged. Add a separate CGS experience record/projection only after identity and privacy decisions. Ingest selected, attributable events; never auto-promote raw telemetry. Design append-while-retained plus correction/deletion semantics. No PCM dependency. | Offline synthetic experience fixture, provenance chain, duplicate handling, restart/recovery, projection regeneration, memory cited by a later test decision, deletion/correction semantics demonstrated. |
| **4. Relationships** | No persistent relationship module. Some FFXI party/target state and formation peer preferences exist but are tactical/session state. | No directional perspective, relationship dimensions/history, shared event references, expectation, or development effects. Tactical roster/contract data must not be treated as relationship. | New CGS-owned relationship model depending on stable identities and selected experience records. Keep values separate (trust, familiarity, affection, etc.). Encode creator safeguards in governance/product policy, not relationship facts. | Offline two-person test with independent directional histories, distinct dimensions, cited experiences, and no cross-write. Owner approves value semantics and safeguard policy first. |
| **5. Autonomy and Governance** | FFXI controller safety/freshness/target/resource gates; protocol allowlist; request state and server-confirmation distinctions. | No general per-companion/activity autonomy policy, spending/offline policy, social-contract permissions, or creator governance service. Current controller permissions are operational FFXI constraints, not a product-wide autonomy model. | Keep controller validation authoritative. Add policy decision interface that returns allow/deny/approval-required plus provenance; execution adapters still revalidate. Order governance above preference, model, and collective proposal. | Offline matrix across prohibited/approval/negotiated/autonomous activities and stale/unknown capabilities; assert no policy path bypasses controller. Live tests only after separate authorization. |
| **6. Cognition** | Deterministic `Controls`; resolver; typed local requests; event provenance. | No model runtime, independent cognition contexts, goals, decision provenance across companions, reflection, or reasoned disagreement. The deterministic controller must not be relabeled as a cognitive agent. | Preserve `Controls`. Later add a model-independent decision interface receiving isolated context and emitting a typed proposal with cited inputs; deterministic policy and game controller authorize execution. No specific LLM/runtime selected. | Offline multi-identity context-isolation and deterministic-policy tests first; if inference later approved, measure leakage, provenance and latency with isolated prompts. |
| **7. World and Embodiment** | FFXI-specific controller, capability catalog/resolver, account/character/session observations, Trust evidence, and local control API. | No universal embodiment contract, adapter registry, FFXIV adapter, cross-game identity binding, portability rules, or PSMS descriptor. FFXI packet and role semantics cannot be universalized. | Define a thin game-neutral environment/embodiment interface; preserve FFXI implementation behind an adapter boundary incrementally. Keep world-specific state and evidence local. PSMS integration optional and metadata-only, with no direct DB sharing. | Contract fixtures with FFXI and a synthetic second-game model; unsupported/unknown fields remain explicit. Do not claim FFXIV until a separately implemented and validated adapter exists. |

## 4. Priority discrepancy register

Severity is architectural priority, not a defect in current code. **Owner approval** means engineering cannot settle product semantics alone.

| ID | Severity | Current evidence vs. target | Recommended resolution | Dependencies | Approval? |
|---|---|---|---|---|---|
| D-01 | Critical | CGS is a single-game prototype; target describes persistent social companions. | Keep current scope honest; implement a small persistence proof before cognition infrastructure. | Identity contract | Yes: v1.1 target approval |
| D-02 | Critical | Identity/configuration are in-memory; target requires independent persistent identity. | Add versioned CGS save/load and two-identity restart test. | Identity/ownership and deletion policy | Yes: ownership, portability, deletion |
| D-03 | High | Operational journal and Cure captures are not durable memory. | Define evidence → experience → interpretation → memory projection boundary. | Identity and retention decisions | Yes: retention/privacy/correction/deletion |
| D-04 | High | Relationship system absent. | Add directed, multi-dimension relationship model only after identity/memory contracts. | Identity, experience | Yes: dimensions, safeguards, portability |
| D-05 | High | Current controller safety is not general autonomy/governance. | Add policy interface separately from technical eligibility and willingness. | Identity, capability, motivation | Yes: autonomy/refusal/offline scope |
| D-06 | High | No cognition runtime; `Controls` is deterministic. | Add proposal interface only after persistent, isolated contexts; retain deterministic execution. | Identity, memory, governance | Yes: scope of autonomous decisions |
| D-07 | High | Preference, role, motivation, and learned tendency are not yet separate connected models. | Define distinct types and influence provenance; never fold tactical preference into motivation. | Personality/motivation contract | Yes: allowed evolution and purpose |
| D-08 | High | FFXI-only embodiment; no FFXIV or cross-game adapter. | Define neutral embodiment contract, then implement adapter incrementally. | Identity and world contracts | Yes: portability and simultaneous worlds |
| D-09 | High | Formation is advisory/offline; no multi-companion contracts or route execution. | Continue offline replay; do not add dispatch or broker. | Capability, governance, formation evidence | Yes before live control |
| D-10 | High | Zero qualifying F1 live trials; native cases unrun. | Keep formation and Trust claims bounded; isolated validation remains a separate gate. | Test environment and authorized evidence | Yes: live trial authorization |
| D-11 | Medium | Shared inference proposed, but no runtime or measured need. | Defer until independent contexts exist; compare serial and batch using an approved runtime. | Cognition contract and hardware budget | Yes: runtime/privacy/resource budget |
| D-12 | Medium | Full model review reports are not in available source set. | Preserve this evidence gap; request source reports if exact claim attribution is needed. | Source availability | Yes only if fuller audit is required |
| D-13 | Medium | Offline schedule/time and simultaneous embodiment semantics unresolved. | Define time, concurrency, and offline scope before scheduling implementation. | Identity/world/autonomy | Yes |

## 5. Preserve existing engineering

| Existing component | Disposition | Reason / boundary |
|---|---|---|
| Deterministic `Controls` and event loop | **Retain unchanged** for current controller work | Existing gameplay authority and safety gates. New cognition supplies proposals only; do not move controller ownership. |
| Local control API | **Retain with interface extension only when a real consumer exists** | Typed allowlist and event-loop ownership are valuable. Do not broaden to shell/general actions or expose raw packets. |
| Capability catalog/resolver | **Retain and extend at neutral boundaries** | Provenance and unknown handling are useful. Keep WHM/native capability source-specific; add intent projection separately. |
| Formation planner/replay | **Retain as offline/advisory** | Strong synthetic ownership/revision/freshness checks; no live movement claim. |
| EventJournal | **Retain unchanged as operational journal** | Bounded process-local semantics suit runtime audit. Do not make it companion memory. |
| CureCapture/shadow replay | **Retain unchanged as sanitized diagnostics** | One-way capture/offline replay is a useful evidence pattern, not autobiographical memory. |
| Trust research and F1 tools | **Retain and continue validation separately** | Source/build evidence has value; live case remains unrun. Preserve current authorization and isolation boundary. |
| Fields of Valor interaction | **Retain** | Merged and offline-tested; preserve open live confirmation and recovery limitations. |
| Existing tests and fixtures | **Retain** | Add architecture tests alongside existing suites; do not replace fixture evidence with unqualified summaries. |
| Legacy controller iterations and old proposals | **Defer or retain as history** | Do not delete/rewrite; they are not current implementation authority. |

## 6. Required validation levels

1. **Static/contract validation:** schemas, migrations, provenance, ownership and dependency rules.
2. **Offline component tests:** deterministic policy, memory projection, relationship directionality, context isolation, failure and recovery.
3. **Synthetic integration tests:** multiple companion identities and a synthetic world adapter; no live server.
4. **Authorized live validation:** only for a specific revision/environment with test accounts, isolated data, documented risk, and recorded outcomes. Existing historical live observations are revision-bounded.

Passing offline tests does not establish live capability. The reproduced suite is a code baseline, not proof of the target architecture.
