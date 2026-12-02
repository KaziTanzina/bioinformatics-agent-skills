import json
from pathlib import Path
import subprocess
import sys
import unittest

from scripts.reliability import alignment, baseline, contributions, design, reference, taxonomy


class ReliabilityTests(unittest.TestCase):
    def test_rank_deficiency_can_preserve_a_contrast(self):
        matrix = [[1, 0, 0], [1, 1, 1], [1, 1, 1]]
        self.assertEqual(design(matrix, [0, 1, 0]),
                         {"rank": 2, "columns": 3, "residual_df": 1, "estimable": False})
        self.assertTrue(design(matrix, [0, 1, 1])["estimable"])
        self.assertEqual(design([[1, "1/10"], [1, "2/10"]], [0, 1])["rank"], 2)
        with self.assertRaises(ValueError):
            design([[1]], [0, 1])

    def test_alignment_rejects_duplicate_libraries(self):
        row = {"patient": "P", "visit": "V", "specimen": "S", "assay": "RNA", "library": "L"}
        with self.assertRaises(ValueError):
            alignment([], [row, row])

    def test_empty_denominators(self):
        self.assertEqual(contributions([{"patient": "P", "eligible": 0, "selected": 0}]),
                         {"P": {"eligible": 0, "selected": 0, "share_of_selected": None,
                                "within_patient_fraction": None}})
        with self.assertRaises(ValueError):
            contributions([{"patient": "P", "eligible": 1, "selected": 2}])

    def test_missing_output_is_distinct_from_null(self):
        result = taxonomy(["a", "b"], {"a": None}, {"a": None, "b": None})
        self.assertEqual(result["counts"]["both_unclassified"], 1)
        self.assertEqual(result["counts"]["missing_output"], 1)
        with self.assertRaises(ValueError):
            taxonomy(["a"], {"b": "1"}, {})

    def test_reference_missing_and_mismatch(self):
        self.assertEqual(reference({"assembly": "A", "digest": "1"},
                                   {"runs": {"assembly": "B"}}),
                         {"runs": {"missing": ["digest"], "mismatched": ["assembly"]}})

    def test_synthetic_cli(self):
        root = Path(__file__).resolve().parents[1]
        result = subprocess.run(
            [sys.executable, "-B", "-m", "scripts.reliability", "examples/reliability-synthetic.json"],
            cwd=root, capture_output=True, text=True, check=True,
        )
        observed = json.loads(result.stdout)
        self.assertFalse(observed["design"]["estimable"])
        self.assertEqual(observed["alignment"]["missing"], [["P1", "baseline", "S1", "ATAC"]])
        self.assertEqual(observed["alignment"]["unexpected"], [["P1", "baseline", "S2", "ATAC"]])
        self.assertEqual(observed["alignment"]["multiple_libraries"][0]["libraries"], ["L1", "L2"])
        self.assertEqual(observed["contributions"]["P1"]["share_of_selected"], 0.9)
        self.assertEqual(observed["taxonomy"]["agreement"], 0.2)
        self.assertEqual(set(observed["taxonomy"]["counts"].values()), {1})

    def test_baseline_uses_equal_participant_weights(self):
        path = Path(__file__).resolve().parents[1] / "examples/question-driven-synthetic.json"
        fixture = json.loads(path.read_text())
        result = baseline(fixture["baseline"]["records"])
        self.assertEqual(result["baseline_brier"], 0.0625)
        self.assertEqual(result["candidate_brier"], 0.125)
        self.assertEqual(result["candidate_minus_baseline"], 0.0625)
        self.assertEqual(result["participants"]["P1"]["candidate_brier"], 0)
        self.assertEqual(result["participants"]["P2"]["candidate_brier"], 0.25)

    def test_baseline_rejects_missing_mate_and_duplicate_observations(self):
        row = {"participant": "P", "observation": "O", "outcome": 1,
               "baseline": 0.5, "candidate": 0.25}
        with self.assertRaises(ValueError):
            baseline([{**row, "candidate": None}])
        with self.assertRaises(ValueError):
            baseline([row, row])

    def test_paired_design_distinguishes_batch_overlap(self):
        confounded = [[1, 0, 0, 0], [1, 0, 1, 1], [1, 1, 0, 0], [1, 1, 1, 1]]
        crossed = [[1, 0, 0, 0], [1, 0, 1, 1], [1, 1, 0, 1], [1, 1, 1, 0]]
        self.assertFalse(design(confounded, [0, 0, 1, 0])["estimable"])
        self.assertTrue(design(crossed, [0, 0, 1, 0])["estimable"])
        self.assertEqual(design(crossed, [0, 0, 1, 0])["residual_df"], 0)
