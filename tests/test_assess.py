import json
import subprocess
import sys
import unittest

from scripts.assess import ROOT, assess


def example(name):
    return json.loads((ROOT / "examples/v0.4" / f"{name}.json").read_text())


class AssessmentTests(unittest.TestCase):
    def test_patient_fraction_uses_exact_counts(self):
        result = assess(example("single-cell"))
        self.assertEqual(result["selection"]["skill"], "single-cell-heterogeneity")
        self.assertEqual(result["verdict"], "supported_on_supplied_data")
        evidence = result["execution"]["evidence"]
        self.assertEqual(evidence["P1"]["share_of_selected"], 0.8)
        self.assertEqual({row["within_patient_fraction"] for row in evidence.values()}, {0.4})

    def test_paired_confounding_executes_design_check(self):
        result = assess(example("paired"))
        self.assertEqual(result["verdict"], "unsupported_on_supplied_data")
        self.assertEqual(result["execution"]["evidence"]["rank"], 3)
        self.assertFalse(result["execution"]["evidence"]["estimable"])

    def test_baseline_reports_actual_score_difference(self):
        result = assess(example("baseline"))
        self.assertEqual(result["verdict"], "unsupported_on_supplied_data")
        evidence = result["execution"]["evidence"]
        self.assertEqual((evidence["baseline_brier"], evidence["candidate_brier"]), (0.0625, 0.125))

    def test_ambiguous_question_never_guesses_from_claim(self):
        data = example("single-cell")
        data["question"] = "Does the patient single-cell state differ in a paired batch contrast?"
        result = assess(data, include_packet=True)
        self.assertEqual(result["verdict"], "abstain")
        self.assertEqual(len(result["selection"]["matching_rules"]), 2)
        self.assertEqual(result["execution"]["status"], "not_run")
        self.assertNotIn("reasoning_packet", result)

    def test_unmatched_question_abstains(self):
        data = example("baseline")
        data["question"] = "What does this result mean?"
        result = assess(data)
        self.assertEqual(result["reason"], "no skill rule matched")

    def test_missing_evidence_abstains(self):
        data = example("paired")
        data["data"] = None
        result = assess(data)
        self.assertEqual(result["execution"]["status"], "not_run")
        self.assertEqual(result["verdict"], "abstain")

    def test_missing_or_zero_cell_denominator_abstains(self):
        data = example("single-cell")
        for records in ([], [{"patient": "P0", "eligible": 0, "selected": 0},
                             {"patient": "P1", "eligible": 4, "selected": 1}]):
            with self.subTest(records=records):
                data["data"]["records"] = records
                result = assess(data)
                self.assertEqual(result["execution"]["status"], "executed")
                self.assertEqual(result["verdict"], "abstain")

    def test_population_claim_abstains_after_computation(self):
        data = example("baseline")
        data["claim"] = {"kind": "improves_in_new_populations", "statement": "Generalizes."}
        result = assess(data)
        self.assertEqual(result["verdict"], "abstain")
        self.assertEqual(result["execution"]["status"], "executed")
        self.assertEqual(len(result["unsupported_claims"]), 1)

    def test_malformed_inputs_are_errors(self):
        for data in ([], {"question": "Q"}, {**example("paired"), "claim": "text"},
                     {**example("baseline"), "data": {"records": [{"participant": "P1"}]}}):
            with self.subTest(data=data), self.assertRaises((ValueError, TypeError)):
                assess(data)

    def test_reasoning_packet_records_preparation_only(self):
        result = assess(example("paired"), include_packet=True)
        packet = result.pop("reasoning_packet")
        self.assertEqual(packet["status"], "prepared_not_executed")
        self.assertEqual(packet["assessment"], result)
        self.assertIn("name: paired-accessibility", packet["scientific_skill"])

    def test_cli_renders_actual_json(self):
        result = self.run_cli("examples/v0.4/paired.json", "--reasoning-packet")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["verdict"], "unsupported_on_supplied_data")

    def test_cli_rejects_malformed_json_and_missing_files(self):
        for path in ("README.md", "examples/v0.4/absent.json"):
            with self.subTest(path=path):
                result = self.run_cli(path)
                self.assertEqual(result.returncode, 1)
                self.assertIn("assessment:", result.stderr)
                self.assertEqual(result.stdout, "")

    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-B", "-m", "scripts.assess", *args],
                              cwd=ROOT, capture_output=True, text=True)
