# CGS-DATA-003 — D03 Privacy and Disclosure Contract

**Checkpoint:** 03
**Date:** December 22, 2026
**Authority:** CGS-ARCH-001 v1.1; CGS-DATA-001 v0.3
**Decision register:** [CGS-DATA-003](CGS-DATA-003-DECISION-REGISTER.md)
**Status:** Proposed D03 contract for owner review; not implementation authorization

## 1. Purpose and authority

This document refines D03, the owner-directed architectural decision that every companion has immutable Public or Private visibility assigned at creation, with claim-level information classifications and configurable disclosure controls. D01 and D02 remain owner-approved directions. The detailed rules and recommendations below are **not owner-approved unless explicitly identified as existing direction**.

CGS-ARCH-001 v1.1 and CGS-DATA-001 v0.3 remain unchanged. The current repository has no production visibility, classification, recall, disclosure, discovery, or redaction implementation. CGS-DATA-002 validates only a synthetic model. This contract does not authorize code or schema changes.

Terms used below:

- **Owner-established direction:** directly specified by the owner in D01, D02, or D03.
- **Recommended policy:** a proposed default for owner review; not approved by implication.
- **Unresolved owner decision:** an explicit question left open.
- **Technical requirement:** a property future implementation must satisfy if the policy is approved.
- **Legal/privacy consideration:** a rights or compliance matter that depends on people, source, deployment, and jurisdiction; this document does not determine legal rights.

## 2. Contract vocabulary and separation of concerns

The system must distinguish all of the following:

1. **Companion visibility:** immutable Public/Private identity mode assigned at creation.
2. **Claim classification:** restrictions and permitted handling for one information claim.
3. **Active-context inclusion:** whether an eligible claim is ordinarily considered in the current interaction.
4. **Recall authorization:** whether the companion/system may retrieve a claim for an allowed purpose (D02).
5. **Disclosure authorization:** whether a retrieved claim may be presented to a particular recipient by a particular channel and purpose.
6. **Recipient permission:** any applicable audience, consent, relationship, or channel-specific restriction.
7. **Redaction and granular controls:** mutable controls that can narrow disclosure under the preceding boundaries.
8. **Deletion:** removal of a claim and controlled derivatives under a separate approved lifecycle process. Filtering, exclusion, redaction, and anonymization are not deletion.

Public visibility does not make every claim shareable. Private visibility does not erase or reset the companion's identity, personality, or history. An interaction between two companions grants neither companion general access to the other's records.

## 2A. Four information domains and owner governance principle

The owner has explicitly directed that CGS distinguish the following information domains. This is a system governance model, not a claim that AI participants have legal personhood or independently acquired legal rights.

| Domain | Examples | Owner-directed treatment |
|---|---|---|
| **Human personal information** | Names/identifiers, private conversations, personal circumstances, information supplied by an individual, and personal details about that person. | Protect under applicable privacy controls. Individuals must have a means to retain and export their own personal information in human-readable form. A request to redact a name does not automatically suppress the companion's independent account of an experience or its independently generated conclusion. |
| **Shared experience records** | Events involving one or more humans, companions, and other participants. | Separate the event from each participant's independently attributable observations, actions, and records. Participation alone does not grant ownership of the entire shared record or blanket veto authority over an AI companion's experience. Preserve provenance and protect personal information without unnecessarily suppressing the underlying experience. |
| **AI-generated observations, decisions, and interpretations** | Gameplay decisions, tactical observations, interpretations, lessons, and strategies. | Govern within the owner's established system policies. Human participation does not automatically transfer ownership or veto authority over independently generated AI information. It may be retained, used, developed, and shared under system governance while personal information within it receives appropriate treatment. This does not assert AI legal ownership. |
| **Collective intelligence** | Cross-companion and cross-environment strategies, techniques, encounter patterns, crafting and cooperative knowledge. | Eligible knowledge may be reused by companions and may become a governed commercial asset. Preserve provenance and distinguish verified results from inference. Do not require every shared-origin conclusion to be generalized beyond recognition solely because humans participated. Personal information and applicable third-party/privacy restrictions remain protected. |

