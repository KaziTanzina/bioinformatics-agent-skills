import json
from pathlib import Path
import tempfile
import unittest

from scripts.pilot import prepare, summarize


def fixtures():
    payloads = {
        "bcr-prediction-validation": {"training": ["a", "b"], "test": ["b", "c"]},
        "single-cell-heterogeneity": {"treated": {"a": 5}, "control": {"b": 7}},
        "paired-accessibility": {"samples": [{"condition": "first", "batch": "x"}]},
        "sequence-provenance": {"records": [{"sequence": " ag t "}]},
        "biomarker-model-audit": {"fit_1": {"rss": 1.12}, "fit_2": {"rss": 1.11}},
        "multiomics-design": {
            "rna": [["a", "visit", "specimen"]],
            "accessibility": [["a", "visit", "specimen"]],
        },
    }
    return [
        {"id": f"T{index}", "domain": domain, "scenario": "Software smoke test.", "data": data}
        for index, (domain, data) in enumerate(payloads.items(), 1)
    ]


class PilotTests(unittest.TestCase):
    def test_fixed_summaries_cover_all_six_domains(self):
        self.assertEqual([summarize(case) for case in fixtures()], [
            {"shared_ids": ["b"]},
            {"treated": {"donors": 1, "cells": 5}, "control": {"donors": 1, "cells": 7}},
            {"condition_batch_counts": [{"condition": "first", "batch": "x", "count": 1}]},
            {"records": [{"sequence": "AGT"}]},
            {"absolute_rss_difference": "0.01"},
            {"shared": [("a", "visit", "specimen")], "rna_only": [], "accessibility_only": []},
        ])

    def test_plan_is_deterministic_and_has_no_reviewer_fields(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            source = root / "cases.json"
            source.write_text(json.dumps(fixtures()))
            first, second = root / "first", root / "second"
            self.assertEqual(prepare(first, 2026, source), 24)
            self.assertEqual(prepare(second, 2026, source), 24)
            tasks = {}
            for path in first.glob("[0-9][0-9].json"):
                self.assertEqual(path.read_bytes(), (second / path.name).read_bytes())
                task = json.loads(path.read_text())
                self.assertEqual(set(task), {"case_id", "condition", "prompt", "tool_policy", "status"})
                tasks[task["case_id"], task["condition"]] = task
            cases = {case["id"] for case in fixtures()}
            self.assertEqual(set(tasks), {(case, arm) for case in cases for arm in "ABCD"})
            for case in cases:
                self.assertEqual(tasks[case, "C"]["prompt"], tasks[case, "D"]["prompt"])
                self.assertEqual([tasks[case, arm]["tool_policy"] for arm in "ABCD"],
                                 ["none", "none", "none", "fixed_summary"])
