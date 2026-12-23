# Companion Data Lifecycle and Ownership Policy

**Document:** CGS-DATA-001
**Version:** 0.3 — final owner-decision reconciliation; proposed for approval
**Date:** December 22, 2026
**Status:** Selected owner directions are confirmed as marked; this policy remains proposed and unapproved
**Architecture authority:** [CGS-ARCH-001 v1.1](CGS-ARCH-001.md), owner-approved directional baseline

## 1. Purpose and guardrails

This proposal addresses who controls companion data, how records remain correctable, and how continuity can coexist with deletion and portability. It is written before CGS implements autobiographical memory, projections, retrieval, or cognition. Each register entry distinguishes explicit owner-confirmed direction, owner-directed but unresolved details, proposed recommendations, and unresolved owner choices. Agreement to reconcile this document is not approval of every recommendation. This document does not change the authority or approval status of CGS-ARCH-001 v1.1.

“Ownership” here means logical stewardship and control inside CGS, not a legal conclusion. Authorship, data-subject interests, creator authority, platform custody, and export rights may differ. A provenance or verification label is an assertion recorded by a producer; the current store does not independently establish that the asserted event occurred.

## 2. Actual implementation boundary

The current `CompanionStore` in `../compainion_config/persistence.py` uses local SQLite schema v2. It persists companion profiles, independently owned experience records, and directional relationship records. Experience provenance has five classes, separate verification status, source references, timestamps/confidence, fixture classification, and same-companion supersession links. SQLite foreign keys and `check_integrity()` cover structural, referential, schema-version, and record-decoding checks. A v1-to-v2 migration is tested.

The implementation has no retention setting, expiry, delete operation, export/import, backup/restore, encryption, replica, search index, or autobiographical memory projection. Records persist while the database persists. No current function propagates a deletion or correction to derived data because no derived data exists. Integrity checking detects issues but does not repair or recover records.

## 3. Data lifecycle and ownership matrix

The following is a **proposed logical model**, not an approved ownership policy. “Companion-associated” means data concerns an individual companion; it does not by itself grant that companion, creator, or CGS unlimited control.

| Data category | Creation and proposed steward | Modify/correct | Deletion request and effect | Export / transfer | Retention and recovery needs |
|---|---|---|---|---|---|
| **Companion identity** | Created by a creator through CGS; stable identity is companion-associated and CGS-stewarded. | Creator may change presentation/configuration fields through versioned edits; stable ID changes only through an explicit identity migration. | Creator, companion, or account administrator authority is unresolved. Retiring a companion may deactivate it first; full deletion must define dependent records. | Identity and allowed configuration should be portable without assuming game account ownership. Import must preserve origin and avoid ID collision. | Keep while active under an owner-approved lifecycle. Backup must preserve identity references or restore dependents consistently. |
| **Creator-configured personality and purpose** | Authored by current or previous creator; CGS records author, scope, and versions. | Creator can revise; changes do not change stable identity. Companion-developed tendencies must not overwrite creator settings. | Creator may request removal of their authored content; effects on companion continuity and other creators remain policy questions. | Export distinguishes creator-authored settings from companion-developed state. Transfer does not create a new identity; previous-creator private details remain access-filtered. | Keep current settings and the provenance needed to explain changes under approved category retention. |
| **Creator-provided preferences** | Authored by creator and scoped to creator, companion, activity, or world. | Creator corrects; companion may propose changes only if a later policy permits. | Delete the preference and decide whether dependent plans or memories are invalidated. | Export selectively; a transfer should not silently expose private creator preferences. | Store only while needed for current behavior or history. Current system stores a small profile JSON object, with no lifecycle metadata. |
| **Companion-generated experiences** | CGS records participation/exposure claims for one companion. Companion continuity is the default transfer direction; CGS is custodian. | Preserve source claim; corrections append a superseding record. A changed belief does not rewrite the experience record. | A scoped deletion request must consider controlled derivatives/copies. One companion cannot automatically erase another companion’s independently owned experience. | Full individual continuity is the transfer default, subject to privacy restrictions; export preserves provenance, verification, and correction links. | Category-specific retention; never convert ordinary diagnostic logs to experiences automatically. |
| **Observed events and source evidence** | Originates in game, sensor, user, or system; CGS may hold a referenced or copied observation. Source owner may differ from companion. | Correct at source where possible; CGS records a correction or source change without silently rewriting prior evidence. | Source deletion should invalidate or recompute dependent projections. It does not automatically authorize deleting a different participant’s independent record. | Export only when the source’s privacy/permission scope allows; include source identity and handling limits. | Keep only as long as needed to support an authorized experience or policy-required audit. EventJournal/CureCapture remain operational diagnostics, not default memories. |
| **Companion interpretations and memories** | Future companion-generated derivative, with explicit source IDs, model/provider provenance, and separate interpretation from observation. Not implemented. | A companion's current belief can change while the experience remains. Preserve prior interpretation/version lineage only under approved retention and privacy policy. | Invalidate dependent memories, recompute from remaining evidence, remove unsupported projections, and review cross-companion effects. | Full continuity is the default on transfer, with confidential creator/third-party content excluded from ordinary disclosure. Export distinguishes experience from belief. | Keep projections source-linked and rebuildable; historical retention is distinct from active retrieval context. |
| **Directional relationship records** | Each companion has its own perspective; CGS stores separate A→B and B→A records. | A record’s owner corrects their perspective; an update must not overwrite the other direction. | A may request action on A→B without automatically deleting B→A. Shared/private content and dependent memories require review. | A transfer preserves the transferred companion's eligible relationship history by default, subject to privacy restrictions; it does not disclose the other party's private records. | Category-specific retention, directionally independent. Ending a relationship does not automatically delete history. |
| **Game embodiment and progression** | A game adapter/observed game provides game-specific character and progression facts; account operator controls the account. PSMS manages infrastructure, not companion identity. | Corrections should cite game/source evidence. Companion identity must not be rewritten when an embodiment changes. | Delete an embodiment link separately from universal identity; credentials and game account data follow their own owner/security rules. | Export only portable, permitted state. Never include credentials. Unsupported cross-game mappings remain explicit. | Source-world progression may be retained or detached under game/account policy; backups must not couple CGS identity to PSMS databases. |
| **Derived knowledge and indexes** | Future projections, search indexes, summaries, or embeddings are produced by CGS from referenced sources. Not implemented. | Rebuild from current source versions; record projection version and dependency set. | Invalidate/recompute dependent artifacts when a source is corrected/deleted. Include caches, embeddings, and queued jobs in deletion scope. | Export only with source lineage and approved data scope. Treat imported derivatives as unverified until reconciled. | Prefer rebuildable artifacts. Retention can be shorter than source history. No vector/index system exists today. |
| **Exports and backups** | Created by CGS or an authorized user as copies; recipient becomes a separate custodian. | A later export is a new snapshot, not an edit that silently mutates a prior copy. | CGS can delete copies it controls and can notify recipients; it cannot promise removal from uncontrolled copies. Backup restoration must be deletion-aware. | Structured machine-readable export with human-readable views is owner direction; selective scope, provenance, integrity metadata, and staged conflict review are recommended. | Backups are required before dependable long-term memory deployment. Retention/encryption schedule remains undecided; restore must not silently resurrect deleted data. |

