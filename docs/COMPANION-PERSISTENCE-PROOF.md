# Two-Companion Persistence Proof

**Status:** Implemented proof; offline validation only  
**Architecture authority:** [CGS-ARCH-001 v1.1](CGS-ARCH-001.md), owner-approved directional baseline  
**Scope:** Persistent identity/configuration, experience provenance and integrity, synthetic attribution, and directional record isolation

## Purpose and limits

This proof establishes that two companion identities and their separately attributed records can be saved, recovered after process restart, and changed independently. It does not implement or demonstrate cognition, personality development, autonomy, autobiographical memory quality, relationship evolution, or live gameplay. Fixture interpretations and relationship values in tests are synthetic data.

The proof follows the owner-approved contract dependency order: identity and embodiment references; personality and motivation; experience and memory; governance; relationships; cognition; collective coordination. Only identity/configuration and minimal experience and relationship record persistence are in scope here. Creator safeguards remain an explicit owner decision.

## Storage decision

`compainion_config.persistence.CompanionStore` uses SQLite through Python's standard-library `sqlite3`. SQLite provides transactions, foreign-key checks, stable primary keys, and atomic individual writes without adding a runtime dependency. The default database path is `$XDG_DATA_HOME/compainion-game-substrate/companions.sqlite3`, or `~/.local/share/compainion-game-substrate/companions.sqlite3` when `XDG_DATA_HOME` is unset. Importing the module creates no data. Callers can supply an explicit path; tests use isolated temporary directories. On POSIX, the app directory is created with restrictive permissions and the database file is set to owner read/write.

The store currently uses `PRAGMA user_version = 2`. Companion and relationship records use record version 1; experience records use version 2. Unknown schema versions fail closed with `UnsupportedSchemaVersion`. A transactional migration from database schema v1 preserves legacy experience rows while marking their provenance and event-time semantics unknown. Corrupt JSON or invalid record values raise `CorruptRecordError`. The store does not silently repair data.

## Data model

| Table / record | Key | Persisted fields and purpose |
|---|---|---|
| `companions` / `CompanionProfile` | Stable `companion_id` from `CompanionIdentity` | Name, existing `CompanionConfiguration` values, creator purpose and provenance, creator-configured preferences, current motivation, temporary-state snapshot, record schema version, timestamps, and optimistic revision. These concepts stay distinct. No game character identifier is used as the companion key. |
| `experiences` / `ExperienceRecord` | `experience_id` | Companion foreign key, optional event/session refs, provenance class, source identity, observation timestamp, event timestamp and confidence, independent verification state/evidence, `synthetic` or `observed` source class, fixture class, record timestamp, payload, and optional same-owner supersession link. Two companions exposed to one event receive separate IDs and owners. Duplicate identical IDs are idempotent; conflicting content for an existing ID raises `DuplicateRecordError`. |
| `relationships` / `RelationshipRecord` | Directional `(source_companion_id, target_companion_id)` | Stable relationship record ID, separate source/target foreign keys, state payload, provenance, evidence class, timestamp, and schema version. A-to-B and B-to-A are distinct rows. Conflicting duplicate directions are rejected rather than overwritten. |

JSON object fields are validated as JSON-compatible at construction and decoded on read. Companion writes use a transaction and revision check; stale configuration updates raise `RevisionConflictError`. Experience and relationship writes each use a transaction and foreign keys. Operational `EventJournal`, CureCapture, and diagnostic data are not used as autobiographical experience records.

## Experience provenance and integrity contract

The `provenance_class` values are distinct and must not be substituted for one another:

| Classification | Meaning |
|---|---|
| `direct_participation` | The owned companion participated in the referenced event. This is not inferred merely from being in the same session or party. |
| `direct_observation` | The companion's observation channel recorded the event; the companion did not participate. |
| `reported_information` | A source reported that an event happened. It records the report, not an automatic truth claim about the event. |
| `inference` | A system or companion derived a conclusion from other information. It remains separate from source evidence. |
| `unverified_claim` | A claim exists but the source or accuracy has not been established. It can be stored without an event/session reference, but remains explicitly unverified. |

`evidence_class` (`synthetic`/`observed`) describes the data source class, not the companion's relation to the event. Synthetic evidence is marked as a fixture. `source_identity` identifies a reporter, observation source, or other origin when known; null means unknown/unrecorded and is never filled by assumption. Direct participation, direct observation, reporting, and inference require at least one event or session reference. Observation time (`observed_at`) is separate from event time (`occurred_at`). Event-time confidence is `known`, `approximate`, or `unknown`; a legacy time migrated from v1 is retained but marked unknown because its semantics were not explicit.

`verification_status` is independently one of `unverified`, `corroborated`, `verified`, or `disputed`. Any non-unverified status requires explicit non-empty `verification_provenance`. Storage alone never promotes a record. An inference may only be marked corroborated/verified with separately supplied provenance; its provenance class remains `inference`. These fields are assertions from the record producer: the store validates shape and presence, not the truth or quality of verification evidence. A verified label is not independent proof that the event occurred.

