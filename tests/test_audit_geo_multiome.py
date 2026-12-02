import gzip
import unittest

from scripts.audit_geo_multiome import catalogue_audit, parse_soft, parse_tsv


class GeoCatalogueTests(unittest.TestCase):
    def test_toy_catalogue_flags_missing_counterpart(self):
        rows = parse_tsv(
            b"accession\tsite\tdonor\tassay\nGSM1\t1\t1\tGEX\nGSM2\t1\t1\tATAC\n"
            b"GSM3\t2\t1\tATAC\n"
        )
        result = catalogue_audit(rows)
        self.assertEqual(result["keys_with_both_assays"], 1)
        self.assertEqual(result["donors_at_multiple_sites"], {"1": ["1", "2"]})
        self.assertEqual(result["manifest_check"]["missing"],
                         [("1", "unspecified", "donor1-site2", "GEX")])

    def test_soft_parser_requires_series_and_membership(self):
        sample = b"^SAMPLE = GSM1\n!Sample_title = Site 1 Donor 1 Multiome (GEX)\n"
        with self.assertRaisesRegex(ValueError, "expected GEO series"):
            parse_soft(gzip.compress(b"^SERIES = GSE1\n" + sample))
        with self.assertRaisesRegex(ValueError, "series membership"):
            parse_soft(gzip.compress(b"^SERIES = GSE194122\n" + sample))
        self.assertEqual(parse_soft(gzip.compress(
            b"^SERIES = GSE194122\n!Series_sample_id = GSM1\n" + sample
        )), [("GSM1", "1", "1", "GEX")])