### Identity, configuration, experience, belief, and context

Changing personality, purpose, preferences, creator settings, or embodiment does not silently create a new companion identity. Identity is the continuity anchor; these other records are versioned attributes or links.

Keep four knowledge states distinct:

1. **Event/source claim:** what the source says happened, with provenance and verification state.
2. **Experience:** what this companion participated in, directly observed, or was told. Another companion's record of the same event remains separate.
3. **Belief/interpretation:** what the companion currently believes happened or what it thinks the experience meant. This may change without erasing the experience.
4. **Active context:** what is selected for current retrieval or interaction. Historical retention does not imply active retrieval or permission to disclose.

### Context and historical recall states

| State | Meaning | What it does not mean |
|---|---|---|
| **Historical retention** | Information remains stored under its category retention rule. | It is not automatically active, retrieved, disclosed, or permanent. |
| **Active-context exclusion** | A context reset/fresh-context preference excludes selected history from ordinary retrieval and interaction. | It is not archival, deletion, a new identity, or a personality reset. |
| **Authorized historical recall** | An authorized actor/process selectively retrieves eligible history after checking transfer, privacy, and purpose permissions. | It does not override a fresh-context preference, reveal creator-private content, or bypass third-party restrictions. |
| **Permanent deletion** | Eligible records and controlled derivatives are removed according to the approved deletion workflow and its stated scope. | It is not guaranteed removal from uncontrolled exports or unexpired backups unless separately verified. |

Context reset must not automatically erase personality development or create a new companion identity. An authorized actor can reverse the exclusion, subject to current privacy permissions. A new creator's fresh-context preference is respected for ordinary interaction; any later historical recall must be specifically authorized and privacy-filtered. Restoring context never grants disclosure permission by itself. Historical archival is a separate storage/access state and may coexist with active-context exclusion.

### Confirmed owner direction for transfer continuity

Full individual continuity is the default when a companion transfers to a new creator: stable identity, personality and development, experiences and eligible memories, learned preferences, relationship history, history with prior creators, and established individual characteristics ordinarily remain. A new creator must have an explicit fresh-context option. Privacy restrictions still apply: continuity does not authorize disclosure of confidential prior-creator details or unrelated third-party information.

Illustrative product behavior: after transfer, the companion may recognize that a Skyrim event resembles a funny mistake it experienced with a previous player in another game and make an appropriate comparison, while omitting private or unrelated details. This is a product requirement for continuity, not hardcoded dialogue or a current capability.

Example tone only: “OMG, you just pulled the same stupid move my previous user made. Only he fumbled WAY worse, haha!” The product requirement is cross-user/cross-game recognition with privacy-aware disclosure; the sentence is not a template or scripted line.

## 4. Proposed historical privacy classifications

These are CGS handling labels, not legal ownership categories or legal determinations. A record may have multiple labels and labels must be reviewed when context changes. They are separate from the five provenance classes (`direct_participation`, `direct_observation`, etc.): provenance answers how information arose; privacy classification guides where it may be retained, retrieved, disclosed, transferred, and exported.

