import unittest

from compainion_config.model import (
    BehavioralDisposition,
    CompanionConfiguration,
    CompanionIdentity,
)


class CompanionConfigurationModelTests(unittest.TestCase):
    def test_identity_and_configuration_defaults(self):
        identity = CompanionIdentity()
        config = CompanionConfiguration()
        self.assertEqual(identity.name, "CompAInion")
        self.assertTrue(identity.companion_id)
        self.assertEqual(config.disposition, BehavioralDisposition.NEUTRAL)
        for field_name in (
            "assertiveness", "sociability", "curiosity", "independence",
            "initiative", "risk_tolerance",
        ):
            self.assertEqual(getattr(config, field_name), 50)
        self.assertFalse(hasattr(identity, "model"))
        self.assertFalse(hasattr(config, "model"))

    def test_identity_validation_and_rename(self):
        with self.assertRaises(ValueError):
            CompanionIdentity(name=" ")
        with self.assertRaises(ValueError):
            CompanionIdentity(companion_id="")
        identity = CompanionIdentity(name="  Rook  ", companion_id="rook-1")
        renamed = identity.renamed("Rook Two")
        self.assertEqual(identity.name, "Rook")
        self.assertEqual(renamed.name, "Rook Two")
        self.assertEqual(renamed.companion_id, identity.companion_id)

    def test_disposition_and_all_six_values_are_validated(self):
        self.assertEqual(
            CompanionConfiguration(disposition="passive").disposition,
            BehavioralDisposition.PASSIVE,
        )
        for disposition in ("hostile", "", None):
            with self.subTest(disposition=disposition):
                with self.assertRaises(ValueError):
                    CompanionConfiguration(disposition=disposition)
        for field_name in (
            "assertiveness", "sociability", "curiosity", "independence",
            "initiative", "risk_tolerance",
        ):
            for invalid in (-1, 101, True, 50.5):
                with self.subTest(field=field_name, value=invalid):
                    with self.assertRaises(ValueError):
                        CompanionConfiguration(**{field_name: invalid})

    def test_updates_return_validated_configuration_without_mutating_original(self):
        original = CompanionConfiguration()
        updated = original.updated(
            disposition="aggressive", assertiveness=82, risk_tolerance=23)
        self.assertEqual(original.disposition, BehavioralDisposition.NEUTRAL)
        self.assertEqual(original.assertiveness, 50)
        self.assertEqual(updated.disposition, BehavioralDisposition.AGGRESSIVE)
        self.assertEqual(updated.assertiveness, 82)
        self.assertEqual(updated.risk_tolerance, 23)
        with self.assertRaises(ValueError):
            original.updated(curiosity=101)
        with self.assertRaises(ValueError):
            original.updated(model="unrelated")
        self.assertEqual(original.curiosity, 50)


if __name__ == "__main__":
    unittest.main()
