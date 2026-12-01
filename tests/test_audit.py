import json
from pathlib import Path
import subprocess
import sys
import unittest

from scripts.audit import audit


ROOT = Path(__file__).resolve().parents[1]


def fixture(**updates):
    data = {
        "sequences": [],
        "train_participants": [],
        "test_participants": [],
        "samples": [],
    }
    data.update(updates)
    return data


class AuditTests(unittest.TestCase):
    def test_duplicates(self):
        data = fixture(sequences=[
            {"id": "a", "sequence": "ACGT"},
            {"id": "b", "sequence": "acgt"},
        ])
        self.assertEqual(audit(data)["identical_sequence_groups"], [["a", "b"]])

    def test_overlap(self):
        data = fixture(train_participants=["p", "P"], test_participants=["p", "P "])
        self.assertEqual(audit(data)["participant_overlap"], ["p"])

    def test_pair(self):
        data = fixture(samples=[{"patient": "p", "condition": "diagnosis"}])
        self.assertEqual(audit(data)["incomplete_pairs"], {"p": ["relapse"]})

    def test_empty(self):
        self.assertEqual(audit(fixture()), {
            "identical_sequence_groups": [],
            "participant_overlap": [],
            "incomplete_pairs": {},
        })

    def test_invalid(self):
        for sequence in ("?", "", "  ", "ſ"):
            with self.subTest(sequence=sequence), self.assertRaises(ValueError):
                audit(fixture(sequences=[{"id": "a", "sequence": sequence}]))

    def test_missing_required_fields(self):
        for key in fixture():
            data = fixture()
            del data[key]
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, key):
                audit(data)
        for collection, record, field in (
            ("sequences", {"sequence": "A"}, "id"),
            ("sequences", {"id": "a"}, "sequence"),
            ("samples", {"condition": "diagnosis"}, "patient"),
            ("samples", {"patient": "p"}, "condition"),
        ):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, field):
                audit(fixture(**{collection: [record]}))

    def test_wrong_types(self):
        for data in (
            [], None, fixture(sequences={}), fixture(sequences=[None]),
            fixture(train_participants=[42]), fixture(test_participants="p"),
            fixture(samples=[[]]), fixture(samples=[{"patient": "p", "condition": 1}]),
            fixture(required_conditions=[None]),
        ):
            with self.subTest(data=data), self.assertRaises(ValueError):
                audit(data)

    def test_whitespace_normalization(self):
        data = fixture(sequences=[
            {"id": "b", "sequence": " n \nR\t"},
            {"id": "a", "sequence": "NR"},
        ])
        self.assertEqual(audit(data)["identical_sequence_groups"], [["a", "b"]])

    def test_custom_conditions(self):
        data = fixture(
            required_conditions=["baseline", "follow-up"],
            samples=[
                {"patient": "p", "condition": "baseline"},
                {"patient": "q", "condition": "baseline"},
                {"patient": "q", "condition": "follow-up"},
            ],
        )
        self.assertEqual(audit(data)["incomplete_pairs"], {"p": ["follow-up"]})
        with self.assertRaisesRegex(ValueError, "required_conditions"):
            audit(fixture(required_conditions=[]))

    def test_repeated_sequence_id(self):
        data = fixture(sequences=[
            {"id": "a", "sequence": "A"},
            {"id": "a", "sequence": "C"},
        ])
        with self.assertRaisesRegex(ValueError, "duplicates an earlier sequence ID"):
            audit(data)

    def test_repeated_participants_and_conditions(self):
        data = fixture(
            train_participants=["p", "p", "absent"],
            test_participants=["p", "p"],
            samples=[{"patient": "p", "condition": "diagnosis"}] * 2,
        )
        self.assertEqual(audit(data)["participant_overlap"], ["p"])
        self.assertEqual(audit(data)["incomplete_pairs"], {"p": ["relapse"]})


class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, "-B", str(ROOT / "scripts/audit.py"), *args],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )

    def test_usage_error(self):
        result = self.run_cli()
        self.assertEqual(result.returncode, 2)
        self.assertIn("usage:", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_input_errors(self):
        for path, message in (
            ("examples/missing.json", "No such file"),
            ("README.md", "Expecting value"),
            ("benchmarks/research-reliability.json", "input.sequences is required"),
        ):
            with self.subTest(path=path):
                result = self.run_cli(path)
                self.assertEqual(result.returncode, 1)
                self.assertIn(message, result.stderr)
                self.assertNotIn("Traceback", result.stderr)
                self.assertEqual(result.stdout, "")

    def test_synthetic_output(self):
        result = self.run_cli("examples/synthetic.json")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, "")
        self.assertEqual(json.loads(result.stdout), {
            "identical_sequence_groups": [["A", "B"]],
            "participant_overlap": ["P2"],
            "incomplete_pairs": {"P2": ["relapse"]},
        })