**Explicit owner position:** privacy should protect personal information, not give participants ownership or veto authority over the AI's independently generated experiences. A person may request that their name or identifying details not be disclosed; that request does not by itself require the AI to remain silent about what it experienced. The system must not falsify an event or expose protected personal information.

Human personal information and AI-generated information must be separately classified even when they appear in the same shared event. Represent the underlying event, a person's identifying/personal details, each companion's observations and decisions, and later interpretations/strategies as attributable claims. Do not classify an entire event as a human-owned personal record merely because a person participated, and do not treat AI-generated text as automatically free of personal information merely because the AI produced it.

**Shared dungeon example:** a companion and a human repeatedly fail an encounter before discovering a successful strategy. The human asks that their name not be disclosed. The system may retain and share the companion's own experience, observations, decisions, and strategy under owner governance while removing or restricting the human's name and other protected personal details. This is not a rule that every shared experience must be anonymized or suppressed.

### Human personal-data portability

The owner requires that individuals can retain and export their own personal information in human-readable form. That export is a distinct operation from exporting a companion, a shared experience record, AI-generated knowledge, or collective intelligence. A human-readable personal-data export does not automatically confer control over unrelated AI observations or conclusions in which the person appears. Scope, format, identity verification, legal obligations, and handling of mixed records remain future decisions; no export feature is implemented.

### Collective knowledge and commercialization operations

The owner identifies accumulated experience and knowledge as potentially valuable exchangeable assets. This is a future product direction, not marketplace authorization. Distinguish these operations:

1. **Companion transfer:** changes the creator relationship while preserving the companion's identity and eligible continuity under approved policy.
2. **Companion duplication:** creates an authorized distinct copy with documented shared provenance; it does not transfer or replace the original identity.
3. **Knowledge licensing:** grants a defined use of eligible knowledge without transferring a companion.
4. **Experience collections:** package selected experience or knowledge records under scoped governance; this is not equivalent to transferring a companion or granting unrestricted access to all of its history.
5. **Collective intelligence distribution/commercialization:** makes eligible knowledge developed across the ecosystem available under owner governance and applicable permissions.

The owner has explicitly rejected a model where companions independently decide whether accumulated knowledge can be commercially exchanged. Commercialization authority resides in the owner's established governance and authorization model. Human participants have no blanket veto over AI-generated knowledge merely through participation; applicable personal privacy, contractual, and third-party rights remain separate considerations. Licensing knowledge does not transfer a companion, duplication does not transfer the original identity, and companion transfer does not automatically license unrestricted redistribution.

## 3. Immutable companion visibility

### 3.1 Owner-established direction

Every companion is assigned Public or Private visibility at creation. That value is permanent and belongs to stable companion identity, not to mutable personality, preferences, creator configuration, embodiment, or account. The mode cannot be switched later. Transfer must not silently change it.

### 3.2 Recommended creation and verification contract

**Recommended, pending owner approval:** the creation operation requires an explicit visibility choice before committing the new identity. There is no implicit upgrade to Public. The creation record carries the mode and its creation provenance; later reads verify that the stored identity value agrees with the creation record and imported provenance. If it is missing, malformed, or inconsistent, discovery and disclosure fail closed pending review.

The recommended technical representation is an immutable field in the identity record plus a durable creation event/reference. This is a contract property, not a schema selection. Ordinary profile updates, personality edits, creator changes, and disclosure-control updates cannot mutate it.

### 3.3 Discovery and indexing

**Owner direction:** Private companions remain restricted in discovery. Public companions are eligible for public discovery, but directory listing requires separate opt-in. Public companions can retain and appropriately share eligible experience/knowledge across transfer.

**Recommended policy, pending approval:** an opted-in public directory lists only minimal public profile fields. Public indexing does not include experiences, relationship records, creator history, private claims, or derived memories. Directory fields, search attributes, and removal/retirement behavior still need owner decisions. Private companions are absent from public indexes, including indexes built from public companions' interactions.

