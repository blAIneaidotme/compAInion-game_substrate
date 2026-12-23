"""Small CGS-owned persistent records for companion identity and isolation.

This module stores configuration and attributed records. It does not implement
cognition, autobiographical memory, relationship simulation, or game control.
"""

from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from datetime import datetime, timezone
from enum import Enum
import json
import os
from pathlib import Path
import sqlite3
from typing import Any, Mapping

from .model import CompanionConfiguration, CompanionIdentity


SCHEMA_VERSION = 2
RECORD_VERSION = 1
EXPERIENCE_RECORD_VERSION = 2


class PersistenceError(RuntimeError):
    """Base exception for persistent companion record errors."""


class UnsupportedSchemaVersion(PersistenceError):
    """Raised when a database or record version is not supported."""


class CorruptRecordError(PersistenceError):
    """Raised when persisted data cannot be decoded or validated."""


class DuplicateRecordError(PersistenceError):
    """Raised when an identifier is reused for different immutable evidence."""


class RevisionConflictError(PersistenceError):
    """Raised when a companion update is based on a stale revision."""


class ProvenanceClassification(str, Enum):
    DIRECT_PARTICIPATION = "direct_participation"
    DIRECT_OBSERVATION = "direct_observation"
    REPORTED_INFORMATION = "reported_information"
    INFERENCE = "inference"
    UNVERIFIED_CLAIM = "unverified_claim"


class VerificationStatus(str, Enum):
    UNVERIFIED = "unverified"
    CORROBORATED = "corroborated"
    VERIFIED = "verified"
    DISPUTED = "disputed"


def _enum_value(enum_type, value, name):
    try:
        return enum_type(value).value
    except (TypeError, ValueError):
        options = ", ".join(member.value for member in enum_type)
        raise ValueError(f"{name} must be one of: {options}") from None


def _optional_timestamp(value: str | None, name: str) -> str | None:
    return None if value is None else _timestamp(value, name)


@dataclass(frozen=True)
class IntegrityReport:
    sqlite_messages: tuple[str, ...]
    foreign_key_violations: tuple[tuple[Any, ...], ...]
    record_errors: tuple[str, ...] = ()

    @property
    def ok(self) -> bool:
        return self.sqlite_messages == ("ok",) and not self.foreign_key_violations and not self.record_errors


def default_database_path() -> Path:
    """Return the user-local default path; importing this module creates nothing."""
    data_home = os.environ.get("XDG_DATA_HOME")
    root = Path(data_home).expanduser() if data_home else Path.home() / ".local" / "share"
    return root / "compainion-game-substrate" / "companions.sqlite3"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def _timestamp(value: str, name: str) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{name} must be an ISO-8601 timestamp string")
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        raise ValueError(f"{name} must be an ISO-8601 timestamp string") from None
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{name} must include a timezone")
    return value


def _json_object(value: Mapping[str, Any], name: str) -> dict[str, Any]:
    if not isinstance(value, Mapping):
        raise ValueError(f"{name} must be a mapping")
    try:
        normalized = json.loads(json.dumps(dict(value), sort_keys=True, allow_nan=False))
    except (TypeError, ValueError):
        raise ValueError(f"{name} must contain JSON-compatible values") from None
    if not isinstance(normalized, dict):
        raise ValueError(f"{name} must be a JSON object")
    return normalized


def _dump(value: Mapping[str, Any]) -> str:
    return json.dumps(dict(value), sort_keys=True, separators=(",", ":"), allow_nan=False)


def _load_object(value: str, name: str) -> dict[str, Any]:
    try:
        result = json.loads(value)
    except (TypeError, json.JSONDecodeError) as exc:
        raise CorruptRecordError(f"invalid JSON in {name}") from exc
    if not isinstance(result, dict):
        raise CorruptRecordError(f"{name} must contain a JSON object")
    return result