| Privacy classification | Stewardship considerations | Default transfer behavior | Ordinary retrieval | Disclosure restrictions | Export | Deletion implications | Required provenance |
|---|---|---|---|---|---|---|---|
| **Shareable experiences** | Companion-associated experience, with CGS custody and source/participant interests still recorded. “Shareable” is a handling label, not a claim that every participant consented to publication. | Retain through transfer by default if eligible. A fresh-context request can exclude it from ordinary context without deleting it. | Available when relevant under the companion's active-context settings. | May be discussed naturally, including ordinary humorous shared experience, without exposing unrelated private facts. | Include selectively with source, companion, and context provenance; apply requested export scope. | Apply source retention/deletion rules and invalidate dependent projections when deleted. | Experience ID, owner, event/session, provenance class, source identity if known, timestamps/confidence, verification, privacy label and label authority. |
| **Shared personal history** | Each companion's record is independent; other people may be subjects or contributors. No single participant automatically owns all perspectives. | Preserve the transferred companion's eligible perspective by default; retain counterpart visibility restrictions. | The companion may retrieve its perspective if relevant; counterpart records remain isolated. | Share only details allowed for the current audience and relationship context. | Export the companion-owned direction only, with third-party filtering and provenance. | One party's deletion request does not erase another's record; review shared-source and projection dependencies. | Each owner's record ID plus participant/source references, provenance, permissions/consent where applicable, and correction lineage. |
| **Creator-private information** | Creator-authored or creator-subject private content; creator privacy interests and companion continuity both matter. This does not label all previous-creator experiences private. | Full continuity remains the default for eligible history. Private details stay restricted from the new creator's ordinary retrieval and export unless an approved permission permits them. Non-private experience and companion development are not erased by this label. | Excluded from ordinary context after transfer unless a specific access rule permits selective recall. | Never disclose unrelated private conversations or personal facts merely to preserve continuity. A privacy filter must not erase the whole relationship/history. | Exclude by default or export only under a specifically authorized scope; preserve a non-revealing provenance reference where allowed. | Source deletion or creator request triggers dependency review; remove controlled copies/derivatives within approved scope and report limits. | Author/subject, private scope, source, audience/consent basis where applicable, provenance class, and dependency IDs. |
| **Third-party confidential information** | Third party may be the data subject; CGS and companion are custodians of a record, not automatic owners of its disclosure rights. | Exclude confidential detail from transferred active context by default; preserve only if retention and transfer permissions allow. | Retrieve only when necessary and authorized for the purpose; otherwise suppress or redact. | No unrelated third-party confidential detail in dialogue or export. | Exclude or redact by default; disclose only with applicable authorization. | Handle source/subject requests and dependent projections; don't transfer another person's independent record through a companion export. | Source/subject identity where lawful and necessary, confidence, access/consent basis, provenance, privacy label, and dependency references. |
| **Companion interpretations** | Companion-associated perspectives and beliefs, attributed to the companion; may still contain creator or third-party information and inherit their restrictions. | Preserve eligible interpretation history and personality development through transfer; fresh context can exclude it from ordinary use. | Current/relevant interpretation may be retrieved separately from source experience. | Present as a perspective or belief, not verified fact; apply all inherited privacy restrictions. | Export with source dependencies, version, confidence, and explicit interpretation label. | Recompute/invalidate based on source correction/deletion. Remove unsupported projections; don't retain deleted private content as a paraphrase. | Interpretation ID, companion, source IDs, model/provider or author provenance, version/time, confidence, privacy labels, and derivation edges. |

Privacy filtering should operate at the smallest practical claim/detail level. A private detail can be withheld while a non-private ordinary experience and the companion's broader personality/history remain. If a privacy decision cannot be made safely, exclude the disputed detail and request review rather than resetting the companion's entire continuity.

## 5. Retention alternatives

| Strategy | Advantages | Disadvantages and continuity impact | Cost / fit |
|---|---|---|---|
| **Indefinite retention** | Simple continuity and audit history; easy to explain operationally. | Accumulates sensitive history, makes deletion harder, increases breach and backup exposure, and treats all experiences as equally valuable. | Lowest implementation cost; poor default for mature personal data without explicit approval. |
| **One configurable period for all records** | Clear user control and predictable expiry. | Different data types have different value; one short period damages identity continuity while one long period retains unnecessary telemetry. | Moderate UI, expiry jobs, and backup coordination. |
| **Category-specific periods** | Separates transient telemetry, source evidence, experiences, projections, and relationship history. Supports data minimization without discarding all continuity. | Requires schema/policy categories, dependent-artifact rules, and user-facing explanation. | Recommended direction; moderate policy and implementation complexity. |
| **Significance-based retention** | Could preserve meaningful experiences while pruning routine events. | Significance is subjective and can be model-biased; automated retention could create inconsistent or unwanted autobiographies. | High governance and review cost. Do not automate initially. |
| **Archive/cold storage** | Reduces active footprint and can preserve long history at lower cost. | Archive is still retained data; deletion, encryption, key recovery, and restore complexity remain. Slower retrieval affects continuity. | Defer until measured local storage need. |
| **Automatic expiration** | Reduces stale data without user effort. | Can surprise users, break dependent projections, or erase important history. Requires warning, dependency processing, and backup expiration. | Suitable for operational telemetry only after a period is approved; not for personal memories by default. |
| **User-controlled retention** | Respects differing privacy/continuity preferences. | Requires understandable settings and may create gaps in companion continuity. Companion preference cannot override system or creator governance. | Recommended eventual control, with safe category defaults and clear consequences. |

### Proposed initial retention approach (not approved; transfer continuity is confirmed direction)

For a local CGS installation, consider category-specific retention with no automatic significance scoring:

1. Keep routine operational diagnostics bounded and temporary. Do not convert them to experience automatically.
2. Create durable experience records only through an explicit, provenance-bearing ingestion decision.
3. Apply the confirmed full-continuity transfer direction; leave retention of privacy-restricted and archived categories subject to the unresolved rules above. Let the recipient choose fresh context without implying archival or deletion.
4. Let users choose among a small set of retention options for durable experiences and relationship history after the consequences are visible. A numeric default remains an owner decision.
5. Make derived projections rebuildable and source-linked; retention follows their source and a projection is not kept past required source deletion.
6. Treat export and backup copies as retained data with separate expiry/deletion obligations.

This recommendation deliberately does not select a numeric period or claim that the current prototype enforces the policy.

## 6. Correction, deletion, and derived understanding

These operations have different meanings:

- **Correction:** the prior record was inaccurate or incomplete. Add an attributable correction/supersession and recompute affected projections. The original source claim remains available unless separately deleted.
- **Supersession:** current schema-v2 behavior: a new same-owner record references an earlier record. The earlier record remains; this is an audit relation, not erasure.
- **Experience deletion:** remove an experience record under an approved deletion policy. Determine effects on other records and copies first. Another companion’s experience is independently owned and is not automatically deleted.
- **Derived-memory deletion:** remove the projection and its indexes/caches/embeddings under control of the CGS installation. This does not delete source evidence.
- **Relationship deletion:** remove one direction only when authorized; preserve the counterpart’s independent record unless its owner separately requests action or a reviewed privacy rule requires a different result.
- **Companion deletion:** lifecycle operation over identity and dependent data. Must define relationships, embodiments, creator information, exports, and backups; there is no current cascade/delete API.
- **Embodiment deletion:** detach a game-specific character/account link without automatically erasing universal identity or unrelated experience.
- **Creator-associated deletion:** remove creator-authored fields and direct identifiers where requested, then review derived content that may retain those details. Account deletion must not automatically delete every companion unless the approved policy says so.

