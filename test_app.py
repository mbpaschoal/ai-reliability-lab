"""Local Streamlit smoke and regression tests with the frozen answer key."""

import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

import app


ROOT = Path(__file__).resolve().parent


class LocalLabTest(unittest.TestCase):
    def new_session(self):
        harness = AppTest.from_file(str(ROOT / "app.py")).run()
        self.assertFalse(harness.exception)
        return harness

    def compare_b(self):
        harness = self.new_session()
        self.assertNotIn("run", harness.session_state)
        harness.button(key="launch").click().run()
        self.assertFalse(harness.exception)
        return harness

    def test_frozen_b_counterexample(self):
        harness = self.compare_b()
        result = harness.session_state["run"]
        reference, candidate = [result["metrics"][name] for name in ("A", "B")]
        self.assertEqual((reference["count"], candidate["count"]), (10, 10))
        self.assertEqual((reference["errors"]["urgent"], candidate["errors"]["urgent"]), (2, 1))
        self.assertEqual((reference["urgent_detected"], candidate["urgent_detected"]), (2, 1))
        self.assertEqual((reference["urgent_count"], candidate["urgent_count"]), (2, 2))
        self.assertEqual((reference["estimated_cost_cents"], candidate["estimated_cost_cents"]), (100, 40))
        self.assertEqual(candidate["critical_case_ids"], ["T07"])
        self.assertEqual(result["paired_urgency_changes"], {"corrected": 2, "regressed": 1})
        self.assertTrue(result["technical_veto"])
        self.assertEqual(harness.selectbox(key="selected_case_PT").value, "T07")
        self.assertEqual(harness.radio(key="approval_option_PT").options,
                         ["Manter a referência e pedir correção", "Interromper o ensaio"])

    def test_human_review_language_switch_and_reset_keep_raw_metrics(self):
        harness = self.compare_b()
        before = harness.session_state["run"]["metrics"]["B"].copy()
        harness.radio(key="new_urgency_PT").set_value(True).run()
        harness.button(key="record_review").click().run()
        self.assertFalse(harness.exception)
        review = harness.session_state["corrections"]["T07"]
        self.assertTrue(review["urgent"])
        self.assertTrue(review["matches_label"])
        self.assertEqual(review["evidence"], "O prazo vence hoje às 17h.")
        self.assertEqual(harness.session_state["run"]["metrics"]["B"], before)
        self.assertTrue(harness.session_state["run"]["technical_veto"])
        harness.radio(key="approval_option_PT").set_value("reference").run()
        harness.button(key="record_decision").click().run()
        harness.radio(key="lang").set_value("EN").run()
        self.assertFalse(harness.exception)
        self.assertEqual(harness.session_state["decision"], "reference")
        self.assertEqual(harness.selectbox(key="selected_case_EN").value, "T07")
        self.assertIn("Keep the reference and request a fix", harness.radio(key="approval_option_EN").options)
        harness.button(key="reset").click().run()
        self.assertFalse(harness.exception)
        self.assertNotIn("corrections", harness.session_state)
        self.assertNotIn("run", harness.session_state)
        self.assertEqual(harness.radio(key="page_EN").value, "home")
        self.assertEqual(harness.radio(key="lang").value, "EN")

    def test_c_and_independent_session(self):
        harness = self.compare_b()
        fresh = self.new_session()
        self.assertNotIn("run", fresh.session_state)
        harness.selectbox(key="version").set_value("C").run()
        self.assertFalse(harness.exception)
        self.assertNotIn("run", harness.session_state)
        harness.button(key="run_button").click().run()
        self.assertFalse(harness.exception)
        result = harness.session_state["run"]
        self.assertFalse(result["technical_veto"])
        self.assertEqual(result["metrics"]["C"]["errors"], {"action": 0, "quote": 0, "urgent": 0})
        self.assertIn("Encaminhar para outro ensaio", harness.radio(key="approval_option_PT").options)

    def test_zero_positives_does_not_clear_gate(self):
        ordinary = [{"id": "T01", "text": "Solicito revisão da minuta. Pode aguardar."}]
        expected = {"T01": {"urgent": False, "action": "revisão", "quote": "Pode aguardar."}}
        result = app.compare(ordinary, expected, "T", "C")
        self.assertTrue(result["technical_veto"])
        self.assertEqual(result["metrics"]["C"]["urgent_count"], 0)

    def test_invalid_frozen_file_fails_closed_then_recovers(self):
        harness = self.new_session()
        read_bytes = Path.read_bytes

        def corrupted(path):
            return b"[]" if path.name == "cases.json" else read_bytes(path)

        with patch.object(Path, "read_bytes", corrupted):
            harness.button(key="launch").click().run()
        self.assertFalse(harness.exception)
        self.assertNotIn("run", harness.session_state)
        self.assertIn("Nenhum resultado foi salvo", harness.error[0].value)
        harness.button(key="run_button").click().run()
        self.assertFalse(harness.exception)
        self.assertFalse(harness.error)
        self.assertTrue(harness.session_state["run"]["technical_veto"])


if __name__ == "__main__":
    unittest.main()