@dataclass(frozen=True)
class CompanionProfile:
    """Persisted identity/configuration, with distinct purpose and state fields."""

    identity: CompanionIdentity
    configuration: CompanionConfiguration
    creator_purpose: str
    purpose_provenance: Mapping[str, Any] = field(default_factory=lambda: {"source": "creator"})
    preferences: Mapping[str, Any] = field(default_factory=dict)
    current_motivation: str | None = None
    temporary_state: Mapping[str, Any] = field(default_factory=dict)
    schema_version: int = RECORD_VERSION
    revision: int = 0
    created_at: str = field(default_factory=_now)
    updated_at: str = field(default_factory=_now)

    def __post_init__(self):
        if not isinstance(self.identity, CompanionIdentity):
            raise ValueError("identity must be a CompanionIdentity")
        if not isinstance(self.configuration, CompanionConfiguration):
            raise ValueError("configuration must be a CompanionConfiguration")
        if not isinstance(self.creator_purpose, str) or not self.creator_purpose.strip():
            raise ValueError("creator_purpose must be a non-empty string")
        if self.current_motivation is not None and not isinstance(self.current_motivation, str):
            raise ValueError("current_motivation must be a string or None")
        if type(self.schema_version) is not int or self.schema_version != RECORD_VERSION:
            raise UnsupportedSchemaVersion(f"unsupported companion record version {self.schema_version}")
        if type(self.revision) is not int or self.revision < 0:
            raise ValueError("revision must be a non-negative integer")
        object.__setattr__(self, "creator_purpose", self.creator_purpose.strip())
        object.__setattr__(self, "purpose_provenance", _json_object(self.purpose_provenance, "purpose_provenance"))
        object.__setattr__(self, "preferences", _json_object(self.preferences, "preferences"))
        object.__setattr__(self, "temporary_state", _json_object(self.temporary_state, "temporary_state"))
        object.__setattr__(self, "created_at", _timestamp(self.created_at, "created_at"))
        object.__setattr__(self, "updated_at", _timestamp(self.updated_at, "updated_at"))


