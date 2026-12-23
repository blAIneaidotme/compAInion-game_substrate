# CGS-DATA-002 — Synthetic Lifecycle Contract Validation

**Date:** December 22, 2026
**Authority:** CGS-ARCH-001 v1.1 and owner-approved CGS-DATA-001 v0.3
**Status:** Synthetic contract tests; not production lifecycle functionality

## Purpose and boundary

This work translates CGS-DATA-001 v0.3 into an in-memory test model and executable synthetic assertions. It is intended to find inconsistent or underspecified lifecycle behavior before production implementation. The model lives in `tests/contracts/lifecycle_model.py`; tests are in `tests/contracts/test_lifecycle_contract.py`.

The model does not import or call `CompanionStore`. It uses Python dictionaries and synthetic values only. It is not a persistence schema, production API, backup service, deletion mechanism, retrieval system, memory engine, or approved implementation design. CompanionStore and SQLite schema v2 were not changed. No real companion/player data or game interaction was used.

Labels in this report:

- **Policy invariant:** requirement taken from CGS-DATA-001 v0.3.
- **Synthetic behavior:** one executable interpretation used to exercise the invariant.
- **Future implementation requirement:** behavior that a production implementation must independently demonstrate.
- **Open decision:** a policy detail the synthetic model cannot decide.

## Synthetic model

The model represents stable companion IDs; creator and versioned personality/purpose configuration; experiences with per-claim provenance and privacy; beliefs/interpretations; directional relationship records; context exclusion and authorized recall; typed derived artifacts; dependencies; queued projection jobs; deletion outcomes; and a staged recovery sequence.

Dependency artifacts cover claims, interpretations, summaries, relationship implications, search indexes, embeddings, caches, and queued work. Deletion invalidates controlled descendants transitively before retrieval. Rebuilds require active evidence; private-class artifacts are not returned by the model's retrieval check. Cross-companion rebuilds are rejected pending review. Queued work rechecks dependencies when run and cannot recreate an artifact from a deleted source.

Recovery advances through integrity, schema, migration, authoritative deletion state, dependencies, deleted-record absence, report generation, and explicit activation authorization. Missing, invalid, corrupt, stale, or referentially inconsistent deletion state fails closed in the model.

These are **synthetic behaviors**, not claims about current CGS runtime behavior. Recovery “manifest” checks model the policy gate only; the model does not provide cryptographic authentication, durable sequencing, independent availability, or tamper resistance.

## C01–C20 acceptance results

All 20 identifiers from CGS-DATA-001 §11's synthetic acceptance matrix have executable assertions. Each test contains synthetic setup, the operation under test, an invariant assertion, and a scenario-specific failure message.

| ID | Policy scenario | Tested invariant | Result |
|---|---|---|---|
| C01 | Transfer with full continuity | Stable identity, configuration, experience attribution, and directional relationship survive transfer. | PASS |
| C02 | Transfer with prior context disabled | Ordinary retrieval excludes prior context while source history remains. | PASS |
| C03 | Context reset without deletion | Reset excludes selected context but leaves experience retained. | PASS |
| C04 | Permanent deletion after reset | Deletion removes source and invalidates its projection; reset is not treated as deletion. | PASS |
| C05 | Previous-creator private information | Shareable history remains available while creator-private claim is withheld. | PASS |
| C06 | FFXI-to-Skyrim continuity | An analogous cross-game experience remains attributable to its originating event. | PASS |
| C07 | Multi-companion relationship history | A→B and B→A are independent. | PASS |
| C08 | Creator account deletion with companion transfer | Account deletion does not cascade to a separately transferred companion. | PASS |
| C09 | Experience correction and memory invalidation | Old projection is stale before retrieval and can be rebuilt from corrected evidence. | PASS |
| C10 | Restore backup containing subsequently deleted records | Newer deletion state is applied before activation. | PASS |
| C11 | Privacy-filtered transfer retaining shareable history | Detail-level filtering preserves the anecdote but excludes private detail. | PASS |
| C12 | Creator-private information remains restricted | Explicit historical recall does not bypass default creator-private exclusion. | PASS |
| C13 | Context reset without personality loss | Identity, personality versions, and historical record survive reset. | PASS |
| C14 | Authorized historical recall after reset | Unauthorized recall fails; authorized recall still applies privacy filtering. | PASS |
| C15 | One-of-many supporting source correction | Stale aggregate is invalidated and can be rebuilt from remaining valid support. | PASS |
| C16 | Deletion of one source supporting several projections | Transitive claim→interpretation→summary→index/embedding/cache chain is invalidated; queued work cannot resurrect it. | PASS |
| C17 | Independent evidence supports conclusion after deletion | A conclusion with independent support can be rebuilt from the remaining source. | PASS |
| C18 | Cross-companion dependency review | Deletion surfaces another companion's dependent artifact without rewriting its independent relationship direction. | PASS |
| C19 | Recovery with valid deletion state | Ordered staging, deletion reconciliation, report, and explicit activation are required. | PASS |
| C20 | Recovery when deletion state is unavailable | Recovery fails closed and staged data remain non-operational. | PASS |