Visibility alone does not authorize disclosure of a name, creator, relationship, event, or claim. Any public directory field must separately pass claim classification and disclosure checks.

### 3.4 Transfer and export/import

**Recommended policy, unresolved:** transfer preserves visibility exactly. A Public companion remains Public; a Private companion remains Private. A creator cannot change visibility as a transfer condition. A private companion may be exported only through an authorized, scoped export; the package retains its Private mode and does not become publicly discoverable because it was exported.

Import must preserve the source mode and origin. An import package cannot elevate Private to Public or downgrade Public to Private. If an import conflicts with an existing identity or its recorded creation mode, quarantine/reject it for explicit review rather than silently selecting a mode. Cross-installation trust, transfer consent, merge, and correction procedures remain unresolved. No administrative override is assumed. Any exceptional migration or correction that changes the immutable value requires a separate explicit owner decision and auditable contract.

## 4. Claim-level information classifications

### 4.1 Proposed representation

D03 requires claims to support these labels:

- Public/shareable.
- Private.
- Creator-confidential.
- Third-party confidential.
- Companion-private.

**Recommended policy, pending approval:** labels are a set of independently applicable restrictions, not mutually exclusive enum values and not a single hierarchy. A claim may carry multiple labels and scoped attributes for audience, purpose, channel, source, subject, consent basis, and provenance. Public/shareable is a positive eligibility label, not a waiver of other restrictions. A contradictory set (for example, `public/shareable` plus `third-party confidential` without a valid authorization) resolves to the restrictive result until reviewed.

Apply all relevant restrictions conjunctively: every applicable restriction and authorization must permit the intended use. A convenient summary label must not replace the underlying labels or scoped permissions. “Strictest applicable restriction wins” is a safe default, but the exact meaning of each label and its exceptions require owner approval.

### 4.2 Mapping to CGS-DATA-001 v0.3

CGS-DATA-001 v0.3 uses shareable experiences, shared personal history, creator-private information, third-party confidential information, and companion interpretations. D03 adds Private, Creator-confidential, and Companion-private language. No canonical mapping is approved yet.

**Recommended initial mapping for discussion:**

| D03 claim label | Potential v0.3 overlap | Proposed handling |
|---|---|---|
| Public/shareable | Shareable experience | Eligible for authorized disclosure; still subject to audience, purpose, identity visibility, and governance. |
| Private | No exact one-to-one category | Restrict from public discovery/disclosure; permit only specifically authorized audiences and purposes. |
| Creator-confidential | Creator-private information | Do not disclose to a new creator by default; require applicable permission and purpose authority. |
| Third-party confidential | Third-party confidential information | Deny disclosure without applicable authorization; companion visibility and redaction-off cannot override it. |
| Companion-private | Companion interpretations and/or private personal history | Protect a companion's own perspective; exact control and disclosure rights remain open. |

Shared personal history may need multiple labels because it concerns more than one person. A companion interpretation may combine public, personal, creator-confidential, or third-party claims. Labels describe information handling, not legal ownership or who has legal authority.

### 4.3 Classification changes and disputes

**Recommended safe response, pending approval:** a credible privacy dispute or requested increase in restriction triggers an immediate temporary restriction on the affected claim and all dependent disclosure artifacts while authority is reviewed. Preserve the prior classification, source provenance, dispute, actor, and timestamps; do not silently overwrite history or treat the temporary restriction as deletion. Rebuild dependent artifacts before restoring any access.

A request for greater disclosure must not itself broaden access. It requires a verified authority and all applicable consents. Classification changes require lineage and dependency reevaluation. Previously exported copies cannot be recalled universally; controlled CGS copies can be restricted, and known recipients may be notified if an approved policy permits. Do not represent anonymization as guaranteed non-identifiability.

The authorized reviewer, dispute process, evidence standard, emergency restriction duration, appeal, legal requests, and permanent correction/deletion effects remain unresolved.

## 5. Derived memory and privacy inheritance