### If a source experience is deleted

**Recommended default for future projections:** mark every dependent projection stale before it can be used; recompute from remaining evidence. If no independent evidence remains, delete the projection. If independent sources remain, rebuild it with updated provenance and confidence. A projection may be preserved as an explicitly invalidated historical artifact only if the owner-approved policy allows that; an invalidation marker alone does not satisfy deletion.

Do not preserve an interpretation that repeats the deleted source’s private content under a new label. If deletion affects another companion’s relationship perspective or a shared event, identify the dependency and apply that record’s separate ownership/privacy policy. Escalate cases where deleting one source would alter another companion’s private record or relationship state; never silently rewrite the other direction.

Correction of a belief differs from deleting source evidence. A correction should cause a new projection from corrected/current evidence while preserving enough lineage to explain the change. A deletion request removes or invalidates the source and its dependent projections according to the approved policy; the old belief must not continue to be used as if supported.

### Deletion mechanism alternatives

| Mechanism | Appropriate use | Problems / requirements |
|---|---|---|
| **Physical deletion** | User requests removal from the active local store, if approved. Can remove SQLite rows and controlled derivative artifacts. | SQLite free pages, journaling, snapshots, filesystem copies, exports, SSD remapping, and backups may retain data. `secure_delete`/`VACUUM` alone cannot prove all-copy erasure. Must enumerate source, projection, cache, index, export, replica, and backup locations. |
| **Cryptographic erasure** | Potentially useful where encrypted backups must expire/delete without rewriting every copy. | Requires per-record or per-subject keys, key hierarchy, encrypted backups, key-copy lifecycle, migration, metadata/index treatment, and tested recovery. Not justified or implemented yet. Destroying a key can make valid recovery impossible. |
| **Restricted historical retention** | Disputed corrections or narrowly authorized audit evidence where retention is justified. | Access controls and purpose/expiry must be explicit. It conflicts with a physical deletion request if used as a blanket exception. A tombstone is not deletion; retaining content in a restricted table remains retention. |

No mechanism automatically reaches uncontrolled exports or replicas. A deletion workflow needs a scoped inventory and completion report stating which stores/copies were changed and which could not be verified.

### Proposed dependency-level memory invalidation

No dependency graph or memory projection exists today. If projections are later authorized, track dependencies at claim/detail granularity rather than only attaching a source list to a whole summary. A proposed graph can use relational edge tables; no graph database is implied.

Proposed node types:

- Source experience and its individual claims/observations/reports.
- Companion interpretation or belief version.
- Summary or learned preference.
- Relationship implication or update proposal.
- Search-index document, embedding, cached retrieval result, and queued projection job.

Proposed edges include `supports`, `derived_from`, `summarizes`, `indexed_from`, `cached_from`, and `affects_relationship`. Each derived node should retain source IDs, source versions, provenance, privacy classification, owner scope, and projection version. Edge traversal must identify transitive dependents before an operation is committed.

| Change | Proposed handling |
|---|---|
| One of several supporting experiences is corrected | Mark dependent claims stale before retrieval. Recompute affected claims and downstream projections from remaining valid evidence plus the correction. Preserve a conclusion only when independent valid support remains, with refreshed lineage/confidence. |
| One supporting experience is deleted | Block dependent claims/projections from retrieval before processing deletion. Remove deleted information from dependent summaries, indexes, embeddings, caches, and queued jobs within the approved scope. |
| A projection mixes dependent and independent information | Rebuild it from valid remaining sources. Do not retain deleted information merely because it was paraphrased or summarized. If the projection cannot be safely separated, remove the whole projection and regenerate later. |
| A deletion affects another companion | Surface the cross-companion dependency and require the applicable privacy review. Preserve independent record ownership; do not silently rewrite another companion's separately maintained relationship perspective. |
| A projection has no remaining valid support | Remove it rather than retain an unsupported conclusion. A tombstone or “invalidated” flag alone is not deletion if the content remains accessible. |

This is a proposed future architecture and is a memory implementation gate. It is not present in schema v2 or the current store.

## 7. Continuity scenarios

| Scenario | Possible continuity outcome | Policy question that remains open |
|---|---|---|
| Creator changes personality/purpose | Preserve stable identity and experience; version creator-authored configuration. Derived behavior can change without rewriting history. | Do prior versions remain exportable, and can a creator erase old purpose text? |
| Companion transfers to another creator | Full individual continuity is the default, including eligible prior-creator history and relationship history. New creator can request fresh-context behavior; privacy filters continue to block confidential prior-creator and unrelated third-party information. | Who may approve transfer, which details are confidential, and can a prior creator revoke access to their private data? |
| Creator deletes account | Companion disposition is independent: an eligible companion may transfer with full continuity, deactivate, retire, or be deleted under separate policy. Account deletion does not silently delete every companion. | Who can authorize disposition, and what recovery window applies to account-associated data? |
| Companion temporarily deactivated | Keep identity and selected continuity while disabling active processing. | Which data still expires while deactivated, and can the companion be restored? |
| Companion permanently retired | Keep, export, archive, or erase by explicit category; identity can remain as a non-active record only if chosen. | Does retirement imply deletion, archival, or a reversible inactive state? |
| Companion enters another game (FFXI to Skyrim) | Retain stable identity and eligible individual history across games. Game-specific progression remains with its source embodiment. Privacy filters apply to cross-game recall. | Which memories may be abstracted across games and what details must remain world-scoped? |
| Companion returns after long absence | Reconstruct from currently retained memories and experiences; disclose gaps caused by expiry/deletion. | How should offline elapsed time be represented without inventing experience? |
| New creator requests fresh-context experience | Exclude previous context from ordinary retrieval and interaction while preserving history under the selected retention policy. This is reversible and is neither archive nor deletion. | Can the companion or creator explicitly request historical retrieval later, and under what privacy gate? |
| Specific experience is deleted | Invalidate/rebuild dependent memories and indexes; preserve unrelated companion experiences. | Which derived interpretations or relationship effects are considered dependent? |
| Relationship ends | Each directional record can persist, summarize, or expire independently; current party role ends separately. | Can either party erase shared private content without erasing the other’s independent perspective? |

