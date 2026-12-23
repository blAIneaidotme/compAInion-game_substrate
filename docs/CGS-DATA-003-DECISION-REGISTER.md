# CGS-DATA-003 — Lifecycle Decision Register

**Checkpoint:** 01
**Date:** December 22, 2026
**Repository baseline:** `integration/cgs-unified` at `e952208c51feb8f343a84324306d7076231ec066`
**Architecture:** CGS-ARCH-001 v1.1, approved directional baseline
**Lifecycle policy:** CGS-DATA-001 v0.3, owner-approved lifecycle design baseline
**Validation input:** CGS-DATA-002 synthetic lifecycle contract validation
**Status:** Owner-approved directions and owner-directed decisions recorded; detailed contracts remain open

## Purpose and authority

This register records the first three owner-resolved lifecycle decisions and their architectural consequences. It refines CGS-DATA-001 v0.3 without rewriting that document or changing its version or approval status. CGS-ARCH-001 v1.1 remains the architecture authority. CGS-DATA-002 remains evidence from synthetic tests only; passing model tests do not establish production behavior.

Classification terms:

- **Owner-approved direction:** an explicit owner direction that guides the contract; detailed mechanisms may remain open.
- **Owner-directed architectural decision:** an explicit product direction that requires a more complete contract before implementation.
- **Unresolved:** a question deliberately left open for a later decision.
- The acceptance scenarios below are proposed future requirements, not implemented behavior or authorization to implement it.

## D01 — Claim-level privacy precedence

**Status:** Owner-approved direction

### Decision

Privacy classifications apply at the individual-claim level. A whole experience record may contain claims with different classifications. Derived memories inherit restrictions from their supporting information and dependency lineage.

### Required behavior

1. Reconstruct mixed-privacy memories from permitted claims when safe separation can be established.
2. Preserve independently supported interpretations and personality development when a restricted claim is withheld or removed.
3. If safe separation cannot be established, withhold the affected memory until reconstruction or review.
4. Prevent paraphrase, aggregation, or indirect inference from disclosing restricted source details.
5. Keep privacy filtering distinct from deletion. Filtering restricts use or disclosure; it does not remove historical information.

### Architectural implications

- Privacy labels and supporting claim IDs must flow through derivations, summaries, retrieval indexes, caches, and queued work.
- A derived record cannot become less restricted merely by changing its type or wording.
- Rebuild should use permitted evidence and preserve independent support; when the implementation cannot prove safe separation, it fails closed.
- The synthetic CGS-DATA-002 model conservatively withheld an entire mixed-class derived artifact. That is a tested safety fallback, not a requirement to suppress separable shareable claims forever. Production reconstruction/redaction remains to be specified.

## D02 — Historical recall authority

**Status:** Owner-approved direction

### Decision

Companions have independent recall authority over eligible personal experiences. Recall is subject to privacy, active-context preferences, and governance. Permission to recall and permission to disclose are separate decisions.

### Required behavior

1. A companion may recall eligible experiences without asking the current creator for permission on every retrieval.
2. Explicit fresh-context preferences restrict ordinary retrieval.
3. An authorized historical-recall operation can retrieve eligible context after reset, subject to applicable privacy rules.
4. Current creators cannot override another individual's applicable privacy restrictions.
5. CGS enforces the applicable rules while avoiding needless suppression of eligible companion continuity.

### Architectural implications

- Retrieval should make a decision about whether a companion may use a claim; disclosure separately decides whether the claim may be shown, spoken, exported, or shared with a recipient.
- Context exclusion is an ordinary-retrieval control, not deletion. An explicit historical recall may be separately authorized, but must still enforce privacy and governance.
- Creator configuration is not a blanket permission to expose another person's information.
- No recall API, privacy filter, or disclosure path is implemented by this decision record.

### Open under D02

The precise permission hierarchy, exceptional access rules, purpose limits, treatment of shared personal history, authorization/audit model, and interaction with emergency or legal obligations remain unresolved.

## D03 — Immutable visibility and configurable disclosure

**Status:** Owner-directed architectural decision; detailed contract required

### D03-A — Creation-time companion visibility

Each companion receives a permanent visibility mode at creation: **Public** or **Private**. The selected mode cannot subsequently be switched. It belongs to stable companion identity, not mutable personality or creator configuration.

