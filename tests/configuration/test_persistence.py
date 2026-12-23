import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

from compainion_config import (
    BehavioralDisposition,
    CompanionConfiguration,
    CompanionIdentity,
    CompanionProfile,
    CompanionStore,
    CorruptRecordError,
    DuplicateRecordError,
    ExperienceRecord,
    ProvenanceClassification,
    RelationshipRecord,
    RevisionConflictError,
    UnsupportedSchemaVersion,
    VerificationStatus,
)


class CompanionPersistenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.database = Path(self.temp.name) / "companions.sqlite3"
        self.store = CompanionStore(self.database)

    def tearDown(self):
        self.store.close()
        self.temp.cleanup()

    def profiles(self):
        first = CompanionProfile(
            identity=CompanionIdentity("Mira", "companion-mira"),
            configuration=CompanionConfiguration(
                disposition=BehavioralDisposition.PASSIVE,
                sociability=78, curiosity=63, independence=31,
            ),
            creator_purpose="Explore the world alongside the creator.",
            purpose_provenance={"source": "synthetic test fixture", "fixture": "purpose-a"},
            preferences={"preferred_activity": "exploration"},
            current_motivation="Visit the old observatory.",
            temporary_state={"availability": "available"},
        )
        second = CompanionProfile(
            identity=CompanionIdentity("Tovan", "companion-tovan"),
            configuration=CompanionConfiguration(
                disposition=BehavioralDisposition.AGGRESSIVE,
                sociability=24, curiosity=39, independence=82,
            ),
            creator_purpose="Practice protective support in synthetic scenarios.",
            purpose_provenance={"source": "synthetic test fixture", "fixture": "purpose-b"},
            preferences={"preferred_activity": "support"},
            current_motivation="Keep the party together.",
            temporary_state={"availability": "resting"},
        )
        return first, second

    def test_two_companions_persist_independently_across_fresh_process(self):
        first, second = self.profiles()
        saved_first = self.store.save_companion(first)
        saved_second = self.store.save_companion(second)
        self.assertNotEqual(saved_first.identity.companion_id, saved_second.identity.companion_id)

        shared_event = "synthetic-event-001"
        experience_a = ExperienceRecord(
            "experience-a-001", saved_first.identity.companion_id, shared_event,
            {"source": "synthetic fixture", "fixture": "two-companion-proof"}, "synthetic",
            "2026-12-22T12:00:00+00:00", {"fixture_interpretation": "I noticed the observatory."},
            session_ref="synthetic-session-001",
        )
        experience_b = ExperienceRecord(
            "experience-b-001", saved_second.identity.companion_id, shared_event,
            {"source": "synthetic fixture", "fixture": "two-companion-proof"}, "synthetic",
            "2026-12-22T12:00:00+00:00", {"fixture_interpretation": "I stayed near the group."},
            session_ref="synthetic-session-001",
        )
        self.store.save_experience(experience_a)
        self.store.save_experience(experience_b)

        toward_b = RelationshipRecord(
            "relationship-a-to-b", "companion-mira", "companion-tovan",
            {"fixture_view": "curious"}, {"source": "synthetic fixture"}, "synthetic",
            "2026-12-22T12:01:00+00:00",
        )
        toward_a = RelationshipRecord(
            "relationship-b-to-a", "companion-tovan", "companion-mira",
            {"fixture_view": "cautious"}, {"source": "synthetic fixture"}, "synthetic",
            "2026-12-22T12:02:00+00:00",
        )
        self.store.save_relationship(toward_b)
        self.store.save_relationship(toward_a)

        # Closing and reopening creates a new connection; a subprocess verifies
        # recovery after the original Python process has exited.
        self.store.close()
        code = """import json, sys
from compainion_config import CompanionStore
with CompanionStore(sys.argv[1]) as store:
    a = store.get_companion('companion-mira')
    b = store.get_companion('companion-tovan')
    print(json.dumps({
        'ids': [a.identity.companion_id, b.identity.companion_id],
        'names': [a.identity.name, b.identity.name],
        'experience_ids': [[x.experience_id for x in store.list_experiences(a.identity.companion_id)],
                           [x.experience_id for x in store.list_experiences(b.identity.companion_id)]],
        'relationship_ids': [store.get_relationship(a.identity.companion_id, b.identity.companion_id).relationship_id,
                             store.get_relationship(b.identity.companion_id, a.identity.companion_id).relationship_id],
        'purpose': [a.creator_purpose, b.creator_purpose],
        'config': [a.configuration.disposition.value, b.configuration.disposition.value],
        'profile_fields': [
            [a.preferences, a.current_motivation, a.temporary_state],
            [b.preferences, b.current_motivation, b.temporary_state],
        ],
    }))
"""
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        result = subprocess.run(
            [sys.executable, "-B", "-c", code, str(self.database)],
            cwd=Path(__file__).resolve().parents[2], env=env,
            check=True, capture_output=True, text=True,
        )
        recovered = json.loads(result.stdout)
        self.assertEqual(recovered["ids"], ["companion-mira", "companion-tovan"])
        self.assertEqual(recovered["names"], ["Mira", "Tovan"])
        self.assertEqual(recovered["experience_ids"], [["experience-a-001"], ["experience-b-001"]])
        self.assertEqual(recovered["relationship_ids"], ["relationship-a-to-b", "relationship-b-to-a"])
        self.assertNotEqual(recovered["config"][0], recovered["config"][1])
        self.assertNotEqual(recovered["purpose"][0], recovered["purpose"][1])
        self.assertEqual(recovered["profile_fields"][0], [
            {"preferred_activity": "exploration"}, "Visit the old observatory.", {"availability": "available"}
        ])
        self.assertEqual(recovered["profile_fields"][1], [
            {"preferred_activity": "support"}, "Keep the party together.", {"availability": "resting"}
        ])

        with CompanionStore(self.database) as restarted:
            before_b = restarted.get_companion("companion-tovan")
            recovered_a = restarted.get_companion("companion-mira")
            restarted.save_companion(CompanionProfile(**{
                **recovered_a.__dict__,
                "configuration": recovered_a.configuration.updated(curiosity=99),
            }))
            self.assertEqual(restarted.get_companion("companion-mira").configuration.curiosity, 99)
            self.assertEqual(restarted.get_companion("companion-tovan"), before_b)

    def test_shared_event_is_separately_attributed_to_each_companion(self):
        first, second = self.profiles()
        self.store.save_companion(first)
        self.store.save_companion(second)
        for suffix, owner in (("a", "companion-mira"), ("b", "companion-tovan")):
            self.store.save_experience(ExperienceRecord(
                f"experience-{suffix}", owner, "same-event", {"source": "fixture"}, "synthetic",
                "2026-12-22T12:00:00+00:00", {"interpretation_fixture": suffix},
            ))
        a_record = self.store.list_experiences("companion-mira")[0]
        b_record = self.store.list_experiences("companion-tovan")[0]
        self.assertEqual(a_record.event_id, b_record.event_id)
        self.assertNotEqual(a_record.experience_id, b_record.experience_id)
        self.assertNotEqual(a_record.companion_id, b_record.companion_id)
        self.assertEqual(a_record.evidence_class, "synthetic")

    def test_directional_relationships_are_independent(self):
        first, second = self.profiles()
        self.store.save_companion(first)
        self.store.save_companion(second)
        ab = RelationshipRecord("ab", "companion-mira", "companion-tovan", {"fixture": "curious"}, {}, "synthetic")
        ba = RelationshipRecord("ba", "companion-tovan", "companion-mira", {"fixture": "cautious"}, {}, "synthetic")
        self.store.save_relationship(ab)
        self.store.save_relationship(ba)
        self.assertEqual(self.store.get_relationship("companion-mira", "companion-tovan").state["fixture"], "curious")
        self.assertEqual(self.store.get_relationship("companion-tovan", "companion-mira").state["fixture"], "cautious")

    def test_configuration_change_isolated_and_uses_revision_check(self):
        first, second = self.profiles()
        saved_first = self.store.save_companion(first)
        saved_second = self.store.save_companion(second)
        changed = self.store.save_companion(
            CompanionProfile(**{
                **saved_first.__dict__,
                "configuration": saved_first.configuration.updated(curiosity=99),
            })
        )
        self.assertEqual(changed.revision, saved_first.revision + 1)
        self.assertEqual(self.store.get_companion("companion-mira").configuration.curiosity, 99)
        self.assertEqual(self.store.get_companion("companion-tovan"), saved_second)
        with self.assertRaises(RevisionConflictError):
            self.store.save_companion(saved_first)

    def test_missing_records_and_unknown_foreign_key_are_handled(self):
        self.assertIsNone(self.store.get_companion("missing"))
        self.assertEqual(self.store.list_experiences("missing"), ())
        self.assertIsNone(self.store.get_relationship("a", "b"))
        record = ExperienceRecord(
            "orphan", "not-present", "event", {"source": "test"}, "synthetic",
            "2026-12-22T12:00:00+00:00",
        )
        with self.assertRaises(sqlite3.IntegrityError):
            self.store.save_experience(record)
        self.assertEqual(self.store.list_experiences("not-present"), ())

    def test_identical_duplicate_experience_is_idempotent_but_conflict_fails(self):
        profile, _ = self.profiles()
        self.store.save_companion(profile)
        record = ExperienceRecord(
            "same-id", "companion-mira", "event", {"source": "fixture"}, "synthetic",
            "2026-12-22T12:00:00+00:00",
        )
        self.assertEqual(self.store.save_experience(record), record)
        self.assertEqual(self.store.save_experience(record), record)
        conflicting = ExperienceRecord(
            "same-id", "companion-mira", "other-event", {"source": "fixture"}, "synthetic",
            "2026-12-22T12:00:00+00:00",
        )
        with self.assertRaises(DuplicateRecordError):
            self.store.save_experience(conflicting)
        self.assertEqual(len(self.store.list_experiences("companion-mira")), 1)

    def test_malformed_record_is_reported_without_silent_repair(self):
        profile, _ = self.profiles()
        self.store.save_companion(profile)
        self.store._connection.execute(
            "UPDATE companions SET configuration_json = ? WHERE companion_id = ?",
            ("{broken", "companion-mira"),
        )
        with self.assertRaises(CorruptRecordError):
            self.store.get_companion("companion-mira")
        self.assertFalse(self.store.check_integrity().ok)
        self.assertTrue(self.store.check_integrity().record_errors)

    def test_record_and_database_schema_versions_are_checked(self):
        profile, _ = self.profiles()
        self.store.save_companion(profile)
        self.store._connection.execute(
            "UPDATE companions SET schema_version = 88 WHERE companion_id = ?", ("companion-mira",)
        )
        with self.assertRaises(UnsupportedSchemaVersion):
            self.store.get_companion("companion-mira")

        self.store._connection.execute(
            "UPDATE companions SET schema_version = 1 WHERE companion_id = ?", ("companion-mira",)
        )
        self.store.save_experience(ExperienceRecord(
            "future-record", "companion-mira", "event", {}, "synthetic", None,
            provenance_class="unverified_claim",
        ))
        self.store._connection.execute(
            "UPDATE experiences SET schema_version = 88 WHERE experience_id = ?", ("future-record",)
        )
        with self.assertRaises(UnsupportedSchemaVersion):
            self.store.get_experience("future-record")

        future_db = Path(self.temp.name) / "future.sqlite3"
        connection = sqlite3.connect(future_db)
        connection.execute("PRAGMA user_version = 88")
        connection.close()
        with self.assertRaises(UnsupportedSchemaVersion):
            CompanionStore(future_db)

    def test_relationship_duplicate_does_not_overwrite_existing_direction(self):
        first, second = self.profiles()
        self.store.save_companion(first)
        self.store.save_companion(second)
        original = RelationshipRecord("ab", "companion-mira", "companion-tovan", {"fixture": "first"}, {}, "synthetic")
        replacement = RelationshipRecord("ab-2", "companion-mira", "companion-tovan", {"fixture": "second"}, {}, "synthetic")
        self.store.save_relationship(original)
        with self.assertRaises(DuplicateRecordError):
            self.store.save_relationship(replacement)
        self.assertEqual(self.store.get_relationship("companion-mira", "companion-tovan").state["fixture"], "first")

    def test_all_provenance_classes_remain_distinct_and_unverified_by_default(self):
        profile, _ = self.profiles()
        self.store.save_companion(profile)
        classifications = tuple(ProvenanceClassification)
        for index, classification in enumerate(classifications):
            record = ExperienceRecord(
                f"provenance-{index}", "companion-mira", f"event-{index}",
                {"capture": "fixture"}, "synthetic", "2026-12-22T12:00:00+00:00",
                {"claim": classification.value}, provenance_class=classification,
                source_identity=f"source-{index}", observed_at="2026-12-22T12:01:00+00:00",
            )
            self.store.save_experience(record)
        recovered = self.store.list_experiences("companion-mira")
        self.assertEqual({record.provenance_class for record in recovered}, {value.value for value in classifications})
        self.assertTrue(all(record.verification_status == VerificationStatus.UNVERIFIED.value for record in recovered))
        inference = next(record for record in recovered if record.provenance_class == "inference")
        self.assertEqual(inference.verification_status, "unverified")

    def test_provenance_and_verification_validation_and_reference_rules(self):
        with self.assertRaises(ValueError):
            ExperienceRecord(
                "invalid-class", "companion-mira", "event", {}, "observed",
                "2026-12-22T12:00:00+00:00", provenance_class="model-said-so",
            )
        with self.assertRaises(ValueError):
            ExperienceRecord(
                "unreferenced-direct", "companion-mira", None, {}, "observed", None,
                provenance_class=ProvenanceClassification.DIRECT_OBSERVATION,
            )
        with self.assertRaises(ValueError):
            ExperienceRecord(
                "implicit-verification", "companion-mira", "event", {}, "observed", None,
                provenance_class=ProvenanceClassification.INFERENCE,
                verification_status=VerificationStatus.VERIFIED,
            )
        claim = ExperienceRecord(
            "unreferenced-claim", "companion-mira", None, {"note": "source unavailable"},
            "observed", None, provenance_class=ProvenanceClassification.UNVERIFIED_CLAIM,
        )
        self.assertIsNone(claim.event_id)
        self.assertIsNone(claim.session_ref)
        self.assertEqual(claim.verification_status, "unverified")
        self.assertEqual(claim.event_time_confidence, "unknown")

    def test_event_time_uncertainty_observation_time_and_fixture_classification(self):
        record = ExperienceRecord(
            "uncertain-time", "companion-mira", None, {"origin": "reported"}, "synthetic", None,
            provenance_class=ProvenanceClassification.UNVERIFIED_CLAIM,
            observed_at="2026-12-22T12:04:00+00:00", event_time_confidence="unknown",
            fixture_classification="test_fixture",
        )
        self.assertEqual(record.event_time_confidence, "unknown")
        self.assertEqual(record.fixture_classification, "test_fixture")
        with self.assertRaises(ValueError):
            ExperienceRecord(
                "bad-time", "companion-mira", "event", {}, "observed", None,
                event_time_confidence="known",
            )
        with self.assertRaises(ValueError):
            ExperienceRecord(
                "bad-fixture", "companion-mira", "event", {}, "observed", None,
                fixture_classification="synthetic_fixture",
            )

    def test_conflicting_reports_remain_separate_records_and_disputed_state_is_explicit(self):
        profile, _ = self.profiles()
        self.store.save_companion(profile)
        first = ExperienceRecord(
            "report-1", "companion-mira", "shared-event", {"reporter": "source-a"}, "observed",
            None, {"reported_outcome": "success"}, provenance_class="reported_information",
            source_identity="source-a", verification_status="disputed",
            verification_provenance={"dispute_source": "source-b"},
        )
        second = ExperienceRecord(
            "report-2", "companion-mira", "shared-event", {"reporter": "source-b"}, "observed",
            None, {"reported_outcome": "failure"}, provenance_class="reported_information",
            source_identity="source-b",
        )
        self.store.save_experience(first)
        self.store.save_experience(second)
        records = self.store.list_experiences("companion-mira")
        self.assertEqual(len(records), 2)
        self.assertEqual({record.payload["reported_outcome"] for record in records}, {"success", "failure"})
        self.assertEqual(self.store.get_experience("report-1").verification_status, "disputed")

    def test_correction_is_append_only_and_supersession_is_derived(self):
        profile, _ = self.profiles()
        self.store.save_companion(profile)
        original = ExperienceRecord(
            "experience-original", "companion-mira", "event-x", {"capture": "fixture"}, "synthetic",
            "2026-12-22T12:00:00+00:00", {"result": "reported success"},
            provenance_class="reported_information", source_identity="source-1",
        )
        correction = ExperienceRecord(
            "experience-correction", "companion-mira", "event-x", {"correction": "fixture"}, "synthetic",
            "2026-12-22T12:00:00+00:00", {"result": "report was mistaken"},
            provenance_class="reported_information", source_identity="source-2",
            supersedes_experience_id="experience-original",
        )
        self.store.save_experience(original)
        self.store.save_experience(correction)
        self.assertEqual(self.store.get_experience("experience-original").superseded_by,
                         ("experience-correction",))
        self.assertTrue(self.store.get_experience("experience-original").is_superseded)
        self.assertFalse(self.store.get_experience("experience-correction").is_superseded)
        self.assertEqual(len(self.store.list_experiences("companion-mira")), 2)

    def test_supersession_cannot_cross_companion_ownership_or_reference_missing_parent(self):
        first, second = self.profiles()
        self.store.save_companion(first)
        self.store.save_companion(second)
        base = ExperienceRecord(
            "base-a", "companion-mira", "event", {}, "synthetic", None,
            provenance_class="unverified_claim",
        )
        self.store.save_experience(base)
        cross_owner = ExperienceRecord(
            "correction-b", "companion-tovan", "event", {}, "synthetic", None,
            provenance_class="unverified_claim", supersedes_experience_id="base-a",
        )
        missing_parent = ExperienceRecord(
            "correction-missing", "companion-mira", "event", {}, "synthetic", None,
            provenance_class="unverified_claim", supersedes_experience_id="missing-parent",
        )
        with self.assertRaises(sqlite3.IntegrityError):
            self.store.save_experience(cross_owner)
        with self.assertRaises(sqlite3.IntegrityError):
            self.store.save_experience(missing_parent)
        self.assertIsNone(self.store.get_experience("correction-b"))
        self.assertIsNone(self.store.get_experience("correction-missing"))

    def test_v1_migration_preserves_records_without_inventing_provenance_or_time(self):
        legacy_database = Path(self.temp.name) / "legacy-v1.sqlite3"
        legacy = sqlite3.connect(legacy_database)
        legacy.execute("PRAGMA foreign_keys = ON")
        legacy.execute("""CREATE TABLE companions (
            companion_id TEXT PRIMARY KEY, schema_version INTEGER NOT NULL, name TEXT NOT NULL,
            configuration_json TEXT NOT NULL, creator_purpose TEXT NOT NULL,
            purpose_provenance_json TEXT NOT NULL, preferences_json TEXT NOT NULL,
            current_motivation TEXT, temporary_state_json TEXT NOT NULL,
            revision INTEGER NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL)""")
        legacy.execute("INSERT INTO companions VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", (
            "legacy-companion", 1, "Legacy", '{"disposition":"neutral"}', "legacy purpose",
            '{"source":"legacy"}', "{}", None, "{}", 1,
            "2026-12-22T12:00:00+00:00", "2026-12-22T12:00:00+00:00",
        ))
        legacy.execute("""CREATE TABLE experiences (
            experience_id TEXT PRIMARY KEY,
            companion_id TEXT NOT NULL REFERENCES companions(companion_id),
            event_id TEXT NOT NULL, session_ref TEXT, provenance_json TEXT NOT NULL,
            evidence_class TEXT NOT NULL, occurred_at TEXT NOT NULL, payload_json TEXT NOT NULL,
            schema_version INTEGER NOT NULL)""")
        legacy.execute("""CREATE TABLE relationships (
            relationship_id TEXT NOT NULL UNIQUE,
            source_companion_id TEXT NOT NULL REFERENCES companions(companion_id),
            target_companion_id TEXT NOT NULL REFERENCES companions(companion_id),
            state_json TEXT NOT NULL, provenance_json TEXT NOT NULL, evidence_class TEXT NOT NULL,
            updated_at TEXT NOT NULL, schema_version INTEGER NOT NULL,
            PRIMARY KEY (source_companion_id, target_companion_id))""")
        legacy.execute("INSERT INTO experiences VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", (
            "legacy-experience", "legacy-companion", "legacy-event", None,
            '{"source":"old schema"}', "synthetic", "2026-12-22T12:00:00+00:00", "{}", 1,
        ))
        legacy.execute("PRAGMA user_version = 1")
        legacy.commit()
        legacy.close()

        with CompanionStore(legacy_database) as migrated:
            record = migrated.get_experience("legacy-experience")
            self.assertEqual(record.schema_version, 2)
            self.assertEqual(record.provenance_class, "unverified_claim")
            self.assertEqual(record.verification_status, "unverified")
            self.assertEqual(record.event_time_confidence, "unknown")
            self.assertIsNone(record.observed_at)
            self.assertIsNone(record.recorded_at)
            self.assertEqual(record.fixture_classification, "synthetic_fixture")
            self.assertTrue(migrated.check_integrity().ok)

    def test_integrity_check_reports_sqlite_and_foreign_key_health(self):
        self.assertTrue(self.store.check_integrity().ok)
        first, _ = self.profiles()
        self.store.save_companion(first)
        valid = ExperienceRecord(
            "valid-integrity", "companion-mira", "event", {}, "synthetic", None,
            provenance_class="unverified_claim",
        )
        self.store.save_experience(valid)
        self.assertTrue(self.store.check_integrity().ok)

        external = sqlite3.connect(self.database)
        external.execute("PRAGMA foreign_keys = OFF")
        external.execute("INSERT INTO experiences VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", (
            "orphan-record", "absent-owner", None, None, "{}", "synthetic", None, "{}", 1,
            "unverified_claim", None, None, "unknown", "unverified", None,
            "synthetic_fixture", None, "2026-12-22T12:00:00+00:00",
        ))
        external.commit()
        external.close()
        report = self.store.check_integrity()
        self.assertFalse(report.ok)
        self.assertTrue(report.foreign_key_violations)

    def test_failed_experience_write_is_not_persisted_and_database_remains_valid(self):
        orphan = ExperienceRecord(
            "failed-write", "missing-owner", "event", {}, "synthetic", None,
            provenance_class="unverified_claim",
        )
        with self.assertRaises(sqlite3.IntegrityError):
            self.store.save_experience(orphan)
        self.assertIsNone(self.store.get_experience("failed-write"))
        self.assertTrue(self.store.check_integrity().ok)


if __name__ == "__main__":
    unittest.main()
