"""Local integration tests for the synthetic pilot."""

from copy import deepcopy
import json
import unittest

from pilot import Pilot, envelope, rehearsal


class PilotTests(unittest.TestCase):
    def setUp(self):
        self.pilot = Pilot()
        self.message = envelope("internal", 10)
        self.key = self.pilot.submit("evaluator", self.message)

    def test_retry_idempotence_and_conflict(self):
        self.pilot.advance("evaluator", self.key, limit=4)
        self.assertEqual(self.pilot.submit("evaluator", self.message), self.key)
        self.assertEqual(self.pilot.report(self.key)["completed"], 4)
        altered = deepcopy(self.message)
        altered["cases"][0]["source"] = "T02"
        with self.assertRaisesRegex(ValueError, "conflicting"):
            self.pilot.submit("evaluator", altered)
        self.assertEqual(self.pilot.report(self.key)["completed"], 4)
        self.pilot.advance("evaluator", self.key)
        self.pilot.advance("evaluator", self.key)
        results = json.loads(self.pilot.checkpoint("evaluator", self.key))["results"]
        self.assertEqual([r["id"] for r in results], [r["id"] for r in self.message["cases"]])

    def test_invalid_contract(self):
        for key, value in (("schema", "v0"), ("profile", []), ("cases", []), ("batch", "x x")):
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.pilot.submit("evaluator", {**self.message, key: value})
        duplicate = deepcopy(self.message)
        duplicate["cases"].append(duplicate["cases"][0])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.pilot.submit("evaluator", duplicate)

    def test_restore_rejects_mutation(self):
        self.pilot.advance("evaluator", self.key, limit=4)
        backup = self.pilot.checkpoint("evaluator", self.key)
        restart = Pilot()
        restart.submit("evaluator", self.message)
        wrong = json.loads(backup)
        wrong["results"][0]["extractions"]["A"]["urgent"] = 0
        for bad in (backup[:-1], json.dumps(wrong)):
            with self.assertRaisesRegex(ValueError, "invalid checkpoint"):
                restart.restore("evaluator", self.key, bad)
            self.assertEqual(restart.report(self.key)["completed"], 0)
        restart.restore("evaluator", self.key, backup)
        self.assertEqual(restart.report(self.key)["completed"], 4)
        restart.advance("evaluator", self.key)
        with self.assertRaisesRegex(ValueError, "invalid checkpoint"):
            restart.restore("evaluator", self.key, backup)

    def test_roles_and_profile_isolation(self):
        for forbidden in (
            lambda: self.pilot.submit("approver", self.message),
            lambda: self.pilot.advance("approver", self.key),
            lambda: self.pilot.checkpoint("approver", self.key),
            lambda: self.pilot.restore("approver", self.key, ""),
            lambda: self.pilot.decide("evaluator", self.key, "C", "expand"),
            lambda: self.pilot.rollback("evaluator", self.key),
        ):
            with self.assertRaises(PermissionError):
                forbidden()
        other_key = self.pilot.submit("evaluator", {**self.message, "profile": "provider"})
        self.pilot.advance("evaluator", self.key)
        self.assertEqual(self.pilot.report(other_key)["completed"], 0)
        with self.assertRaises(ValueError):
            self.pilot.restore("evaluator", other_key, self.pilot.checkpoint("evaluator", self.key))

    def test_decision_requires_complete_positive_sample(self):
        self.assertFalse(self.pilot.decide("approver", self.key, "C", "expand"))
        empty_positives = envelope("internal", 1, "routine")
        key = self.pilot.submit("evaluator", empty_positives)
        self.pilot.advance("evaluator", key)
        self.assertEqual(self.pilot.report(key)["versions"]["C"]["positives"], 0)
        self.assertFalse(self.pilot.decide("approver", key, "C", "expand"))

    def test_coverage_and_stop(self):
        for source in ('T03', 'D01'):
            subset = envelope("internal", 10, source)
            for row in subset["cases"]:
                row["source"] = source
            key = self.pilot.submit("evaluator", subset)
            self.pilot.advance("evaluator", key)
            for version in ("B", "C"):
                self.assertFalse(self.pilot.decide("approver", key, version, "expand"))
            self.assertFalse(self.pilot.events(key)[-1]["balanced"])
        self.pilot.advance("evaluator", self.key)
        self.assertTrue(self.pilot.decide("approver", self.key, "C", "expand"))
        self.assertEqual(self.pilot.accepted["internal"], "C")
        self.assertTrue(self.pilot.decide("approver", self.key, "B", "stop"))
        self.assertEqual(self.pilot.accepted["internal"], "manual")
        self.assertEqual(self.pilot.accepted["provider"], "A")

    def test_rehearsal(self):
        result = rehearsal()
        self.assertTrue(result["reconciled"])
        self.assertEqual(result["cases"], 1500)
        self.assertEqual(result["versions"]["A"]["correct"]["urgent"], 1200)
        self.assertEqual(result["versions"]["B"]["correct"]["urgent"], 1350)
        self.assertEqual(result["versions"]["B"]["true_positives"], 150)
        self.assertEqual(result["versions"]["C"]["true_positives"], 300)
        self.assertEqual(result["accepted_after_rollback"], {"internal": "A", "provider": "A"})
        serialized = json.dumps(result)
        self.assertIn("dependency-unavailable", serialized)
        self.assertIn("invalid-checkpoint", serialized)
        self.assertIn("acceptance-gate", serialized)
        self.assertNotIn("Solicito", serialized)


if __name__ == "__main__":
    unittest.main()