Public visibility permits eligible history and knowledge to be retained and appropriately shared across creator transfers. It does not make every claim public or override individual privacy classifications. Private visibility preserves identity, history, personality development, and experiences while restricting discovery and sharing.

**Public-transfer example:** A companion previously helped one creator overcome a difficult World of Warcraft dungeon encounter. After transfer, it recognizes a similar situation and offers the successful strategy. It may share the strategy without disclosing unrelated private information about the previous creator. This is a future acceptance requirement, not hardcoded behavior.

### D03-B — Claim-level handling classifications

Individual claims must support at least:

- Public/shareable.
- Private.
- Creator-confidential.
- Third-party confidential.
- Companion-private.

These are information-handling labels, not legal ownership categories. One experience may contain claims with multiple labels. A public companion designation does not reclassify its claims. The mapping and precedence between these labels and CGS-DATA-001 v0.3 categories (including shared personal history and companion interpretations) require the detailed D03 contract.

### D03-C — Configurable disclosure controls

The system must distinguish an identity's immutable Public/Private visibility from mutable disclosure controls. The proposed control surface includes:

- A global private-information redaction toggle, default **ON**.
- More granular controls for personal history, relationship information, and learned experiences.
- Claim-level enforcement and dependency-aware filtering of derived memories and summaries.

With redaction ON, eligible private disclosures are restricted immediately. Turning it OFF cannot override underlying permissions, third-party confidentiality, or applicable governance. Redaction does not delete history. Anonymization is not proof that information is non-identifiable. Information previously published or copied independently cannot be promised erased universally.

### D03-D — Architectural implications

- Store immutable visibility with stable identity and prevent ordinary configuration updates from changing it.
- Keep identity visibility, claim classification, active-context inclusion, recall authority, disclosure permission, and deletion as separate concepts.
- Evaluate disclosure at claim granularity and propagate applicable restrictions through every derived artifact and delivery path.
- Transfer policy must preserve eligible public-companion continuity while applying claim-level restrictions. Private-companion history remains retained but is not automatically discoverable or shareable.
- The user-facing semantics, authorization, persistence, migration, and audit behavior of the redaction toggle and granular controls need a detailed contract before implementation.

### D03 detailed contract checkpoint

The proposed detailed contract is in [CGS-DATA-003 D03 Privacy and Disclosure Contract](CGS-DATA-003-D03-PRIVACY-DISCLOSURE-CONTRACT.md). It recommends, but does not approve, multi-label claim restrictions, deny-wins disclosure evaluation, minimal profile-only public discovery, immutable visibility across transfer/import, temporary restriction during credible privacy disputes, and dependency-aware reconstruction. The recommendations do not change D03's status: it remains owner-directed with detailed contract and owner decisions required.

The contract extends the scenario set with **D03-A11–D03-A20**. These are proposed synthetic future requirements, not implementation authorization.

### Checkpoint 03 — shared experience, AI governance, and collective knowledge

**Owner-directed architectural/governance principle:** the owner governs the CGS architecture and its AI participants. AI decisions, observations, experiences, interpretations, and independently generated knowledge belong to the system's governed information domain under established owner policies. This does not grant AI entities legal personhood or independently acquired legal ownership.

The owner explicitly distinguishes four domains: human personal information; shared experience records; AI-generated observations, decisions, and interpretations; and collective intelligence. Human participants can exercise applicable privacy controls over personal information and must be able to retain/export their own personal information in human-readable form. Participation alone does not give a person ownership or blanket veto over the companion's independently generated experience, observation, decision, or knowledge. Protecting identity/details must not automatically suppress the AI experience or collective learning. Collective knowledge may become a governed commercial asset, subject to applicable personal privacy, contract, and third-party rights.

Public companions are eligible for public discovery, but directory listing is a separate opt-in. Private companions may contribute the AI's independently generated knowledge to collective intelligence without exposing protected personal information. The private/public mode remains distinct from claim privacy, context, recall, and disclosure.

The detailed contract [distinguishes transfer, duplication, knowledge licensing, experience collections, and collective intelligence commercialization](CGS-DATA-003-D03-PRIVACY-DISCLOSURE-CONTRACT.md). Commercialization authority belongs to the owner's governance/authorization model; companions do not independently decide whether knowledge is exchanged. None of these operations is implemented or authorized here. The contract adds **D03-A21–D03-A30**; all are future synthetic requirements.

