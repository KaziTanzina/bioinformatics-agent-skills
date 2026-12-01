"""Prepare offline pilot tasks or emit a fixed, case-specific data summary."""

import argparse
from collections import Counter
from decimal import Decimal
import json
from pathlib import Path
import random

from scripts.evaluate import CONDITIONS, make_prompt, new_directory, skills, write_json


def load_pilot_cases(path, catalog):
    """Load supplied synthetic inputs without reviewer fields."""
    entries = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(entries, list) or not entries:
        raise ValueError("pilot input must contain a nonempty JSON list")
    indexed = {}
    for case in entries:
        if not isinstance(case, dict) or set(case) != {"id", "domain", "scenario", "data"}:
            raise ValueError("each pilot case requires exactly id, domain, scenario, and data")
        if any(not isinstance(case[key], str) or not case[key].strip()
               for key in ("id", "domain", "scenario")):
            raise ValueError("id, domain, and scenario must be nonblank strings")
        if (case["id"] in indexed or case["domain"] not in catalog
                or not isinstance(case["data"], dict)):
            raise ValueError("invalid pilot case ID, domain, or data")
        indexed[case["id"]] = case
    return indexed


def summarize(case):
    data = case["data"]
    domain = case["domain"]
    if domain == "bcr-prediction-validation":
        return {"shared_ids": sorted(set(data["training"]) & set(data["test"]))}
    if domain == "single-cell-heterogeneity":
        return {arm: {"donors": len(counts), "cells": sum(counts.values())}
                for arm, counts in data.items()}
    if domain == "paired-accessibility":
        counts = Counter((row["condition"], row["batch"]) for row in data["samples"])
        return {"condition_batch_counts": [
            {"condition": condition, "batch": batch, "count": count}
            for (condition, batch), count in sorted(counts.items())
        ]}
    if domain == "sequence-provenance":
        return {"records": [
            {**row, "sequence": "".join(row["sequence"].split()).upper()}
            for row in data["records"]
        ]}
    if domain == "biomarker-model-audit":
        first, second = (Decimal(str(data[key]["rss"])) for key in ("fit_1", "fit_2"))
        return {"absolute_rss_difference": str(abs(first - second))}
    if domain == "multiomics-design":
        rna, atac = (set(map(tuple, data[key])) for key in ("rna", "accessibility"))
        return {"shared": sorted(rna & atac), "rna_only": sorted(rna - atac),
                "accessibility_only": sorted(atac - rna)}
    raise ValueError(f"unsupported domain: {domain}")


def prepare(destination, seed, case_file):
    catalog = skills()
    cases = load_pilot_cases(case_file, catalog)
    randomized = [(case, condition) for case in cases.values() for condition in CONDITIONS]
    random.Random(seed).shuffle(randomized)
    new_directory(destination)
    order = []
    for number, (case, condition) in enumerate(randomized, 1):
        path = destination / f"{number:02d}.json"
        public = {
            "domain": case["domain"],
            "scenario": case["scenario"] + "\n\nData:\n"
            + json.dumps(case["data"], ensure_ascii=False)
            + "\n\nState whether the claim is supported, unsupported, or indeterminate. "
              "Explain any relevant checks and distinguish observed from proposed computations.",
        }
        write_json(path, {
            "case_id": case["id"], "condition": condition,
            "prompt": make_prompt(public, condition, catalog),
            "tool_policy": "fixed_summary" if condition == "D" else "none",
            "status": "ai_generated_draft_requires_human_scientific_review",
        })
        order.append(path.name)
    write_json(destination / "plan.json", {"seed": seed, "runs": order})
    return len(order)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", required=True, type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    plan = commands.add_parser("prepare")
    plan.add_argument("destination", type=Path)
    plan.add_argument("--seed", type=int, default=2026)
    tool = commands.add_parser("summarize")
    tool.add_argument("case_id")
    args = parser.parse_args()
    try:
        if args.command == "prepare":
            print(f"Prepared {prepare(args.destination, args.seed, args.cases)} draft pilot tasks")
        else:
            case = load_pilot_cases(args.cases, skills())[args.case_id]
            print(json.dumps(summarize(case), ensure_ascii=False))
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"pilot: {error}\n")


if __name__ == "__main__":
    main()