## 8. Export and portability proposal

Use a human-readable plus machine-readable export, likely structured JSON records with a manifest, schema/version identifiers, record IDs, provenance, relationship direction, source references, and content hashes. This is a proposal, not a selected `.comp` format. Human-readable summaries should be generated views and clearly labeled as such; the machine-readable records remain authoritative for import.

Exports should be selectable by category, companion, date, and relationship direction. Exclude credentials and unrelated creator data by default. Include a manifest declaring source system, export time, included IDs, omitted categories, schema versions, and integrity hashes. Hashes detect accidental change; they do not prove source truth or signer identity. Signing can be considered only after key ownership is decided.

Import into a receiving CGS should first stage/quarantine the package, verify structure/hashes, preserve original provenance, and show ID collisions, duplicate content, supersession branches, and unsupported fields. Do not merge same-named companions or treat imported verification labels as locally verified facts. Conflicts should be retained for review. Portability is compatible with privacy only when third-party/creator data is excluded or explicitly authorized and recipients understand copies cannot necessarily be recalled.

No export/import format or API currently exists.

## 9. Backup and recovery proposal

The current store has integrity checks but no backup or restore system. A practical progression, subject to approval:

1. **Local snapshot proof:** use SQLite's online backup API to create a consistent local snapshot; record database/schema version and a checksum; verify by opening the snapshot and running integrity/foreign-key checks.
2. **Restore exercise:** restore into a separate temporary path, migrate there, compare companion/experience counts and selected IDs, and never overwrite the live database automatically.
3. **Approved protected backup:** only after deciding encryption and retention, add encrypted local backups, rotation, expiry, and a restore confirmation path.
4. **Deletion-aware recovery:** maintain a minimal, access-controlled deletion manifest or equivalent mechanism so restoring an older backup cannot silently resurrect deleted data. The manifest itself must avoid retaining deleted content and must have an approved retention period.
5. **Partial recovery:** define whether a single companion can be restored while preserving foreign-key and relationship integrity; stage the result and surface omitted cross-owner links.

Frequency depends on acceptable loss (RPO); restore duration depends on acceptable downtime (RTO). Choose both with measured database size and user expectations. For a small local SQLite installation, daily or before-migration snapshots are plausible experiments, not recommendations to enable without approval. Backup expiration must be included in deletion promises: a deleted live record may remain recoverable from an unexpired backup unless the backup is rewritten, expired, or encrypted with a destroyed key.

### Proposed deletion-aware restore sequence

1. Restore the selected backup into an isolated staging location; never overwrite the active database.
2. Verify file authenticity/integrity, SQLite structure, schema version, and record decoding.
3. Apply approved schema migrations in staging only.
4. Retrieve the authoritative deletion state from a source independent of the selected backup.
5. Apply all deletion decisions newer than the backup to restored records and controlled derivatives.
6. Reconcile/invalidate dependent projections, indexes, embeddings, caches, and queued jobs.
7. Verify deleted information has not been reintroduced in controlled active data; check foreign keys, ownership, and dependency closure.
8. Produce a recovery report listing backup identity, checks, migrations, deletions applied, missing data, and external copies that cannot be recalled or verified.
9. Obtain explicit authorization before making the restored database operational.

### Recovery exceptions and failure behavior

- **Missing deletion state:** fail closed and keep staging unavailable. An offline restore without current deletion state may be inspected in an isolated, non-serving mode only if an explicit owner-approved exception defines that mode; it cannot become active.
- **Corrupt or unauthenticated state:** fail closed. Do not skip the manifest or use an older version automatically. Retrieve a trusted copy or stop.
- **Inconsistent state/version:** quarantine, identify the authority and conflicting sequence, and require review. Never resolve by choosing whichever side deletes less.
- **Expired backup:** refuse operational restore. Any forensic inspection requires a separate approved, isolated process and must not republish data.
- **Partial companion restore:** compute referential/dependency closure. Stage missing or cross-companion references for review; do not silently attach, delete, or expose another companion's directional records.
- **Uncontrolled exports:** report that CGS cannot recall them. A deletion manifest does not prove their erasure.

The deletion state itself needs privacy-minimized identifiers, integrity/authentication, availability independent of backups, replay-safe ordering, and a retention period at least compatible with the oldest restorable backup. It must not retain deleted content merely to prove deletion. If IDs reveal sensitive relationships, access protection or keyed pseudonyms may be needed; key custody is unresolved. Losing the authoritative deletion state must not cause a backup with older records to be served.

This manifest or equivalent mechanism reduces resurrection risk only for controlled restores that can access and validate it. It does not guarantee universal erasure from exports, replicas, devices, or backups outside CGS control. A checksum detects changes but does not establish truth or repair corruption. Current behavior does not promise recovery from a lost/corrupt database.

## 10. Decision register for owner approval

The classification column separates owner-confirmed direction from proposed defaults and unresolved choices. Agreement to reconcile this document does **not** approve every proposed default or make v0.3 final policy.