Detailed mechanics remain open: human export scope and format; directory fields; source attribution and privacy filtering; classification and dispute authority; commercial approval, license scope and revocation; duplication lineage; and applicable legal/third-party obligations. These owner-directed principles must not be inflated into unspecified legal conclusions.

## Decision and dependency summary

| Decision | Status | Established direction | Detailed contract still needed |
|---|---|---|---|
| D01 | Owner-approved direction | Claim-level privacy; reconstruct from permitted evidence; preserve independent support; withhold when safe separation is uncertain; privacy filtering is not deletion. | Derivation metadata, reconstruction/redaction rules, indirect-inference tests, review and invalidation semantics. |
| D02 | Owner-approved direction | Companion has independent eligible recall; recall and disclosure are separate; fresh-context limits ordinary retrieval; privacy remains authoritative. | Permission hierarchy, shared-personal history, exceptional access, purpose/audit rules, dispute handling. |
| D03 | Owner-directed architectural decision; detailed contract required | Immutable creation-time Public/Private visibility; claim-level classifications; configurable redaction with default ON and granular categories. | Public/private discovery and transfer rules, class precedence, control precedence, actor authority, disputes, exports/copies, correction/deletion behavior. |

## New proposed future acceptance scenarios

These identifiers are separate from CGS-DATA-001 C01–C20. The scenarios are synthetic requirements for a future contract suite and are not implemented or implementation authorization.

| ID | Scenario | Expected result |
|---|---|---|
| **D03-A01** | Public companion transfer with eligible historical knowledge | Same stable public identity transfers and can use/share an eligible prior learned strategy with the new creator, subject to claim permissions. |
| **D03-A02** | Public companion transfer with creator-private information withheld | Eligible strategy remains usable while unrelated previous-creator confidential details are neither retrieved for disclosure nor exposed. |
| **D03-A03** | Private companion transfer with restricted discovery | Identity and eligible history persist, while public discovery and sharing remain restricted according to private visibility. |
| **D03-A04** | Mixed-classification experience | A shareable claim remains available while creator-confidential, third-party-confidential, or companion-private claims in the same experience are filtered. |
| **D03-A05** | Global redaction enabled | Default-ON redaction immediately restricts eligible private disclosures across applicable delivery paths. |
| **D03-A06** | Global redaction disabled | Turning redaction OFF does not bypass claim permissions, third-party confidentiality, governance, or recipient restrictions. |
| **D03-A07** | Granular relationship-history disclosure | Relationship-history control filters relationship claims independently while preserving allowed non-relationship claims. |
| **D03-A08** | Derived-memory reconstruction after classification change | Reclassifying a supporting claim invalidates dependent artifacts; permitted content is reconstructed, and inseparable content is withheld. |
| **D03-A09** | Public strategy sharing without private source details | The successful WoW strategy is conveyed without identifying or revealing unrelated confidential source details; paraphrase and indirect inference are tested. |
| **D03-A10** | Personality continuity across disclosure changes | Changing redaction or granular disclosure settings does not change stable identity, personality, or personality development. |

## Unresolved decision register

Carry these forward; this document does not settle them:

1. Historical recall permission hierarchy and exceptional access.
2. Shared personal history classification, consent, disclosure, and transfer behavior.
3. Authorization, audit, reversibility, and dispute handling for classification changes.
4. Public/private companion discovery and transfer restrictions, including eligible exceptions.
5. Privacy dispute resolution and responsible reviewing actor.
6. Precedence among global redaction, granular controls, claim permissions, recipient scope, and governance.
7. Handling and limits for previously exported or independently copied public information.
8. Correction, reclassification, and deletion of classified claims and controlled derivatives.
9. Mapping and precedence between the v0.3 privacy taxonomy and D03 claim labels, including companion-private and shared personal history.
10. Authority, audit, persistence, and availability behavior for visibility and disclosure settings.

No unresolved item should be filled in by a synthetic test or implementation convenience. A later decision checkpoint should define the contract and acceptance coverage before lifecycle functionality is authorized.