Experience IDs identify immutable records. Repeating the same ID and same content is idempotent; same ID with different content is rejected. Different reports for one event use different IDs and remain separately owned and queryable; the store does not decide which report is correct. Conflicts can be explicitly marked `disputed` with supporting provenance. It does not create or merge a canonical event entity.

Corrections are new records with `supersedes_experience_id`. The referenced record remains unchanged; the link must point to an existing record owned by the same companion. Reads derive the earlier record's `superseded_by` list from successor links. Multiple successors are preserved as a conflict/branch for later review rather than collapsed. Supersession is not deletion and does not rewrite derived memory. Multiple companions participating in one event each retain independent IDs, evidence, timestamps, and ownership. Shared `event_id` values do not merge their experience records.

## Retention, deletion, export, and backup

The current store has no expiry, delete, export, or backup API. Records remain in the local database for as long as the database remains; this is prototype behavior, not an owner-approved retention period or a guarantee of permanent retention. No derived memory projection currently exists.

| Mechanism | Consequence and limitation | Current disposition |
|---|---|---|
| Physical deletion | A row delete can remove the primary record from the active database, but SQLite free pages, journals, filesystem snapshots, backups, exports, and SSD remapping may retain copies. A full file deletion is broader but also cannot establish removal from copies or backups. | No deletion path is implemented. Do not claim physical erasure. A future policy must specify derived-record, export, backup, and replica handling. |
| Cryptographic erasure | Per-record encryption and destruction of all relevant keys can make encrypted copies unreadable, but requires a key hierarchy, safe key handling, backup design, migration, and coverage of indexes/metadata. | Not implemented and requires owner approval before any encryption architecture is selected. |
| Supersession | Preserves the earlier claim and adds a correction lineage for auditability. | Implemented as an append-only link; does not satisfy a deletion request. |

Retention duration, user deletion rights, correction versus erasure, portability format, backup schedule/retention, and post-deletion recovery behavior remain owner decisions. A future derived memory must retain source references and define invalidation/deletion behavior. Deleting a primary record must not be described as deleting derived memories, exports, backups, or replicas unless each is independently handled and verified.

## Integrity and recovery guarantees

Schema v2 is installed for fresh databases. Experience records have record version 2; unchanged companion and relationship records remain version 1. Opening a database schema-v1 migrates experiences transactionally. Legacy rows are preserved, mapped to `unverified_claim`/`unverified`, given unknown event-time confidence, and left without invented observation/record timestamps. Unknown future database or record versions fail closed. The v1-to-v2 migration is tested against a synthetic v1 database.

`CompanionStore.check_integrity()` runs SQLite `integrity_check`, `foreign_key_check`, and application-level decoding/version checks for companion, experience, and relationship records. It returns errors and never repairs data. Missing reads return `None` (or an empty list); malformed records raise `CorruptRecordError`. Experience ownership is enforced by foreign keys, including a composite same-companion constraint on supersession. Writes are transactional; failed writes roll back. There is no backup/restore implementation, automatic repair, corruption reconstruction, or guarantee against loss of the whole database. Restart recovery is validated by the two-companion subprocess test; migration is separately validated offline.

## Proof scenario and tests

`tests/configuration/test_persistence.py` creates two identities with distinct personality configurations, purposes, preferences, motivations, and temporary state. It attributes separate synthetic experience records to the same synthetic event and saves both directional relationship records. It closes the first store and launches a fresh Python process to verify recovery, then tests all provenance classes, verification requirements, timestamp/reference rules, ownership, conflicting reports, duplicate IDs, append-only correction/supersession, schema-v1 migration, malformed records, integrity and foreign-key checks, failed writes, and stale-update rejection.

Run focused tests from the repository root:

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B -m pytest -q -p no:cacheprovider tests/configuration/test_persistence.py tests/configuration/test_model.py
```

Current-task validation results are recorded in `PROJECT_STATUS.md`. The tested scenario uses no live account, player data, server, model, or game connection. Its synthetic interpretations are only fixture values to verify independent ownership and recovery.

## Current limitations and next design work

- The database is a local prototype with schema v2 and one tested v1 migration. Backup/restore, physical or cryptographic erasure, export/portability, and multi-process contention policies remain undefined.
- The `observed` evidence class and all five provenance classes are data-contract options; proof records remain synthetic fixtures. No telemetry is converted into a companion experience.
- `current_motivation` and `temporary_state` are persisted fields, not a goal engine or live controller state.
- Relationship state is an opaque fixture payload, not an emotional model or social engine.
- `CompanionConfiguration` stores configurable behavioral values but does not implement personality interpretation or evolution.
- No cognition, inference runtime, autonomy, governance engine, cross-game embodiment, or live gameplay integration is added.
