import gzip
from pathlib import Path
import tempfile
import unittest

from scripts.audit_geo_gastric import assessment, patient_records


class GastricLinkageTests(unittest.TestCase):
    def test_missing_annotations_abstain(self):
        result = assessment()
        self.assertEqual(result["verdict"], "abstain")
        self.assertEqual(result["execution"]["status"], "not_run")

    def test_fixture_requires_sample_qualified_barcode_and_complete_scope(self):
        records = [
            {"accession": "GSM1", "sample_file": "sample1.csv", "patient": "p1", "tissue": "primary_tumor"},
            {"accession": "GSM2", "sample_file": "sample2.csv", "patient": "p2", "tissue": "primary_tumor"},
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            annotations = path / "annotations.tsv"
            header = "accession\tbarcode\tlineage\tstate\n"
            rows = "GSM1\tcell\tEpithelial\tEpiInt1\nGSM2\tcell\tEpithelial\tOther\n"
            annotations.write_text(header + rows, encoding="utf-8")
            for row in records:
                filename = f"{row['accession']}_{row['sample_file']}.gz"
                (path / filename).write_bytes(gzip.compress(b"gene,cell\n"))
            summary = patient_records(records, annotations, path)
            self.assertEqual([row["selected"] for row in summary], [1, 0])
            annotations.write_text(header + rows.replace("GSM2\tcell", "GSM2\tunknown"), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "unmatched annotation barcodes"):
                patient_records(records, annotations, path)
            annotations.write_text(header + rows.splitlines()[0] + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "does not cover"):
                patient_records(records, annotations, path)
