import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scripts import evaluate


def public_cases():
    # Exercise the full planned scale using mechanical test inputs, not research cases.
    return [
        {"id": f"{domain}-{index}", "domain": domain, "scenario": f"Test input {index}."}
        for domain in evaluate.skills() for index in range(10)
    ]


class EvaluationTests(unittest.TestCase):
    def test_catalog_and_cases(self):
        catalog = evaluate.skills()
        self.assertEqual(len(catalog), 12)
        with tempfile.TemporaryDirectory() as scratch:
            source = Path(scratch) / "cases.json"
            fixture = public_cases()
            evaluate.write_json(source, fixture)
            self.assertEqual(evaluate.load_cases(source, catalog), fixture)
            fixture[0]["answer"] = "reviewer-only field"
            source.write_text(json.dumps(fixture))
            with self.assertRaisesRegex(ValueError, "exactly"):
                evaluate.load_cases(source, catalog)

    def test_condition_prompts(self):
        catalog = evaluate.skills()
        case = public_cases()[0]
        a, b, c, d = [evaluate.make_prompt(case, arm, catalog) for arm in evaluate.CONDITIONS]
        self.assertIn(case["scenario"], a)
        self.assertNotIn(evaluate.GENERAL, a)
        self.assertIn(evaluate.GENERAL, b)
        self.assertIn(catalog[case["domain"]], c)
        self.assertEqual(c, d)

    def test_demonstrations(self):
        examples, checks = evaluate.walks()
        self.assertEqual((len(examples), checks), (12, 8))

    def test_staged_codex_project_contains_only_skills(self):
        with tempfile.TemporaryDirectory() as scratch:
            project = Path(scratch) / "project"
            catalog = evaluate.skills()
            evaluate.stage_skills(project, catalog)
            staged = list(project.rglob("SKILL.md"))
            self.assertEqual(len(staged), 12)
            self.assertEqual({p.name for p in project.iterdir()}, {".agents"})
            for p in staged:
                self.assertEqual(p.read_text(), catalog[p.parent.name])
            with self.assertRaises(FileExistsError):
                evaluate.stage_skills(project, catalog)

    def test_cli_prepares_all_conditions(self):
        with tempfile.TemporaryDirectory() as scratch:
            destination = Path(scratch) / "tasks"
            source = Path(scratch) / "cases.json"
            fixture = public_cases()
            evaluate.write_json(source, fixture)
            result = subprocess.run(
                [sys.executable, "-B", "-m", "scripts.evaluate", "prepare", str(destination), "--cases", str(source)],
                capture_output=True, text=True, cwd=evaluate.ROOT,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            plan = json.loads((destination / "plan.json").read_text())
            tasks = [json.loads((destination / filename).read_text()) for filename in plan["runs"]]
            expected_pairs = {(case["id"], arm) for case in fixture for arm in evaluate.CONDITIONS}
            self.assertEqual(len(tasks), len(expected_pairs))
            self.assertEqual({(task["case_id"], task["condition"]) for task in tasks}, expected_pairs)
            for task in tasks:
                self.assertNotIn("label", task)
                self.assertNotIn("reviewer_check", task)
                self.assertEqual(task["tool_policy"] == "approved_utils_only", task["condition"] == "D")

    def test_record_preserves_provenance(self):
        with tempfile.TemporaryDirectory() as scratch:
            base = Path(scratch)
            task, metadata, response, execution, scores = [
                base / name for name in ("task", "metadata", "response", "log", "scores")
            ]
            evaluate.write_json(task, {"case_id": "toy", "condition": "D", "prompt": "Example"})
            evaluate.write_json(metadata, {
                "model_id": "test-fixture", "settings": {"seed": 1}, "runtime": "test",
                "runtime_version": "0", "outcome": "completed",
            })
            response.write_text("fixture response")
            execution.write_text('{"event":"fixture"}\n')
            evaluate.write_json(scores, {"design": 2})
            output = base / "recorded"
            evaluate.record(output, task, metadata, response, execution, scores)
            manifest = json.loads((output / "manifest.json").read_text())
            self.assertEqual(manifest["case_id"], "toy")
            self.assertEqual(manifest["sha256"]["response.txt"], hashlib.sha256(response.read_bytes()).hexdigest())
            self.assertEqual((output / "scores.json").read_bytes(), scores.read_bytes())
            with self.assertRaises(FileExistsError):
                evaluate.record(output, task, metadata, response, execution, scores)
            execution.write_text("not JSON")
            with self.assertRaises(ValueError):
                evaluate.record(base / "invalid", task, metadata, response, execution)
            self.assertFalse((base / "invalid").exists())
