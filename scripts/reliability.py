"""Audit supplied study-design metadata without fitting a biological model."""

import argparse
from collections import defaultdict
from fractions import Fraction
import json
from pathlib import Path
from statistics import mean

from scripts.audit import nonblank_string
from scripts.taxonomy import taxonomy


def _rank(rows, width):
    """Compute exact rank on a mutable copy of a small rational matrix."""
    rows = [row[:] for row in rows]
    pivot = 0
    for column in range(width):
        index = next((i for i in range(pivot, len(rows)) if rows[i][column]), None)
        if index is None:
            continue
        rows[pivot], rows[index] = rows[index], rows[pivot]
        for row in rows[pivot + 1:]:
            scale = row[column] / rows[pivot][column]
            for j in range(column, width):
                row[j] -= scale * rows[pivot][j]
        pivot += 1
    return pivot


def design(matrix, contrast):
    """Check whether a coefficient contrast lies in the row space of X."""
    if not isinstance(contrast, list) or not contrast:
        raise ValueError("contrast must be a nonempty list")
    width = len(contrast)
    if not isinstance(matrix, list) or not matrix:
        raise ValueError("matrix must contain at least one row")

    def convert(row):
        if not isinstance(row, list) or len(row) != width:
            raise ValueError("matrix rows and contrast must have the same width")
        if any(type(value) not in (int, float, str) for value in row):
            raise ValueError("matrix and contrast require rational values")
        return [Fraction(str(value)) for value in row]

    rows = [convert(row) for row in matrix]
    rank = _rank(rows, width)
    return {"rank": rank, "columns": width, "residual_df": len(rows) - rank,
            "estimable": _rank(rows + [convert(contrast)], width) == rank}


def _unique_rows(rows, key, fields):
    if not isinstance(rows, list):
        raise ValueError("records must be a list")
    indexed = {}
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("each record must be an object")
        identity = tuple(nonblank_string(row.get(field), field) for field in key)
        if identity in indexed:
            raise ValueError(f"repeated key {identity}")
        indexed[identity] = tuple(nonblank_string(row.get(field), field) for field in fields)
    return indexed


def alignment(expected, observed):
    """Compare expected specimen-assay tuples against uniquely keyed libraries."""
    fields = ("patient", "visit", "specimen", "assay")
    planned = _unique_rows(expected, fields, ())
    libraries = _unique_rows(observed, ("library",), fields)
    by_tuple = defaultdict(list)
    for (library,), key in libraries.items():
        by_tuple[key].append(library)
    return {
        "missing": sorted(planned.keys() - by_tuple.keys()),
        "unexpected": sorted(by_tuple.keys() - planned.keys()),
        "multiple_libraries": [
            {"key": key, "libraries": sorted(ids)}
            for key, ids in sorted(by_tuple.items()) if len(ids) > 1
        ],
    }


def contributions(records):
    """Report both cluster and within-patient denominators."""
    _unique_rows(records, ("patient",), ())
    counts = {}
    for record in records:
        eligible, selected = record.get("eligible"), record.get("selected")
        if type(eligible) is not int or type(selected) is not int or not 0 <= selected <= eligible:
            raise ValueError("counts must be integers with 0 <= selected <= eligible")
        counts[record["patient"]] = (eligible, selected)
    total = sum(selected for _, selected in counts.values())
    return {
        patient: {"eligible": eligible, "selected": selected,
                  "share_of_selected": selected / total if total else None,
                  "within_patient_fraction": selected / eligible if eligible else None}
        for patient, (eligible, selected) in sorted(counts.items())
    }


def reference(expected, artifacts):
    """Compare declared reference fingerprints field by field."""
    if not isinstance(expected, dict) or not expected:
        raise ValueError("reference must declare at least one field")
    if not isinstance(artifacts, dict):
        raise ValueError("artifacts must map IDs to metadata objects")
    for key, value in expected.items():
        nonblank_string(key, "reference field")
        nonblank_string(value, key)
    findings = {}
    for artifact, metadata in sorted(artifacts.items()):
        if not isinstance(metadata, dict):
            raise ValueError("artifact metadata must be an object")
        missing, mismatched = [], []
        for key, value in sorted(expected.items()):
            observed = metadata.get(key)
            if observed is None:
                missing.append(key)
            elif nonblank_string(observed, key) != value:
                mismatched.append(key)
        findings[artifact] = {"missing": missing, "mismatched": mismatched}
    return findings


def baseline(records):
    """Compare binary probability forecasts on identical supplied observations."""
    _unique_rows(records, ("participant", "observation"), ())
    if not records:
        raise ValueError("baseline comparison requires observations")
    losses = defaultdict(list)
    for row in records:
        outcome = row.get("outcome")
        if type(outcome) is not int or outcome not in (0, 1):
            raise ValueError("outcome must be 0 or 1")
        probabilities = (row.get("baseline"), row.get("candidate"))
        if any(type(p) not in (int, float) or not 0 <= p <= 1 for p in probabilities):
            raise ValueError("probabilities must be numbers between 0 and 1")
        losses[row["participant"]].append(tuple((p - outcome) ** 2 for p in probabilities))
    participants = {}
    for participant, pairs in sorted(losses.items()):
        simple, complex_score = map(mean, zip(*pairs))
        participants[participant] = {"observations": len(pairs), "baseline_brier": simple,
                                     "candidate_brier": complex_score}
    simple = mean(row["baseline_brier"] for row in participants.values())
    complex_score = mean(row["candidate_brier"] for row in participants.values())
    return {"participants": participants, "baseline_brier": simple,
            "candidate_brier": complex_score, "candidate_minus_baseline": complex_score - simple}


CHECKS = {"design": design, "alignment": alignment, "contributions": contributions,
          "taxonomy": taxonomy, "reference": reference, "baseline": baseline}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not data:
            raise ValueError("input must be a nonempty object of named checks")
        results = {name: CHECKS[name](**inputs) for name, inputs in data.items()}
    except (OSError, ValueError, TypeError, KeyError, ZeroDivisionError) as error:
        parser.exit(1, f"reliability: {error}\n")
    print(json.dumps(results, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