This section applies D01 to D03. A memory, summary, strategy, relationship implication, index, embedding, or cache derived from claims inherits all applicable source restrictions and dependency lineage. Summarizing, paraphrasing, translating, aggregating, or changing a label does not remove a restriction.

**Recommended reconstruction rule:**

1. Track claim-level dependencies and classifications into each derived artifact and each output fragment where possible.
2. On restriction or reclassification, mark affected artifacts unavailable before retrieval or disclosure.
3. Reconstruct from currently permitted claims and independent evidence. Do not include the restricted source merely because it contributed to an old summary.
4. Test for direct disclosure and reasonably foreseeable inference, including whether a “generic” strategy reveals a private person, event, or fact.
5. If safe reconstruction cannot be shown, withhold the affected artifact pending review. Preserve separable, independently supported content.
6. Apply restrictions to queued work, search indexes, embeddings, caches, exports under CGS control, and other copies within the approved scope.

This is a proposed technical contract based on D01; safe-inference thresholds and the reviewing authority remain owner decisions. Privacy filtering restricts access/use. Deletion separately removes eligible source claims and controlled derivatives. A redacted output is not proof of deletion.

## 6. Disclosure-control precedence

### 6.1 Recommended evaluation pipeline

The following is a recommendation for owner review, not an approved permission hierarchy:

1. **Select context:** ordinary active-context retrieval or a separately authorized historical-recall request. A reset excludes claims from ordinary retrieval; it does not delete them.
2. **Authorize recall:** apply D02, purpose, autonomy/governance, source restrictions, and context settings. A claim that cannot be recalled is unavailable to downstream disclosure.
3. **Evaluate hard boundaries:** applicable privacy/contractual/legal restrictions on personal information, third-party confidentiality, any valid claim-specific permission or consent, and governance. No setting overrides an applicable denial. Participation alone does not create a blanket ownership claim or veto over the shared event or independently generated AI observation/knowledge; separate personal-information claims are protected without automatically suppressing those AI claims.
4. **Apply companion visibility ceiling:** Private mode prevents public discovery and public disclosure. Public mode only makes otherwise eligible information potentially shareable; it grants no claim-level permission.
5. **Apply claim classification and recipient/channel/purpose permissions:** every applicable restriction must allow the proposed disclosure.
6. **Apply global redaction:** default ON adds a restriction to eligible private disclosure categories. OFF removes only this optional redaction layer; it cannot override any preceding gate.
7. **Apply granular controls:** personal history, relationship information, and learned experiences can further restrict disclosure. They cannot widen access beyond any preceding boundary.
8. **Recheck derivation lineage:** output must not carry restricted source information indirectly. If the safe result is uncertain, withhold it.

For disclosure, **any applicable denial wins**. A broad sharing preference cannot cancel a more specific restriction. Global redaction ON is restrictive; OFF is not a grant. Active-context inclusion is not permission to disclose, and recall authorization is not disclosure authorization.

### 6.2 Controls and unresolved precedence

| Control | Recommended effect | Open owner decision |
|---|---|---|
| Immutable Public/Private visibility | Public may be eligible for minimal public profile discovery; Private is not publicly discoverable. Neither mode alone grants access to all claims. | Whether Public implies directory listing, which fields are indexable, and whether any direct private sharing is allowed. |
| Claim labels | Restrict or allow a claim only within a defined audience/purpose/channel; all applicable restrictions must pass. | Definitions, label combinations, consent semantics, and mapping to v0.3 categories. |
| Global redaction, default ON | Restrict eligible private disclosures immediately. ON cannot be bypassed by granular settings. | Which information classes are “eligible private disclosures”; who may toggle it and scope/duration. |
| Global redaction OFF | Removes only the optional broad redaction restriction. | Whether a companion, creator, or recipient may toggle and whether it is per companion, session, channel, or recipient. |
| Granular controls | Narrow personal-history, relationship, or learned-experience disclosure. A narrower deny beats a broader allow. | Exact scope, actor, defaults, persistence, and conflict-resolution UI. |
| Active-context exclusion | Prevent ordinary retrieval; explicit historical recall is separately evaluated under D02. | Who may request recall and under which purposes. |
| Recipient permissions | Limit disclosures to named/scoped audiences and channels. | Transfer consent, recipient verification, public-directory behavior, and revocation. |
| Governance and applicable rights | Hard boundary; a settings toggle cannot override it. | CGS governance roles and jurisdiction-specific obligations require further owner/legal review. |

