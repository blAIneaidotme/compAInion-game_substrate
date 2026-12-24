# Cross-source authority reconciliation 002

**Checkpoint:** 2026-12-23
**Scope:** Reconcile S039 portal/game relationship and context boundaries against S010 transfer-continuity and privacy decisions, S015 project boundaries, and the current CGS persistence implementation.
**Repository revision examined:** `684f11980d31ce11fb8d12e18c695fcd4bd05830` (`main`; this reconciliation branch is based on that revision).
**Authority rule:** Original user turns establish owner evidence. Later project documents and code establish what is recorded or implemented, not independent owner approval. Tests listed below exist; they were not executed in this increment.

## Findings

### CSA-002-001 — Transfer continuity and save-scoped in-game relationship state are different scopes with an unresolved boundary

- **Source evidence:** In the S010 transcript, the user says a transferred companion should have an option to reset context for the new user, but “by default it should be remembered” (`extracted_chats/blaineaidotme/CGS Architecture Assessment_6b2add21-6578-83e8-aa53-c15ad02a807c.md:4977-4981`). S010's episode records this as owner-confirmed L-06, full individual continuity by default with optional fresh context and privacy restrictions (`reconciliation/episodes/S010.md`, F010-007). In S039, the user proposes a detached portal relationship whose context is remembered and says “relational memory in games is only attached to the save” (`extracted_chats/conceptual design for game substrate_69fe719e-8888-83e8-b2f3-899eb7f2bb15.md:14763-14765`; `reconciliation/synthesis/S039_OWNER_DIRECTION_REGISTER.md`, OB-007/OB-010).
- **Authority classification:** S010 contains an explicit owner direction about companion transfer. S039 contains an owner-stated product boundary about portal versus in-game relational context. Neither source specifies whether a save-scoped relationship is part of the transferable individual continuity, remains with a save, is copied, or requires a separate choice.
- **Reconciliation classification:** **Owner decision required**; possible scope conflict, not a confirmed contradiction. Treating these statements as contradictory would assume a transfer/save relationship not defined in the source. Treating them as automatically aligned would make the same unsupported assumption.
- **Current documentation:** `docs/COMPANION-DATA-LIFECYCLE-POLICY.md` describes transfer as preserving “full eligible continuity” and includes relationships in the transfer record (`:262`, `:277-278`). It also states detailed transfer permissions and related policy remain owner decisions (`:312`). This is a documented proposed contract that does not yet distinguish portal relationship history from save-scoped in-game relational memory.
- **Implementation evidence:** `compainion_config/persistence.py` defines `RelationshipRecord` and stores directional `(source_companion_id, target_companion_id)` records; `CompanionStore.save_relationship` and `get_relationship` do not accept a game/save identifier (`:253-276`, `:606-646`). `docs/COMPANION-PERSISTENCE-PROOF.md` limits the proof to minimal directional relationship persistence and explicitly excludes relationship evolution. This verifies record persistence in the inspected source, not save scoping, transfer behavior, runtime correctness, or relationship semantics.
- **Impact:** The owner direction in S039 is not represented by an explicit save boundary in the inspected relationship record API. The lifecycle transfer document's broad “full eligible continuity” language can be read to include relationship records without defining which scope transfers. No conclusion is made about user-visible runtime behavior.
- **Recommended next action:** Preserve both owner directions. Add an explicit decision-register question for relationship transfer scope and distinguish portal, individual companion, save, and relationship-history continuity in any later approved lifecycle contract. Do not change implementation from this finding alone.

### CSA-002-002 — Persistent identity/profile proof does not establish S039 calibration or personality behavior

- **Source evidence:** S039 OB-004 and OB-005 record editable player interpretation and changeable calibration. The original S039 conversation at line 9533 proposes a player setup to explain adjustable settings and cross-game behavioral effects; the register correctly leaves setting taxonomy and implementation unspecified. S010 F010-025 records voice/identity integration as a direction, and S010 F010-027 distinguishes interest, competency, and situational preference.
- **Implementation evidence:** `compainion_config/model.py` defines `CompanionIdentity` and editable `CompanionConfiguration` fields. The persistence proof records configuration/preferences and motivation fields, while explicitly disclaiming cognition and personality development (`docs/COMPANION-PERSISTENCE-PROOF.md`, Purpose and Data model). `docs/REPOSITORY-ARCHITECTURE-RECONCILIATION.md` identifies missing motivation/goals, provenance for user preference, learned tendency, and behavior connection (section “Personality and Motivation”).
- **Classification:** **Confirmed alignment** for keeping identity/configuration concepts distinguishable in the documented prototype boundary; **implementation gap** for S039's player calibration workflow and resulting behavior, which are not established by these data structures. A configuration model is not evidence that calibration UX, continuous recalibration, or behavior adaptation works.
- **Recommended next action:** During a later implementation traceability increment, map each approved calibration direction to a documented contract and identify tests or runtime evidence. Keep S039's proposed setup details out of the approved contract until authority is reconciled.

### CSA-002-003 — Project separation is confirmed; no PCM/CICS dependency follows from these continuity concepts

- **Source evidence:** S015 episode findings F015-019–F015-024 define PSMS, CGS, and PCM as distinct responsibilities and state that the projects should remain independently useful. S010 F010-033–F010-038 separately identifies CICS as an intended conversation-ingestion/continuity system and requires project-by-project reconciliation before ecosystem synthesis. S039's portal/game relationship distinction concerns CGS product context.
- **Classification:** **Confirmed alignment** across the inspected source records on keeping project responsibilities distinct. No source evidence establishes that CICS is PCM, that either owns in-game companion memory, or that a cross-repository interface is approved.
- **Current implementation evidence:** This increment inspected CGS's relationship persistence types and documentation only. It did not inspect CICS implementation. Therefore no cross-project runtime dependency or integration is verified.
- **Recommended next action:** Keep CICS and PCM outside CGS relationship-memory implementation claims. Any future integration claim needs an explicit interface and primary evidence from both projects.

## Missing and non-verified evidence

- No owner decision resolves whether save-scoped relationship state follows a companion during transfer or remains save-bound.
- No transfer API or save identifier was found in the inspected relationship-record signature; this bounded search is not a proof that no related behavior exists elsewhere.
- The configuration and persistence tests exist (`tests/configuration/test_persistence.py`, including directional relationship checks); they were not executed here.
- No runtime behavior for calibration, transfer, portal separation, or save-scoped relationship isolation was observed.
- S039's source episode and raw-export fidelity work remain subject to their existing progress status; this increment used the indexed exact Markdown user turn and existing S039 authority register.

## Next focused increment

Continue S039 cross-source reconciliation by tracing owner-approved identity, memory, privacy, and calibration directions into current CGS architecture/policy documents and implementation records. Start with the decision register and source-to-implementation matrix; do not modify application code or treat proposed policy text as owner authorization.
