"""Deterministic checks for synthetic research-design metadata."""

import argparse
import json
import sys
from collections import defaultdict


def required_field(record, key, location, expected_type):
    if key not in record:
        raise ValueError(f"{location}.{key} is required")
    value = record[key]
    if not isinstance(value, expected_type):
        raise ValueError(f"{location}.{key} must be a {expected_type.__name__}")
    return value


def nonblank_string(value, location):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{location} must be a nonblank string")
    return value


def string_set(values, location):
    return {
        nonblank_string(value, f"{location}[{index}]")
        for index, value in enumerate(values)
    }


def audit(data):
    """Return the findings, or raise ValueError for invalid input."""
    if not isinstance(data, dict):
        raise ValueError("input must be a JSON object")

    sequences = required_field(data, "sequences", "input", list)
    train = required_field(data, "train_participants", "input", list)
    test = required_field(data, "test_participants", "input", list)
    samples = required_field(data, "samples", "input", list)

    required = {"diagnosis", "relapse"}
    if "required_conditions" in data:
        conditions = required_field(data, "required_conditions", "input", list)
        required = string_set(conditions, "required_conditions")
        if not required:
            raise ValueError("required_conditions must contain at least one label")

    groups = defaultdict(list)
    sequence_ids = set()
    for index, record in enumerate(sequences):
        location = f"sequences[{index}]"
        if not isinstance(record, dict):
            raise ValueError(f"{location} must be an object")
        record_id = nonblank_string(record.get("id"), f"{location}.id")
        if record_id in sequence_ids:
            raise ValueError(f"{location}.id duplicates an earlier sequence ID")
        sequence_ids.add(record_id)
        raw = nonblank_string(record.get("sequence"), f"{location}.sequence")
        sequence = "".join(raw.split())
        if any(base not in "ACGTRYSWKMBDHVNacgtryswkmbdhvn" for base in sequence):
            raise ValueError(f"{location}.sequence contains an invalid DNA code")
        groups[sequence.upper()].append(record_id)

    pairs = defaultdict(set)
    for index, record in enumerate(samples):
        location = f"samples[{index}]"
        if not isinstance(record, dict):
            raise ValueError(f"{location} must be an object")
        patient = nonblank_string(record.get("patient"), f"{location}.patient")
        condition = nonblank_string(record.get("condition"), f"{location}.condition")
        pairs[patient].add(condition)

    overlap = string_set(train, "train_participants") & string_set(
        test, "test_participants"
    )
    return {
        "identical_sequence_groups": sorted(
            sorted(ids) for ids in groups.values() if len(ids) > 1
        ),
        "participant_overlap": sorted(overlap),
        "incomplete_pairs": {
            patient: sorted(required - observed)
            for patient, observed in sorted(pairs.items())
            if required - observed
        },
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="path to a UTF-8 JSON file")
    args = parser.parse_args(argv)
    try:
        with open(args.input, encoding="utf-8") as source:
            findings = audit(json.load(source))
    except (OSError, ValueError, RecursionError) as error:
        print(f"{parser.prog}: {error}", file=sys.stderr)
        return 1
    print(json.dumps(findings, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