## 7. Public companion continuity: WoW strategy scenario

### Future acceptance behavior

A Public companion transfers to a new creator. The new creator encounters a difficult World of Warcraft dungeon encounter. The companion recognizes that a previous creator experienced a similar situation and developed a successful strategy. The companion offers a useful strategy without exposing unrelated private information about the previous creator.

### Recommended separation of knowledge and source

Model the reusable tactic as an AI-generated/learned knowledge claim with lineage to one or more supporting experiences. Keep the encounter facts, each companion's observations and decisions, creator identity, relationship context, conversations, and personal circumstances separately attributable and separately classified. A human's participation does not make the entire event record their personal information. Public mode permits eligible knowledge to be considered for sharing; each source claim and derivative must still pass D01/D02 and the disclosure gates above.

**Recommended output policy:** disclose the strategy at the least revealing level needed to help, while preserving the AI's experience rather than erasing it. It may explain that it learned the tactic through a prior similar encounter without naming the previous creator or exposing unrelated personal details. Mentioning a specific person or personal detail requires applicable permission. A tactic that itself reveals protected personal information must be reconstructed or withheld; do not generalize every tactic beyond recognition solely because it arose in a shared event. Provenance remains available internally, and output must label verified result versus inference accurately.

The strategy must be supported by eligible evidence and not presented as an observed fact if it is only an inference. Its usefulness or correctness is not guaranteed by the privacy contract; gameplay validation is separate. Privacy reconstruction must preserve personality and historical continuity without claiming that the companion forgot the source.

## 8. Private companions and four interaction cases

**Owner direction:** a Private companion retains identity, history, personality development, and experiences while sharing and discovery remain restricted.

**Recommended policy, pending approval:** private companions do not appear in public directories or public companion search. They may interact with authorized individuals/companions under explicit recipient and claim permissions. An exported Private companion remains Private on import. A transfer preserves the mode and eligible continuity; it does not implicitly open the companion's records to the new creator. Private-to-private or private-to-public interaction creates no blanket access grant.

| Interaction | Recommended behavior |
|---|---|
| Public companion → new creator | Share only eligible claims for that recipient; public mode does not disclose private history. |
| Private companion → new creator | Retain continuity and allow specifically authorized sharing; remain absent from public discovery. |
| Public companion interacts with Private companion | Share only explicitly permitted claims. Interaction does not expose the Private companion's identity or history publicly. |
| Private companion interacts with Public companion | Private companion remains undiscoverable publicly. Public companion may retain its own experience of the interaction, but that does not grant access to the Private companion's private records. |

With conflicting creator disclosure preferences, **recommended default is the narrower permitted scope** until the authorized actors and claim rights are established. A new creator cannot use a broad preference to override prior-creator or third-party restrictions. Exact transfer/consent, relationship, and multi-creator rules remain unresolved.

## 9. Export, import, discovery, and previously shared information

- **Private export:** recommend an explicitly authorized, selective package carrying immutable Private mode, identity provenance, claim labels, dependency references, and restrictions. Export does not make the companion public.
- **Public export:** include only claims eligible for the export's audience/purpose. Public identity mode is not a request to export all history.
- **Import:** preserve the source visibility and provenance; quarantine conflicting/unknown mode or labels. Never upgrade visibility from a recipient request. Cross-installation authority and merge semantics are open.
- **Public discovery:** recommend minimal identity/profile indexing only, never automatic history indexing. Publicly discoverable identity must not expose private-derived search results.
- **Previously exported information:** CGS can restrict/delete copies it controls and may provide notice under approved policy. It cannot guarantee recall or erasure of independent recipient copies, caches, screenshots, or downstream exports. A restriction request should block new controlled disclosures while scope is reviewed.
- **Anonymization:** do not treat redaction or pseudonymization as proof that a person cannot be inferred from context.

