"""Game-neutral companion identity and local configuration panel."""

from .model import (
    BehavioralDisposition,
    CompanionConfiguration,
    CompanionIdentity,
)
from .persistence import (
    CompanionProfile,
    CompanionStore,
    CorruptRecordError,
    DuplicateRecordError,
    ExperienceRecord,
    IntegrityReport,
    ProvenanceClassification,
    RelationshipRecord,
    RevisionConflictError,
    UnsupportedSchemaVersion,
    VerificationStatus,
    default_database_path,
)

__all__ = [
    "BehavioralDisposition",
    "CompanionConfiguration",
    "CompanionIdentity",
    "CompanionProfile",
    "CompanionStore",
    "CorruptRecordError",
    "DuplicateRecordError",
    "ExperienceRecord",
    "IntegrityReport",
    "ProvenanceClassification",
    "RelationshipRecord",
    "RevisionConflictError",
    "UnsupportedSchemaVersion",
    "VerificationStatus",
    "default_database_path",
]