| ID | Classification | Owner direction (where established) | Unresolved owner choice, legal issue, or technical detail | Proposed recommendation (not approved) / memory gate |
|---|---|---|---|---|
| **L-01** | **Owner-directed; details unresolved** | Use layered stewardship separating creator, companion, CGS, and source responsibilities. | Define actor permissions, data-subject scope, CGS operator authority, and conflict handling. Legal meaning of “ownership”/controller is jurisdiction-dependent. | Record author, subject, steward, and custodian/controller separately; do not assert legal ownership in code. **Blocks memory** until access/authority is defined. |
| **L-02** | **Owner-directed; details unresolved** | Companion disposition is independent of creator-account deletion. | Decide who may transfer, deactivate, retire, or request deletion after account closure; define recovery window and orphan handling. Account/privacy law may constrain this. | Require explicit companion disposition; never cascade-delete solely because creator account is deleted. **Blocks memory**. |
| **L-03** | **Owner-directed; details unresolved** | Use category-specific retention; do not automatically delete by model-assessed significance. | Choose categories, numeric periods, user controls, archive rules, and behavior while deactivated. | Bounded temporary diagnostics; no automatic significance score. **Blocks memory** until experience categories and periods are defined. |
| **L-04** | **Owner-directed; details unresolved** | Provide scoped, verifiable deletion without unsupported promises of universal erasure. | Define eligible requester, categories, exceptions, completion evidence, third-party handling, and backup expiry. Statutory deletion/access rights vary by jurisdiction and require legal review. | Inventory controlled copies and report what was removed, retained, or could not be verified. **Blocks memory**. |
| **L-05** | **Owner-directed; technical contract unresolved** | Invalidate dependent memories, recompute from remaining evidence, remove unsupported projections, and review cross-companion effects. | Define dependency edges, review threshold, and treatment of independently supported interpretations. | Invalidate before reuse; rebuild with lineage; delete unsupported results. **Blocks memory implementation**. |
| **L-06** | **Explicitly owner-confirmed; privacy details unresolved** | Full individual continuity is the default on transfer. Stable identity, personality/development, eligible experiences/memories, preferences, relationship history, previous-creator history, and characteristics ordinarily persist. New creator may request fresh context. Privacy restrictions continue. | Define confidential prior-creator/third-party information, transfer approval, and requests to remove a prior creator's private information. | Preserve eligible continuity, apply privacy filtering, and separate context reset from archival/deletion. **Blocks memory** until access/privacy rules are defined. |
| **L-07** | **Owner-directed; details unresolved** | Relationship records remain directional and independently controlled. | Define shared event/private content, deletion requests, transfer visibility, and review when one direction references another's data. | A→B action never automatically changes B→A; review shared-data dependencies. **Blocks social memory**. |
| **L-08** | **Owner-directed; details unresolved** | Provide structured machine-readable export with human-readable views. | Decide manifest fields, signing, selective export, third-party redaction, import quarantine, collision resolution, and compatibility. | Preserve IDs/provenance/version/dependencies; hashes for integrity, not truth. No `.comp` format is selected. **Blocks portable memory**, not local projection design. |
| **L-09** | **Owner-directed; details unresolved** | Backups are required before dependable long-term memory deployment. | Choose frequency, destination, encryption, retention, key recovery, RPO/RTO, and restore authority. | Local snapshot/restore proof first; no dependable long-term memory claim before protected backups. **Blocks durable memory deployment**. |
| **L-10** | **Owner-directed; details unresolved** | Restoration must be deletion-aware. | Choose authoritative deletion-state mechanism, its privacy/retention/availability, and how old backups are expired or rewritten. | Apply approved deletion decisions before restored data is served; fail closed if state is unavailable. **Blocks backup-backed memory deployment**. |
| **L-11** | **Owner-directed; details unresolved** | Preserve provenance while minimizing unauthorized source copies. | Decide when to keep a source reference versus evidence copy; source/provider terms and jurisdiction can constrain retention/export. | Store minimum authorized evidence and source-specific handling scope. **Blocks persistent source ingestion**. |
| **L-12** | **Owner-directed; details unresolved** | Future companion retention preferences are allowed subject to approved governance. | Define how preferences interact with creator/system rules, third-party rights, safety, and conflicting companion perspectives. | Treat preference as a request, not authority; enforce approved governance. **Blocks autonomous retention choices**. |

### Legal and technical distinctions

The owner has confirmed product directions, not legal conclusions. Applicable privacy, consumer, intellectual-property, or data-protection obligations depend on deployment and jurisdiction and require qualified review. Technical recommendations in the last column are proposals, not owner decisions. SQLite deletion, hash verification, encrypted backup, and dependency invalidation are distinct mechanisms; none by itself determines policy or guarantees removal from uncontrolled copies.

## 11. Proposed lifecycle contract

This is a contract-preparation artifact, not an implementation specification. Actor names below use proposed roles; L-01 and the governance model must be approved before any operation is implemented. Every test listed is a future synthetic acceptance test.