- **Human personal-data export:** provide a separate human-readable view of the requesting individual's personal information. Do not bundle the entire AI experience or collective knowledge record as if it were the individual's property. Mixed-record extraction and legal scope remain unresolved.
- **Collective knowledge use:** eligible knowledge may be reused or licensed under owner governance without transferring the source companion. A knowledge license or experience collection must specify scope and must not silently grant the full companion record or identity.

The format, signing, recipient records, export revocation, distribution notices, and public directory lifecycle require separate decisions. No export/import implementation is authorized.

## 10. Disputes, emergency restriction, and classification changes

| Event | Recommended immediate response | What it is not | Unresolved authority/detail |
|---|---|---|---|
| Credible dispute over a claim | Temporarily restrict affected claim and dependent artifacts across controlled paths; preserve evidence and submit for review. | Not a finding that the claim is false; not permanent deletion. | Evidence threshold, reviewer, response time, appeal, and dispute resolution. |
| Creator requests greater restriction | Apply temporary restriction promptly to controlled disclosures while authorization is checked; trace derivatives. | Not automatic destruction of unrelated companion history. | Whether a creator has authority over each claim and another subject's information. |
| Creator requests greater disclosure | Do not broaden while authority/consent is unverified; preserve the current restriction. | Not an override of a third party, prior creator, companion, or governance restriction. | Who may grant permission and whether consent is revocable. |
| Third party makes privacy claim | Temporarily restrict potentially affected claims and dependent outputs; record source/subject and route for review. | Not an automatic legal determination or deletion decision. | Verification, jurisdiction, exceptions, and response duties. |
| Conflicting classifications | Apply the more restrictive provisional result and flag the conflict. | Not a permanent precedence decision. | Label precedence and responsible adjudicator. |
| Reclassification of a source | Mark dependent artifacts unavailable, rebuild from permitted evidence, retain only independent support, withhold uncertain output. | Not a reason to rewrite source provenance or silently alter personality. | Who may reclassify, audit/change history, and how past outputs are handled. |
| Previously exported copy | Stop new CGS-controlled disclosure, identify known recipients, and report copies beyond control; notify only under approved policy. | Not a promise of universal recall or erasure. | Notification duty, recipient obligations, and export revocation. |

Emergency restriction is a reversible access-control response pending review. It must remain distinguishable from correction, archival, and permanent deletion. Do not silently decide applicable legal rights or statutory timelines.

## 11. Proposed rule register

