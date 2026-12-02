import json
import unittest

from scripts.assess import ROOT, assess


def example(name):
    return json.loads((ROOT / "examples/v0.4" / f"{name}.json").read_text())


class WorkflowTests(unittest.TestCase):
    def test_alignment_flags_specimen_missing_pair_and_replicate(self):
        result = assess(example("multiomics"), include_packet=True)
        self.assertEqual(result["selection"]["skill"], "multiomics-design")
        evidence = result["execution"]["evidence"]
        self.assertEqual(evidence["incomplete_pairs"], {"P1": ["baseline"]})
        self.assertEqual(evidence["specimen_mismatches"][0]["observed"], "S2")
        self.assertEqual(evidence["multiple_libraries"][0]["libraries"], ["L1", "L2"])
        self.assertEqual(result["verdict"], "unsupported_on_supplied_data")
        self.assertEqual(result["reasoning_packet"]["status"], "prepared_not_executed")

    def test_pair_requires_an_explicit_plan_at_both_visits(self):
        payload = example("multiomics")
        payload["data"]["expected"] = payload["data"]["expected"][:2]
        evidence = assess(payload)["execution"]["evidence"]
        self.assertEqual(evidence["incomplete_pairs"], {})
        self.assertEqual(evidence["patients_without_two_planned_visits"], ["P1"])

    def test_sequence_exclusion_changes_declared_denominators(self):
        result = assess(example("provenance"))
        evidence = result["execution"]["evidence"]
        self.assertEqual(evidence["all_records"]["identical_groups"], [["Toy1", "Toy2"]])
        self.assertEqual(evidence["metadata_disagreements"][0]["field"], "specimen")
        self.assertEqual(evidence["scenarios"]["One representative removed"]["distinct_normalized_strings"], 2)
        self.assertEqual(evidence["scenarios"]["Entire identical group removed"]["distinct_normalized_strings"], 1)
        self.assertEqual(result["verdict"], "unsupported_on_supplied_data")

    def test_sequence_missing_metadata_abstains_and_unknown_exclusion_fails(self):
        payload = example("provenance")
        payload["data"]["records"][1]["metadata"] = {}
        self.assertEqual(assess(payload)["verdict"], "abstain")
        payload["data"]["exclusions"]["bad"] = ["unknown"]
        with self.assertRaisesRegex(ValueError, "unknown record"):
            assess(payload)

    def test_taxonomy_keeps_missing_separate_from_unclassified(self):
        result = assess(example("microbiome"))
        evidence = result["execution"]["evidence"]["ranks"]
        self.assertEqual(evidence["species"]["agreement"], 0.2)
        self.assertEqual(evidence["genus"]["agreement"], 0.4)
        self.assertEqual(evidence["species"]["counts"], {
            "agree": 1, "disagree": 1, "one_unclassified": 1,
            "both_unclassified": 1, "missing_output": 1,
        })
        self.assertEqual(result["verdict"], "unsupported_on_supplied_data")

    def test_taxonomy_no_disagreement_with_unresolved_calls_is_indeterminate(self):
        payload = example("microbiome")
        payload["data"]["ranks"].pop("species")
        self.assertEqual(assess(payload)["verdict"], "abstain")
        payload["data"]["ranks"]["genus"]["right"]["unknown"] = "Toy-G"
        with self.assertRaisesRegex(ValueError, "ineligible queries"):
            assess(payload)

    def test_survival_does_not_route_to_generic_baseline(self):
        result = assess(example("survival"))
        self.assertEqual(result["selection"]["skill"], "survival-model-validation")
        brier = result["execution"]["evidence"]["brier"]
        self.assertEqual((brier["baseline_brier"], brier["candidate_brier"]), (0.25, 0.0625))
        self.assertEqual(result["verdict"], "supported_on_supplied_data")

    def test_early_censoring_blocks_comparison_without_complete_case_substitution(self):
        payload = example("survival")
        payload["data"]["outcomes"][1]["time"] = 11
        result = assess(payload)
        evidence = result["execution"]["evidence"]
        self.assertEqual(evidence["censored_before_horizon"], ["Test2"])
        self.assertIsNone(evidence["brier"])
        self.assertEqual(result["verdict"], "abstain")
        payload["data"]["outcomes"][1]["time"] = 12
        self.assertIsNotNone(assess(payload)["execution"]["evidence"]["brier"])

    def test_leakage_flags_and_unknown_timing_hold_verdict(self):
        payload = example("survival")
        del payload["data"]["predictor_timing"]
        self.assertEqual(assess(payload)["verdict"], "abstain")
        payload["data"]["train"].append("Test2")
        payload["data"]["preprocessing_fit_ids"].append("Test1")
        payload["data"]["predictor_timing"] = "after_origin"
        result = assess(payload)
        evidence = result["execution"]["evidence"]
        self.assertEqual(evidence["split"]["overlap"], ["Test2"])
        self.assertEqual(len(evidence["leakage_risks"]), 3)
        self.assertEqual(result["verdict"], "abstain")
        payload["claim"]["kind"] = "survival_split_disjoint"
        self.assertEqual(assess(payload)["verdict"], "unsupported_on_supplied_data")

    def test_survival_outcome_schema_rejects_bad_event_or_duplicate(self):
        payload = example("survival")
        row = payload["data"]["outcomes"][0]
        row["event"] = True
        with self.assertRaisesRegex(ValueError, "right-censored"):
            assess(payload)
        row["event"] = 1
        payload["data"]["outcomes"].append(dict(row))
        with self.assertRaisesRegex(ValueError, "unique test-patient IDs"):
            assess(payload)


if __name__ == "__main__":
    unittest.main()