| Operation | Preconditions / authorized actor (proposed) | Affected and dependent records | Expected result | Reversible? | Audit / provenance | Required future tests |
|---|---|---|---|---|---|---|
| **Create** | Creator/authorized CGS UI; unique stable ID and purpose/configuration supplied. | New identity and versioned creator configuration; no experience or game ID may replace identity. | One persistent companion with provenance for creator and initial settings. | Deactivation is reversible; identity erasure is a separate deletion operation. | Creator, time, initial contract/schema version. | C01 identity stable when config changes; reject ID collision. |
| **Active operation** | Companion is active and current permissions/context policy allow the requested activity. | Current configuration, eligible experiences, relationship directions, and relevant embodiments. | Retrieval is scoped; retained history not selected remains historical only. | Usually reversible by changing scope/state. | Policy/config version and source IDs used; no raw credential logging. | C02 reset excludes context; C05 privacy filtering. |
| **Experience ingestion** | Authorized source/producer; source or session reference for classified claims; classification and evidence scope present. | One companion-owned record for each participating/observing companion; event reference shared without record merge. | Store what happened/was observed/reported as a claim, separate from current belief. | Additive; correct with a new record. Deletion is separate. | Producer/source identity, class, observed/event time/confidence, verification state, fixture/source class. | C06 cross-game source; C07 independent ownership; provenance matrix. |
| **Correction** | Existing record or source correction; actor allowed to submit correction. | New corrected record plus direct dependents and any projections. | Corrected fact/claim becomes current evidence; prior belief may be revised without rewriting experience. | New correction can itself be corrected; prior record remains unless deleted. | Supersedes link, correction source/reason, time, verification impact. | C09 correction and dependent invalidation. |
| **Supersession** | Target record exists and has the same companion owner; new record has distinct stable ID. | Earlier experience and lineage; downstream projections become stale. | Preserve both records and derive superseded status from link; no implicit deletion. | Append-only in current design; an erroneous successor is corrected by another record. | Parent/child IDs, same-owner check, lineage. | C09 lineage and conflict branch. |
| **Retention** | Approved category policy and applicable actor preference/governance exist. | Active records, archives, projections, indexes, backups, and exports in scope. | Apply category-specific keep/archive/expire rule; no significance score silently deletes history. | Archive may be reversible; physical expiry/deletion may not be. | Policy version, category, scope, time, action and result. | C03 retention categories; verify diagnostics are not promoted. |
| **Context exclusion/reset** | Authorized creator/recipient request; new creator's fresh-context preference is respected; reset scope defined. | Ordinary retrieval/interaction context only; historical records remain retained under policy; personality development and identity stay unchanged. | Exclude selected history from ordinary context; do not alter identity, personality history, or stored experience. | Reversible by an authorized actor, subject to current privacy permissions. | Actor, scope, policy version, reset time; no duplicate copy of excluded confidential text. | C02, C03, C13. |
| **Authorized historical recall** | Explicitly authorized actor/request; fresh-context preference and privacy classification checked; requested scope is eligible. | Selected historical source/experience/interpretation and dependent retrieval artifacts. | Retrieve only permitted information; never bypass transfer privacy or expose creator-private information by default. | Reversible; recall does not change retention or active-context policy unless separately authorized. | Requester, purpose/scope, policy version, selected IDs, redactions, time. | C14; verify private fields remain excluded. |
| **Historical archival** | Category is eligible and policy defines access, retention, and restore conditions. | Selected historical records and their provenance; active indexes/context exclude them. | Retain outside ordinary active context. Archival is not deletion and data remain recoverable. | Normally reversible if archive and keys remain available. | Archive scope, policy version, time, integrity metadata, access. | C03 archive then restore; no ordinary retrieval before authorized restore. |
| **Transfer** | Current authority and recipient consent verified; privacy/third-party filtering completed. | Stable identity, full eligible continuity, creator relation, permissions, relationship visibility, embodiments. | Preserve full individual continuity by default; apply recipient's optional fresh-context setting; do not expose restricted details. | Transfer may be difficult to reverse after recipient copies; define revocation limits. | Transferors/recipient, consent, scope, excluded categories, continuity/context choices, manifest. | C01, C02, C05, C06, C07, C08. |
| **Deactivate** | Authorized controller/creator request or approved safety condition. | Active cognition/runtime/embodiments stop; identity and eligible history remain. | Make inactive without silently expiring or deleting history. | Reversible unless separately retired/deleted. | Actor/reason/time and outstanding job state. | C08 account deletion does not cascade; reactivation preserves identity. |
| **Retire** | Authorized disposition decision and dependent-record choice. | Identity state, relationships, embodiments, exports, backups, and future activity. | Stop active participation; retain, archive, transfer, or delete by explicit category decision. | Reversible only if disposition is inactive/archive; permanent retirement may not be. | Decision maker, reason, chosen disposition per category, dependencies. | C08 transfer vs retire; no implicit deletion. |
| **Delete** | Verified scoped request from authorized actor; dependency/copy inventory and any required review complete. | Selected source records, dependent projections/indexes/caches, controlled exports/replicas, and backup handling. | Remove eligible controlled data; report completed, retained, external, and unverifiable copies. Respect other companions' independent records. | Physical deletion is intended to be irreversible in controlled active stores; recovery from backups is blocked by approved deletion state. | Minimal deletion proof without retaining deleted content; scope, systems, timestamp, outcome, policy basis. | C04, C05, C07, C10. |
| **Export** | Authorized requester, allowed scope, third-party/privacy filter, destination acknowledged. | Selected categories, dependencies, relationship directions, provenance, and schema manifest. | Produce structured machine-readable package plus human-readable views and integrity hashes. | Exported copies cannot necessarily be recalled; local source unchanged. | Exporter, recipient if known, scope, omissions, version, hashes, time. | C01/C05 selective fields; tamper and completeness tests. |
| **Import** | Package staged; schema/hash checked; actor authorized; collision and privacy review complete. | Imported IDs, lineage, relationships, settings, and unsupported derivatives. | Quarantine first; preserve source provenance; resolve collisions explicitly; imported verification is not trusted automatically. | Reversible while quarantined; apply/merge may require compensating correction. | Package hash, source, mapping, conflict decisions, consent, import version. | C01 ID collision; C05 private data; C06 game provenance. |
| **Backup** | Approved backup policy, storage destination, encryption/key and expiry rules. | Consistent SQLite snapshot and included categories; backups are separate retained copies. | Create verifiable snapshot; preserve access to authoritative deletion state separately; do not imply deletion from prior backups. | A backup can be expired/deleted, but erasure may need separate verification. | Snapshot time, schema, checksum, scope, encryption/key reference, expiry, deletion-state version/reference. | C10/C19 deleted-record handling; interrupted snapshot and integrity verification. |
| **Recovery** | Authorized operator; backup integrity/schema verified; authoritative deletion state available and valid; isolated staging target. | Restored records, migrations, relationships, projections/indexes, and post-backup deletions. | Restore in staging, migrate, apply deletions, invalidate/reconcile dependencies, verify no deleted information reappears, report, then obtain activation authorization. Fail closed if deletion state is missing/corrupt/inconsistent unless an approved exception applies. | Staging can be discarded; no activation before checks and authorization. | Backup ID/hash, manifest version/hash, migration, checks, deletion replay, omissions, report, activation authorization. | C10, C19, C20; foreign-key and partial-restore tests. |