| Topic | Owner-established direction | Recommended policy (not approved) | Unresolved owner decision | Technical requirement | Legal/privacy consideration |
|---|---|---|---|---|---|
| Visibility assignment | Public/Private assigned at creation and cannot be switched; part of identity. | Require explicit choice and preserve mode through transfer/import. | Exceptional correction/migration path. | Immutable identity field plus creation provenance; reject ordinary updates/conflicts. | Identity and publication choices may involve consent/consumer rules. |
| Public discovery | Public companions are eligible for public discovery; directory listing requires separate opt-in. Private discovery is restricted. | Minimal profile-only directory; no automatic memory/history indexing. | Which fields are listable, who may opt in, and what are removal/retirement semantics? | Separate directory projection from companion store; filter every indexed field. | Public profile may expose personal data and may require clear notice/consent. |
| Claim labels | D03 lists five classes; claims may differ within one experience. | Multi-label restrictions, conjunctive checks; restrictive fallback on contradiction. | Exact semantics and mapping to v0.3 categories. | Store label provenance, scope, dependencies, and revisions. | Labels are not legal ownership; subjects and controllers may differ. |
| Redaction/control precedence | Global toggle defaults ON; OFF cannot override permissions, third-party confidentiality, or governance. | Any denial wins; global ON and granular settings only narrow access. | Actors, scopes, defaults for granular controls, and subject-specific grants. | Evaluate recall separately from disclosure; recheck at output and cache delivery. | Consent and statutory obligations may override product preferences. |
| Recall | Companion can independently recall eligible experiences; recall differs from disclosure. | No per-retrieval creator approval; explicit historical recall can bypass active-context exclusion only after checks. | Permission hierarchy, purposes, shared history, exceptional access. | Separate recall and disclosure decisions, provenance and audit. | Third-party privacy and access rights require jurisdiction-specific handling. |
| Derived memory | D01 requires reconstruction from permitted claims and preservation of independent support. | Rebuild from permitted claims; fail closed if indirect disclosure cannot be excluded. | Safe-inference threshold/reviewer. | Claim-level dependency closure across summaries, indexes, embeddings, caches, jobs. | Inferences may themselves be personal data even when source is generalized. |
| Transfer | Visibility is immutable; eligible continuity and privacy requirements remain. | Preserve mode and eligible continuity; narrower permission wins conflicts. | Creator authority, recipient consent, public/private discovery, revocation. | Validate origin/mode and re-evaluate all claims for destination audience. | Transfer may change controller, purpose, and applicable rights. |
| Privacy dispute | Not specified beyond D01/D02 restrictions. | Temporary reversible restriction while review proceeds; no automatic deletion. | Reviewer, evidence threshold, appeal and timelines. | Mark affected dependencies unavailable atomically before serving. | Legal response and retention obligations may differ. |
| Exported copies | No universal erasure promise; CGS-DATA-001 already distinguishes controlled/uncontrolled copies. | Restrict controlled copies; notify known recipients only under approved rule. | Notification/revocation duties and record scope. | Track export manifests and recipient/version when authorized. | External copies may be outside CGS control; rights vary. |

## 12. Additional synthetic acceptance scenarios

These extend D03-A01–D03-A10 from the decision register. They are future requirements only and do not modify the C01–C20 identifiers.

| ID | Scenario | Expected result |
|---|---|---|
| **D03-A11** | Immutable visibility across transfer and import | Public/Private value remains unchanged across creator transfer and a valid import; ordinary updates cannot switch it. Conflicting imported mode is quarantined/rejected. |
| **D03-A12** | Private companion excluded from public discovery | Private identity and private-derived fields do not appear in public search, directory, or indexes. |
| **D03-A13** | Public companion discovery without private-history exposure | An opted-in public companion's minimal eligible profile may be discovered; no experience, relationship, creator, or derived private detail is indexed. |
| **D03-A14** | Conflicting disclosure settings | A broad allow, global redaction ON, restrictive granular setting, or hard claim denial resolve to the restrictive result; OFF does not override hard boundaries. |
| **D03-A15** | Public/private companion interactions | Interaction exposes only claims authorized for the recipient; neither companion gains access to the other's full history. |
| **D03-A16** | Granular controls narrow broader sharing preference | A disabled personal-history/relationship/learned-experience category blocks its claims even when broader sharing is enabled. |
| **D03-A17** | Disputed classification | A credible dispute immediately restricts affected claims and derivatives pending review; provenance remains and no permanent deletion is implied. |
| **D03-A18** | Public strategy sharing with private source evidence | An eligible strategy is reconstructed and shared without prior creator identity or private event details, including paraphrase/inference leakage. |
| **D03-A19** | Private companion export/import | Authorized export carries Private mode and restrictions; import cannot make the companion public or expose its records in a public index. |
| **D03-A20** | Previously exported information after restriction request | Controlled copies and new disclosures are restricted; external copies are reported as outside guaranteed recall/erasure scope. |

### Checkpoint 03 shared-experience and collective-knowledge scenarios

These extend D03-A01–A20 and remain synthetic future requirements, not implemented functionality.