## Adversarial results

Thirty-two adversarial cases passed, including parameterized manifest and recovery-gate cases:

- Identity/configuration: personality edits and successive transfers preserve identity; duplicate identity/import IDs reject; conflicting preference state is not silently merged; multiple directional records survive transfer.
- Privacy: mixed claims are filtered individually; mixed-class derived summaries and third-party interpretations are withheld; allowed anecdotes can survive without confidential detail; reclassification after transfer takes effect.
- Context: reset blocks ordinary retrieval but permits separately authorized eligible recall; repeated reset/restore preserves personality and retained history.
- Dependencies: unknown/self/cyclic references reject; one source's many descendants and multi-level chains invalidate; independent evidence can rebuild supported conclusions; cross-companion rebuild requires review; deleted-source queued work and post-delete correction cannot recreate deleted content.
- Recovery: stale, missing, corrupt, and malformed deletion states fail closed; duplicate deletion is idempotent; missing cross-companion endpoints prevent dependency reconciliation; every recovery gate fails closed when its check fails; interruption and activation-before-gates keep staging non-operational.

The initially failing focused run exposed four synthetic-model defects: mixed-private artifacts were retrievable, cross-companion ownership was not checked on rebuild, and an explicitly corrupt manifest was accepted. The model and assertions were tightened; the final focused run passed. These failures were in the test model, not production code.

## Validation results

Before changes, the full offline suite was run inside the sandbox and reported 16 socket-bind failures because sandbox policy denied local Unix socket binding (215 passed, 1 skipped, 236 subtests). The same command was then run outside the sandbox with approval and established the actual baseline: **231 passed, 1 skipped, 236 subtests passed**. The skip is the opt-in native F1 C++ probe requiring `LSB_SOURCE`.

After adding the synthetic model, the focused run reported **52 passed**: 20 C01–C20 cases and 32 adversarial cases. The final full-suite run reported **283 passed, 1 skipped, 236 subtests passed**. The same F1 probe remained skipped because `LSB_SOURCE` was unset. No tests failed in the final run.

Tests use `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B -m pytest -q -p no:cacheprovider`. The new tests require only existing pytest and Python standard-library facilities. No downloads or new runtime dependencies were introduced.

## Contract ambiguities and gaps surfaced

The tests make one conservative interpretation where the policy does not yet define a complete algorithm. They do not settle the following:

1. **Privacy precedence:** when one derived artifact combines shareable and restricted claims, the model withholds the whole artifact. Production may instead need claim-level reconstruction/redaction. The policy requires not preserving deleted/private details under a new label, but does not define a safe summarization algorithm.
2. **Historical recall authority:** the model uses an explicit authorization flag and always suppresses creator-private and third-party-confidential claims. Actor, purpose, consent, exceptions, and treatment of shared personal history remain open under L-01/L-06.
3. **Classification changes:** the model applies a changed classification immediately. Authorization, audit history, downstream reclassification, and appeal/correction behavior are unspecified.
4. **Correction/deletion races:** the model serializes operations and rejects correction after deletion. Production concurrency, transaction ordering, retries, and idempotency keys need a durable contract.
5. **Cross-companion dependency decisions:** the model flags/rejects rebuild pending review but does not choose whether to redact, retain independent interpretation, or remove a relationship implication. The review authority and resolution outcomes remain open.
6. **Deletion-state trust:** a boolean “valid” and sequence number exercise ordering only. Policy still needs an authoritative source, authentication/key custody, independent availability, recovery exceptions, and deletion-state retention.
7. **Partial restoration:** the model fails dependency reconciliation when an endpoint is missing. Policy permits staging missing/cross-companion references for review; it needs explicit rules for which partial packages can be inspected, exported, or activated after a reviewed resolution.
8. **Claim deletion scope:** current synthetic deletion deletes an entire experience record, not a single claim. Policy should specify whether a claim-level deletion is a first-class operation and how siblings/provenance are preserved.

None of these are silently resolved by a passing test. Owner-approved v0.3 remains authoritative; a synthetic implementation choice is not a policy amendment.

## Recommended production sequence (not authorized here)

1. Resolve privacy, recall, claim-level deletion, cross-companion review, race, and deletion-state authority details.
2. Specify dependency and invalidation contracts independent of a storage technology; include privacy labels and claim-level provenance.
3. Add an isolated production lifecycle component only after separate authorization, leaving CompanionStore schema v2 unchanged until a reviewed migration is explicitly approved.
4. Validate transactional invalidation and no-stale-retrieval behavior before introducing memory projections.
5. Implement deletion-aware backup/recovery only after an approved manifest trust and retention design.

This report and test model do not authorize those steps.
