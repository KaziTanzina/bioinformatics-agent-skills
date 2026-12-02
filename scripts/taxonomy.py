"""Compare pre-harmonized microbiome calls at a single taxonomic rank."""

from collections import Counter

from scripts.audit import nonblank_string


def taxonomy(queries, left, right):
    """Compare already-harmonized taxon identifiers at one declared rank."""
    if not isinstance(queries, list) or not queries:
        raise ValueError("queries must be a nonempty list")
    expected = {nonblank_string(query, "query") for query in queries}
    if len(expected) != len(queries):
        raise ValueError("queries must be unique")
    if not isinstance(left, dict) or not isinstance(right, dict):
        raise ValueError("calls must map query IDs to taxonomy IDs or null")
    states = Counter()
    for calls in (left, right):
        if calls.keys() - expected:
            raise ValueError("calls contain ineligible queries")
        for taxon in calls.values():
            if taxon is not None:
                nonblank_string(taxon, "taxon")
    for query in expected:
        if query not in left or query not in right:
            states["missing_output"] += 1
        elif left[query] is None and right[query] is None:
            states["both_unclassified"] += 1
        elif left[query] is None or right[query] is None:
            states["one_unclassified"] += 1
        elif left[query] == right[query]:
            states["agree"] += 1
        else:
            states["disagree"] += 1
    return {"eligible": len(expected), "agreement": states["agree"] / len(expected),
            "counts": {key: states[key] for key in
                       ("agree", "disagree", "one_unclassified", "both_unclassified", "missing_output")}}