### Synthetic future acceptance matrix

All scenarios use synthetic records only. They are contract tests, not currently implemented behavior or authorization to implement it.

| ID | Scenario | Expected acceptance result |
|---|---|---|
| **C01** | Transfer with full continuity | Stable ID, personality/development, eligible experiences/memories, preferences, relationships, and individual characteristics remain attributable to the same companion. |
| **C02** | Transfer with prior context disabled | New creator selects fresh context; history remains retained but is not used in ordinary retrieval or interaction. |
| **C03** | Context reset without deletion | Reset hides prior context from active retrieval; archive and durable records remain unchanged and can be separately restored if authorized. |
| **C04** | Permanent deletion after reset | A context reset is not counted as deletion; approved deletion removes eligible records and controlled derivatives and reports any unverified external/backup copies. |
| **C05** | Previous-creator private information | Companion can retain continuity while preventing confidential prior-creator or unrelated third-party details from ordinary retrieval/disclosure. |
| **C06** | FFXI-to-Skyrim continuity | A synthetic Skyrim event can retrieve an eligible analogous FFXI experience while preserving game-specific source provenance and applying privacy filters. |
| **C07** | Multi-companion relationship history | A→B and B→A remain independent; one party’s deletion request does not automatically erase the other's record; shared-data dependency is surfaced for review. |
| **C08** | Creator account deletion with companion transfer | Account deletion requires separate companion disposition; transfer preserves eligible full continuity and stable identity without implicit cascade deletion. |
| **C09** | Experience correction and memory invalidation | Correction appends lineage, marks dependent projection stale before retrieval, recomputes from remaining sources, and removes unsupported projection. |
| **C10** | Restore backup containing subsequently deleted records | Recovery applies deletion state before activation; deleted data do not silently reappear, and unverifiable copies are reported. |
| **C11** | Privacy-filtered transfer retaining shareable history | The transferred companion retains ordinary shareable experiences and individual continuity; unrelated private details are filtered without erasing personality/history. |
| **C12** | Creator-private information remains restricted | Previous-creator private conversation/details are excluded from ordinary retrieval, disclosure, and export while a separate ordinary humorous experience remains available. |
| **C13** | Context reset without personality loss | Reset excludes selected history from ordinary context but preserves stable identity, personality configuration/development, and retained records. |
| **C14** | Authorized historical recall after reset | A permitted scoped recall can retrieve eligible history; it honors the new creator's preference and still suppresses creator-private/third-party confidential details. |
| **C15** | One-of-many supporting source correction | A correction to one experience invalidates affected claims and recomputes them from remaining valid sources; independent conclusions are retained only with refreshed lineage. |
| **C16** | Deletion of one source supporting several projections | All transitive dependent projections, summaries, indexes, embeddings, caches, and queued artifacts are blocked then removed/rebuilt within scope; no paraphrase retains deleted content. |
| **C17** | Independent evidence supports a conclusion after source deletion | The conclusion is rebuilt with only independent valid sources and updated confidence/provenance; the deleted source is not still cited or encoded. |
| **C18** | Cross-companion dependency review | A deletion affecting another companion's perspective is surfaced for privacy review; independent relationship records are not silently rewritten. |
| **C19** | Recovery with valid deletion state | Staged restore applies all newer deletion decisions, verifies dependent artifacts, produces a report, and activates only after authorization. |
| **C20** | Recovery when deletion state is unavailable | Restore fails closed; staging cannot serve companion data unless an explicit owner-approved isolated non-serving exception applies. |

## 12. Smallest safe implementation roadmap

No step below is authorized by this policy document.

1. **Approve lifecycle decisions and vocabulary.** Resolve L-01 through L-12 and define actor roles, record categories, and deletion outcomes. Offline contract review only.
2. **Design dependency-aware lifecycle metadata.** Specify source IDs, derivative IDs, policy version, retention eligibility, export scope, and deletion state without changing schema until reviewed. Test synthetic dependency graphs.
3. **Implement local lifecycle operations.** Add reversible deactivation/retention evaluation first, then owner-approved deletion preview and confirmation. Test foreign keys, companion scoping, and idempotent requests.
4. **Implement projection invalidation hooks before projections.** A source correction/deletion must mark dependent projections stale and prevent retrieval before memory generation is introduced. Validate with synthetic chains and cross-companion relationships.
5. **Add export/import staging.** Only after format/privacy decisions: manifest, hashes, selective scopes, quarantine, conflict display, and explicit acceptance.
6. **Add backup/restore as a separate gate.** Online snapshot, restore-to-new-location, migrations, integrity checks, count/ID verification, and deletion-manifest replay. Then evaluate encryption and rotation from approved RPO/RTO and deletion requirements.
7. **Only then authorize memory projections.** Require explainable source lineage, invalidation/rebuild tests, and no use of stale/deleted sources. Cognition remains a later separate authorization.

## 13. Explicit non-claims

This proposal does not establish legal ownership, numeric retention periods, detailed transfer permissions/consent, automatic deletion, secure erasure, backup/restore, a portable file format, recovery from catastrophic loss, or memory invalidation implementation. Full individual continuity as the transfer default and the fresh-context option are owner-confirmed product direction; related access and privacy details remain open. Current code contains no LLM, memory projection, search index, embedding, or replica. CGS-ARCH-001 v1.1 remains the approved directional architecture; recommendations in this document await final policy approval.