@dataclass(frozen=True)
class ExperienceRecord:
    """Immutable, source-attributed record of one companion's experience claim."""

    experience_id: str
    companion_id: str
    event_id: str | None
    provenance: Mapping[str, Any]
    evidence_class: str
    occurred_at: str | None
    payload: Mapping[str, Any] = field(default_factory=dict)
    session_ref: str | None = None
    schema_version: int = EXPERIENCE_RECORD_VERSION
    provenance_class: ProvenanceClassification | str = ProvenanceClassification.UNVERIFIED_CLAIM
    source_identity: str | None = None
    observed_at: str | None = None
    event_time_confidence: str | None = None
    verification_status: VerificationStatus | str = VerificationStatus.UNVERIFIED
    verification_provenance: Mapping[str, Any] | None = None
    fixture_classification: str | None = None
    supersedes_experience_id: str | None = None
    recorded_at: str | None = field(default_factory=_now)
    superseded_by: tuple[str, ...] = field(default=(), compare=False)

    def __post_init__(self):
        for name in ("experience_id", "companion_id"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a non-empty string")
            object.__setattr__(self, name, value.strip())
        for name in ("event_id", "session_ref", "source_identity", "supersedes_experience_id"):
            value = getattr(self, name)
            if value is not None and (not isinstance(value, str) or not value.strip()):
                raise ValueError(f"{name} must be a non-empty string or None")
            if value is not None:
                object.__setattr__(self, name, value.strip())
        if self.evidence_class not in ("synthetic", "observed"):
            raise ValueError("evidence_class must be synthetic or observed")
        if type(self.schema_version) is not int or self.schema_version != EXPERIENCE_RECORD_VERSION:
            raise UnsupportedSchemaVersion(f"unsupported experience record version {self.schema_version}")
        provenance_class = _enum_value(ProvenanceClassification, self.provenance_class, "provenance_class")
        verification_status = _enum_value(VerificationStatus, self.verification_status, "verification_status")
        if not self.event_id and not self.session_ref and provenance_class != ProvenanceClassification.UNVERIFIED_CLAIM.value:
            raise ValueError("classified experience requires an event or session source reference")
        confidence = self.event_time_confidence
        if confidence is None:
            confidence = "known" if self.occurred_at is not None else "unknown"
        if confidence not in ("known", "approximate", "unknown"):
            raise ValueError("event_time_confidence must be known, approximate, or unknown")
        if confidence in ("known", "approximate") and self.occurred_at is None:
            raise ValueError("known or approximate event time requires occurred_at")
        occurred_at = _optional_timestamp(self.occurred_at, "occurred_at")
        observed_at = _optional_timestamp(self.observed_at, "observed_at")
        recorded_at = _optional_timestamp(self.recorded_at, "recorded_at")
        verification_provenance = (
            None if self.verification_provenance is None
            else _json_object(self.verification_provenance, "verification_provenance")
        )
        if verification_status != VerificationStatus.UNVERIFIED.value and not verification_provenance:
            raise ValueError("non-unverified status requires explicit verification_provenance")
        if self.fixture_classification not in (None, "synthetic_fixture", "test_fixture"):
            raise ValueError("fixture_classification must be synthetic_fixture, test_fixture, or None")
        if self.evidence_class == "synthetic" and self.fixture_classification is None:
            object.__setattr__(self, "fixture_classification", "synthetic_fixture")
        if self.evidence_class == "observed" and self.fixture_classification is not None:
            raise ValueError("observed records cannot be classified as synthetic/test fixtures")
        if self.superseded_by and not all(isinstance(value, str) and value for value in self.superseded_by):
            raise ValueError("superseded_by must contain non-empty experience IDs")
        object.__setattr__(self, "provenance_class", provenance_class)
        object.__setattr__(self, "verification_status", verification_status)
        object.__setattr__(self, "event_time_confidence", confidence)
        object.__setattr__(self, "occurred_at", occurred_at)
        object.__setattr__(self, "observed_at", observed_at)
        object.__setattr__(self, "recorded_at", recorded_at)
        object.__setattr__(self, "verification_provenance", verification_provenance)
        object.__setattr__(self, "provenance", _json_object(self.provenance, "provenance"))
        object.__setattr__(self, "payload", _json_object(self.payload, "payload"))

    @property
    def is_superseded(self) -> bool:
        return bool(self.superseded_by)


@dataclass(frozen=True)
class RelationshipRecord:
    """A directional record from source companion toward target companion."""

    relationship_id: str
    source_companion_id: str
    target_companion_id: str
    state: Mapping[str, Any]
    provenance: Mapping[str, Any]
    evidence_class: str
    updated_at: str = field(default_factory=_now)
    schema_version: int = RECORD_VERSION

    def __post_init__(self):
        for name in ("relationship_id", "source_companion_id", "target_companion_id"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a non-empty string")
            object.__setattr__(self, name, value.strip())
        if self.source_companion_id == self.target_companion_id:
            raise ValueError("a relationship must connect two distinct companions")
        if self.evidence_class not in ("synthetic", "observed"):
            raise ValueError("evidence_class must be synthetic or observed")
        if type(self.schema_version) is not int or self.schema_version != RECORD_VERSION:
            raise UnsupportedSchemaVersion(f"unsupported relationship record version {self.schema_version}")
        object.__setattr__(self, "state", _json_object(self.state, "state"))
        object.__setattr__(self, "provenance", _json_object(self.provenance, "provenance"))
        object.__setattr__(self, "updated_at", _timestamp(self.updated_at, "updated_at"))


class CompanionStore:
    """Transactional SQLite persistence for the initial companion proof."""

    def __init__(self, path: str | os.PathLike[str] | None = None):
        self.path = Path(path).expanduser() if path is not None else default_database_path()
        self.path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        self._connection = sqlite3.connect(self.path, timeout=5.0, isolation_level=None)
        if os.name == "posix":
            os.chmod(self.path, 0o600)
        self._connection.row_factory = sqlite3.Row
        self._connection.execute("PRAGMA foreign_keys = ON")
        try:
            self._initialize()
        except BaseException:
            self._connection.close()
            raise

    def close(self):
        self._connection.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()

    @contextmanager
    def _write(self):
        self._connection.execute("BEGIN IMMEDIATE")
        try:
            yield
        except BaseException:
            self._connection.rollback()
            raise
        else:
            try:
                self._connection.commit()
            except BaseException:
                self._connection.rollback()
                raise

    def _initialize(self):
        version = self._connection.execute("PRAGMA user_version").fetchone()[0]
        if version not in (0, 1, SCHEMA_VERSION):
            raise UnsupportedSchemaVersion(f"unsupported database schema version {version}")
        if version == SCHEMA_VERSION:
            return
        if version == 1:
            self._migrate_v1_to_v2()
            return
        with self._write():
            self._connection.execute(
                """CREATE TABLE companions (
                       companion_id TEXT PRIMARY KEY,
                       schema_version INTEGER NOT NULL,
                       name TEXT NOT NULL,
                       configuration_json TEXT NOT NULL,
                       creator_purpose TEXT NOT NULL,
                       purpose_provenance_json TEXT NOT NULL,
                       preferences_json TEXT NOT NULL,
                       current_motivation TEXT,
                       temporary_state_json TEXT NOT NULL,
                       revision INTEGER NOT NULL CHECK (revision >= 1),
                       created_at TEXT NOT NULL,
                       updated_at TEXT NOT NULL
                   )"""
            )
            self._create_experiences_table("experiences")
            self._connection.execute(
                "CREATE INDEX experiences_by_companion_event ON experiences(companion_id, event_id)"
            )
            self._connection.execute(
                """CREATE TABLE relationships (
                       relationship_id TEXT NOT NULL UNIQUE,
                       source_companion_id TEXT NOT NULL REFERENCES companions(companion_id),
                       target_companion_id TEXT NOT NULL REFERENCES companions(companion_id),
                       state_json TEXT NOT NULL,
                       provenance_json TEXT NOT NULL,
                       evidence_class TEXT NOT NULL CHECK (evidence_class IN ('synthetic', 'observed')),
                       updated_at TEXT NOT NULL,
                       schema_version INTEGER NOT NULL,
                       PRIMARY KEY (source_companion_id, target_companion_id),
                       CHECK (source_companion_id <> target_companion_id)
                   )"""
            )
            self._connection.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")

    def _create_experiences_table(self, table_name: str):
        if table_name not in ("experiences", "experiences_v2"):
            raise ValueError("unsupported internal table name")
        self._connection.execute(
            f"""CREATE TABLE {table_name} (
                   experience_id TEXT PRIMARY KEY,
                   companion_id TEXT NOT NULL REFERENCES companions(companion_id),
                   event_id TEXT,
                   session_ref TEXT,
                   provenance_json TEXT NOT NULL,
                   evidence_class TEXT NOT NULL CHECK (evidence_class IN ('synthetic', 'observed')),
                   occurred_at TEXT,
                   payload_json TEXT NOT NULL,
                   schema_version INTEGER NOT NULL,
                   provenance_class TEXT NOT NULL CHECK (provenance_class IN
                       ('direct_participation', 'direct_observation', 'reported_information', 'inference', 'unverified_claim')),
                   source_identity TEXT,
                   observed_at TEXT,
                   event_time_confidence TEXT NOT NULL CHECK (event_time_confidence IN ('known', 'approximate', 'unknown')),
                   verification_status TEXT NOT NULL CHECK (verification_status IN ('unverified', 'corroborated', 'verified', 'disputed')),
                   verification_provenance_json TEXT,
                   fixture_classification TEXT CHECK (fixture_classification IN ('synthetic_fixture', 'test_fixture') OR fixture_classification IS NULL),
                   supersedes_experience_id TEXT,
                   recorded_at TEXT,
                   CHECK (provenance_class = 'unverified_claim' OR event_id IS NOT NULL OR session_ref IS NOT NULL),
                   CHECK (event_time_confidence = 'unknown' OR occurred_at IS NOT NULL),
                   CHECK (verification_status = 'unverified' OR
                          (verification_provenance_json IS NOT NULL AND length(verification_provenance_json) > 2)),
                   CHECK ((evidence_class = 'synthetic' AND fixture_classification IS NOT NULL) OR
                          (evidence_class = 'observed' AND fixture_classification IS NULL)),
                   CHECK (supersedes_experience_id IS NULL OR supersedes_experience_id <> experience_id),
                   UNIQUE (experience_id, companion_id),
                   FOREIGN KEY (supersedes_experience_id, companion_id)
                       REFERENCES {table_name}(experience_id, companion_id)
               )"""
        )

    def _migrate_v1_to_v2(self):
        """Preserve old rows while marking their ambiguous provenance/times unknown."""
        with self._write():
            self._connection.execute("DROP INDEX IF EXISTS experiences_by_companion_event")
            self._connection.execute("ALTER TABLE experiences RENAME TO experiences_v1")
            self._create_experiences_table("experiences")
            self._connection.execute(
                """INSERT INTO experiences (
                       experience_id, companion_id, event_id, session_ref, provenance_json,
                       evidence_class, occurred_at, payload_json, schema_version,
                       provenance_class, source_identity, observed_at, event_time_confidence,
                       verification_status, verification_provenance_json, fixture_classification,
                       supersedes_experience_id, recorded_at
                   ) SELECT experience_id, companion_id, event_id, session_ref, provenance_json,
                            evidence_class, occurred_at, payload_json, 2,
                            'unverified_claim', NULL, NULL, 'unknown', 'unverified', NULL,
                            CASE WHEN evidence_class = 'synthetic' THEN 'synthetic_fixture' ELSE NULL END,
                            NULL, NULL
                     FROM experiences_v1"""
            )
            self._connection.execute("DROP TABLE experiences_v1")
            self._connection.execute(
                "CREATE INDEX experiences_by_companion_event ON experiences(companion_id, event_id)"
            )
            self._connection.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")

    def check_integrity(self) -> IntegrityReport:
        """Check SQLite structure, foreign keys, and decodability; never repairs data."""
        messages = tuple(row[0] for row in self._connection.execute("PRAGMA integrity_check"))
        violations = tuple(tuple(row) for row in self._connection.execute("PRAGMA foreign_key_check"))
        errors = []
        companion_ids = tuple(row[0] for row in self._connection.execute(
            "SELECT companion_id FROM companions ORDER BY companion_id"
        ))
        for companion_id in companion_ids:
            try:
                self.get_companion(companion_id)
                self.list_experiences(companion_id)
            except (PersistenceError, ValueError, sqlite3.DatabaseError) as exc:
                errors.append(f"companion {companion_id}: {exc}")
        relationship_keys = tuple((row[0], row[1]) for row in self._connection.execute(
            "SELECT source_companion_id, target_companion_id FROM relationships"
        ))
        for source_id, target_id in relationship_keys:
            try:
                self.get_relationship(source_id, target_id)
            except (PersistenceError, ValueError, sqlite3.DatabaseError) as exc:
                errors.append(f"relationship {source_id}->{target_id}: {exc}")
        return IntegrityReport(messages, violations, tuple(errors))

    def save_companion(self, profile: CompanionProfile) -> CompanionProfile:
        if not isinstance(profile, CompanionProfile):
            raise ValueError("profile must be a CompanionProfile")
        companion_id = profile.identity.companion_id
        with self._write():
            row = self._connection.execute(
                "SELECT revision, created_at FROM companions WHERE companion_id = ?", (companion_id,)
            ).fetchone()
            if row is None:
                if profile.revision not in (0,):
                    raise RevisionConflictError("cannot create a companion from a nonzero revision")
                revision = 1
                created_at = profile.created_at
            else:
                if profile.revision != row["revision"]:
                    raise RevisionConflictError(
                        f"stale companion revision {profile.revision}; current revision is {row['revision']}"
                    )
                revision = row["revision"] + 1
                created_at = row["created_at"]
            saved = replace(profile, revision=revision, created_at=created_at, updated_at=_now())
            values = (
                companion_id, saved.schema_version, saved.identity.name,
                _dump({"disposition": saved.configuration.disposition.value,
                       "assertiveness": saved.configuration.assertiveness,
                       "sociability": saved.configuration.sociability,
                       "curiosity": saved.configuration.curiosity,
                       "independence": saved.configuration.independence,
                       "initiative": saved.configuration.initiative,
                       "risk_tolerance": saved.configuration.risk_tolerance}),
                saved.creator_purpose, _dump(saved.purpose_provenance), _dump(saved.preferences),
                saved.current_motivation, _dump(saved.temporary_state), saved.revision,
                saved.created_at, saved.updated_at,
            )
            self._connection.execute(
                """INSERT INTO companions VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                   ON CONFLICT(companion_id) DO UPDATE SET
                     schema_version=excluded.schema_version, name=excluded.name,
                     configuration_json=excluded.configuration_json,
                     creator_purpose=excluded.creator_purpose,
                     purpose_provenance_json=excluded.purpose_provenance_json,
                     preferences_json=excluded.preferences_json,
                     current_motivation=excluded.current_motivation,
                     temporary_state_json=excluded.temporary_state_json,
                     revision=excluded.revision, updated_at=excluded.updated_at""",
                values,
            )
        return saved

    def get_companion(self, companion_id: str) -> CompanionProfile | None:
        row = self._connection.execute(
            "SELECT * FROM companions WHERE companion_id = ?", (companion_id,)
        ).fetchone()
        if row is None:
            return None
        if row["schema_version"] != RECORD_VERSION:
            raise UnsupportedSchemaVersion(f"unsupported companion record version {row['schema_version']}")
        config_data = _load_object(row["configuration_json"], "configuration")
        try:
            configuration = CompanionConfiguration(**config_data)
            return CompanionProfile(
                identity=CompanionIdentity(name=row["name"], companion_id=row["companion_id"]),
                configuration=configuration,
                creator_purpose=row["creator_purpose"],
                purpose_provenance=_load_object(row["purpose_provenance_json"], "purpose provenance"),
                preferences=_load_object(row["preferences_json"], "preferences"),
                current_motivation=row["current_motivation"],
                temporary_state=_load_object(row["temporary_state_json"], "temporary state"),
                schema_version=row["schema_version"], revision=row["revision"],
                created_at=row["created_at"], updated_at=row["updated_at"],
            )
        except (TypeError, ValueError) as exc:
            raise CorruptRecordError(f"invalid companion record {companion_id}") from exc

    def save_experience(self, record: ExperienceRecord) -> ExperienceRecord:
        if not isinstance(record, ExperienceRecord):
            raise ValueError("record must be an ExperienceRecord")
        values = (
            record.experience_id, record.companion_id, record.event_id, record.session_ref,
            _dump(record.provenance), record.evidence_class, record.occurred_at,
            _dump(record.payload), record.schema_version, record.provenance_class,
            record.source_identity, record.observed_at, record.event_time_confidence,
            record.verification_status,
            None if record.verification_provenance is None else _dump(record.verification_provenance),
            record.fixture_classification, record.supersedes_experience_id, record.recorded_at,
        )
        with self._write():
            existing = self._connection.execute(
                "SELECT * FROM experiences WHERE experience_id = ?", (record.experience_id,)
            ).fetchone()
            if existing is not None:
                if tuple(existing) == values:
                    return self.get_experience(record.experience_id)
                raise DuplicateRecordError(f"experience id already has different content: {record.experience_id}")
            self._connection.execute("INSERT INTO experiences VALUES (" + ", ".join("?" for _ in values) + ")", values)
        return self.get_experience(record.experience_id)

    def get_experience(self, experience_id: str) -> ExperienceRecord | None:
        row = self._connection.execute(
            "SELECT * FROM experiences WHERE experience_id = ?", (experience_id,)
        ).fetchone()
        if row is None:
            return None
        if row["schema_version"] != EXPERIENCE_RECORD_VERSION:
            raise UnsupportedSchemaVersion(f"unsupported experience record version {row['schema_version']}")
        successors = tuple(item[0] for item in self._connection.execute(
            "SELECT experience_id FROM experiences WHERE supersedes_experience_id = ? ORDER BY experience_id",
            (experience_id,),
        ))
        return self._decode_experience(row, successors)

    def _decode_experience(self, row: sqlite3.Row, superseded_by: tuple[str, ...] = ()) -> ExperienceRecord:
        try:
            return ExperienceRecord(
                experience_id=row["experience_id"], companion_id=row["companion_id"],
                event_id=row["event_id"], session_ref=row["session_ref"],
                provenance=_load_object(row["provenance_json"], "experience provenance"),
                evidence_class=row["evidence_class"], occurred_at=row["occurred_at"],
                payload=_load_object(row["payload_json"], "experience payload"),
                schema_version=row["schema_version"], provenance_class=row["provenance_class"],
                source_identity=row["source_identity"], observed_at=row["observed_at"],
                event_time_confidence=row["event_time_confidence"],
                verification_status=row["verification_status"],
                verification_provenance=(
                    None if row["verification_provenance_json"] is None
                    else _load_object(row["verification_provenance_json"], "verification provenance")
                ),
                fixture_classification=row["fixture_classification"],
                supersedes_experience_id=row["supersedes_experience_id"],
                recorded_at=row["recorded_at"], superseded_by=superseded_by,
            )
        except ValueError as exc:
            raise CorruptRecordError(f"invalid experience record {row['experience_id']}") from exc

    def list_experiences(self, companion_id: str) -> tuple[ExperienceRecord, ...]:
        rows = self._connection.execute(
            "SELECT * FROM experiences WHERE companion_id = ? ORDER BY recorded_at, experience_id",
            (companion_id,),
        ).fetchall()
        records = []
        for row in rows:
            if row["schema_version"] != EXPERIENCE_RECORD_VERSION:
                raise UnsupportedSchemaVersion(f"unsupported experience record version {row['schema_version']}")
            successors = tuple(item[0] for item in self._connection.execute(
                "SELECT experience_id FROM experiences WHERE supersedes_experience_id = ? ORDER BY experience_id",
                (row["experience_id"],),
            ))
            records.append(self._decode_experience(row, successors))
        return tuple(records)

    def save_relationship(self, record: RelationshipRecord) -> RelationshipRecord:
        if not isinstance(record, RelationshipRecord):
            raise ValueError("record must be a RelationshipRecord")
        values = (
            record.relationship_id, record.source_companion_id, record.target_companion_id,
            _dump(record.state), _dump(record.provenance), record.evidence_class,
            record.updated_at, record.schema_version,
        )
        with self._write():
            existing = self._connection.execute(
                "SELECT * FROM relationships WHERE source_companion_id = ? AND target_companion_id = ?",
                (record.source_companion_id, record.target_companion_id),
            ).fetchone()
            if existing is not None:
                if tuple(existing) == values:
                    return record
                raise DuplicateRecordError(
                    f"directional relationship already exists: {record.source_companion_id} -> {record.target_companion_id}"
                )
            self._connection.execute("INSERT INTO relationships VALUES (?, ?, ?, ?, ?, ?, ?, ?)", values)
        return record

    def get_relationship(self, source_companion_id: str, target_companion_id: str) -> RelationshipRecord | None:
        row = self._connection.execute(
            "SELECT * FROM relationships WHERE source_companion_id = ? AND target_companion_id = ?",
            (source_companion_id, target_companion_id),
        ).fetchone()
        if row is None:
            return None
        if row["schema_version"] != RECORD_VERSION:
            raise UnsupportedSchemaVersion(f"unsupported relationship record version {row['schema_version']}")
        try:
            return RelationshipRecord(
                relationship_id=row["relationship_id"], source_companion_id=row["source_companion_id"],
                target_companion_id=row["target_companion_id"], state=_load_object(row["state_json"], "relationship state"),
                provenance=_load_object(row["provenance_json"], "relationship provenance"),
                evidence_class=row["evidence_class"], updated_at=row["updated_at"],
                schema_version=row["schema_version"],
            )
        except ValueError as exc:
            raise CorruptRecordError("invalid directional relationship record") from exc