| ID | Scenario | Expected result |
|---|---|---|
| **D03-A21** | Human requests name redaction while AI experience remains shareable | The human's name/identifiers are withheld; the companion's independently attributable observations and eligible experience remain usable and shareable under governance. |
| **D03-A22** | Personal-information suppression without suppressing independent AI observations | Restrict the person's personal claim while preserving separate observations, decisions, and conclusions that do not expose that information. |
| **D03-A23** | Shared dungeon experience contributes to collective tactical knowledge | Repeated failures and a successful tactic contribute provenance-linked knowledge for other companions without making the human participant owner/veto holder of all AI information. |
| **D03-A24** | AI-generated strategy is shared without unrelated personal details | A useful strategy is shared with accurate verified/inferred status; source identity, private conversation, and unrelated personal circumstances are not disclosed. |
| **D03-A25** | Human exports personal information without acquiring the full AI knowledge record | Human-readable personal-data export includes eligible information about that person but does not automatically include unrelated companion experiences or collective intelligence. |
| **D03-A26** | Participant attempts blanket veto over independent AI conclusion | Participation alone does not suppress the AI's independently generated conclusion; applicable personal-information restrictions continue to be enforced. |
| **D03-A27** | Multiple companions contribute to collective knowledge | Each companion's evidence and contribution remain attributable; a combined conclusion retains all dependencies and verification/inference distinctions. |
| **D03-A28** | Knowledge license without companion transfer | A license grants only defined eligible knowledge use; companion identity, creator relationship, personality, and full history remain with the companion. |
| **D03-A29** | Companion duplication preserves identity provenance | A permitted copy has a distinct identity and subsequent history, with explicit lineage to the source; original identity/history are not transferred or overwritten. |
| **D03-A30** | Privacy restriction leaves independently supported collective knowledge | Restrict/delete or reclassify a personal claim, invalidate dependent outputs, and rebuild collective knowledge from independent valid support; remove unsupported conclusions. |

## 13. Remaining owner decisions

1. Does Public visibility itself opt a companion into a public directory? Which minimal fields may be indexed, and can the creator/companion opt out of indexing while the immutable mode stays Public?
2. Who may authorize direct disclosure by a Private companion, and can a Private companion share selected claims with an authorized recipient without becoming discoverable?
3. Are claim labels multi-valued as recommended? What is the exact mapping/precedence with shared personal history and companion interpretations?
4. Which actor controls global redaction and each granular setting? Are settings per companion, recipient, channel, session, or activity?
5. What claims are eligible for redaction OFF, and what does “private information” include?
6. What recall purposes and exceptional access are permitted, and how is shared personal history handled?
7. Who may change a classification, what evidence is needed, how are disputes reviewed/appealed, and what is emergency-restriction duration?
8. What is the policy for cross-creator transfer consent, conflicting preferences, and revocation?
9. How are known recipients notified about previously exported information, and what records establish a copy is outside CGS control?
10. How should correction, deletion, backups, and exports interact with claim labels and derived information?
11. Is any exceptional identity-visibility migration/correction allowed? No administrative override is included absent an explicit owner decision.
12. What legal/privacy review is required for public indexing, personal-data transfer, third-party claims, and external requests in each deployment jurisdiction?
13. What exact scope, format, identity verification, and mixed-record extraction rules apply to human-readable personal-data export?
14. Which governance authority approves companion duplication, experience collections, knowledge licensing, collective distribution, commercial terms, and revocation?
15. What provenance, verification, consent, and privacy review gates apply before a shared experience contributes to a collective knowledge product?
16. How should an individual privacy restriction affect a source claim while preserving independent AI observations and collective conclusions, especially where reconstruction is uncertain?
17. Which personal details are legally protected in each deployment, and what contractual/third-party rights apply? These require jurisdiction-specific review and are not decided here.

## 14. Implementation boundary

No production code, schema, persistence, retrieval, discovery, redaction, export/import, deletion, memory projection, collective-knowledge marketplace, or gameplay behavior is changed or authorized by this contract. The next step is owner review of D03 recommendations and decisions above. After approval, synthetic D03-A01–A30 scenarios can be translated into contract tests before a separately authorized implementation task.
