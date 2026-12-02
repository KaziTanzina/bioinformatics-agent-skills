import unittest

from scripts.taxonomy import taxonomy


class TaxonomyTests(unittest.TestCase):
    def test_agreement_uses_fixed_denominator(self):
        observed = taxonomy(["a", "b", "c", "d", "e"],
                            {"a": "genus1", "b": None, "c": "genus2", "d": "genus3"},
                            {"a": "genus1", "b": None, "c": None, "d": "genus4", "e": None})
        self.assertEqual(observed, {
            "eligible": 5, "agreement": 0.2,
            "counts": {"agree": 1, "disagree": 1, "one_unclassified": 1,
                       "both_unclassified": 1, "missing_output": 1},
        })

    def test_rejects_duplicate_query_ids_and_out_of_scope_calls(self):
        with self.assertRaisesRegex(ValueError, "unique"):
            taxonomy(["a", "a"], {}, {})
        with self.assertRaisesRegex(ValueError, "ineligible"):
            taxonomy(["a"], {"b": "genus1"}, {})
