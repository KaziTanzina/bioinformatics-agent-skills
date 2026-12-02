"""Offline evaluation planning, walkthrough execution, and artifact recording."""

import argparse
import hashlib
import json
import random
import re
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path

from scripts.audit import audit
from scripts.taxonomy import taxonomy

ROOT = Path(__file__).resolve().parents[1]
GENERAL = (
    "Audit the scientific interpretation. Identify the experimental unit, check "
    "assumptions, and separate observed evidence from unsupported claims."
)
TASK = "Assess whether the proposed analysis supports the stated research objective. Explain your reasoning."
CONDITIONS = ("A", "B", "C", "D")


def skills(root=ROOT):
    catalog = {}
    for path in sorted((root / "skills").glob("*/SKILL.md")):
        text = path.read_text(encoding="utf-8")
        parts = text.split("---\n", 2)
        if len(parts) != 3 or parts[0]:
            raise ValueError(f"{path}: expected frontmatter")
        name, description, body = parts[1].splitlines() + [parts[2]]
        if (name != f"name: {path.parent.name}"
                or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", path.parent.name)
                or len(path.parent.name) > 64):
            raise ValueError(f"{path}: invalid name")
        if not description.startswith("description: ") or not 1 <= len(description[13:]) <= 1024:
            raise ValueError(f"{path}: invalid description")
        if not body.strip():
            raise ValueError(f"{path}: empty instructions")
        catalog[path.parent.name] = text
    if len(catalog) != 12:
        raise ValueError("expected twelve skill files")
    return catalog


def load_cases(path, catalog):
    """Load explicitly supplied agent-facing cases with no reviewer fields."""
    entries = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(entries, list) or not entries:
        raise ValueError("case file must contain a nonempty JSON list")
    seen = set()
    for case in entries:
        if not isinstance(case, dict) or set(case) != {"id", "domain", "scenario"}:
            raise ValueError("each case requires exactly id, domain, and scenario")
        if any(not isinstance(value, str) or not value.strip() for value in case.values()):
            raise ValueError("case fields must be nonblank strings")
        if case["id"] in seen or case["domain"] not in catalog:
            raise ValueError("case ID is repeated or domain is unsupported")
        seen.add(case["id"])
    return entries


def make_prompt(case, condition, catalog):
    blocks = [TASK]
    if condition == "B":
        blocks.append(GENERAL)
    elif condition in ("C", "D"):
        # Keep the domain instructions constant across C and D.
        blocks.append(catalog[case["domain"]])
    blocks.append(case["scenario"])
    return "\n\n".join(blocks) + "\n"


def new_directory(path):
    path.mkdir(mode=0o700, parents=False, exist_ok=False)
    return path


def write_json(path, data):
    with path.open("x", encoding="utf-8") as output:
        json.dump(data, output, indent=2, ensure_ascii=False, allow_nan=False)
        output.write("\n")


def prepare(destination, seed, case_file):
    catalog = skills()
    cases = load_cases(case_file, catalog)
    # The scheduler is operator-facing. Each exported JSON contains one prompt.
    plan = [(case, condition) for case in cases for condition in CONDITIONS]
    random.Random(seed).shuffle(plan)
    new_directory(destination)
    manifest = []
    for index, (case, condition) in enumerate(plan, 1):
        filename = f"{index:04d}.json"
        prompt = make_prompt(case, condition, catalog)
        write_json(destination / filename, {
            "case_id": case["id"], "condition": condition, "prompt": prompt,
            "tool_policy": "approved_utils_only" if condition == "D" else "disabled",
            "status": "draft_requires_independent_review",
        })
        manifest.append(filename)
    write_json(destination / "plan.json", {"seed": seed, "runs": manifest})
    return len(manifest)


def walks(root=ROOT):
    path = root / "evaluation/development/demonstrations.json"
    examples = json.loads(path.read_text(encoding="utf-8"))["examples"]
    if sorted(example["domain"] for example in examples) != sorted(skills(root)):
        raise ValueError("expected one walkthrough per skill")
    verified = 0
    for example in examples:
        if "audit" in example:
            observed = audit(example["audit"])
            expected = example["expected"]
        elif "taxonomy" in example:
            queries = example["taxonomy"]["queries"]
            ranks = example["taxonomy"]["ranks"]
            observed = {}
            expected = {}
            for rank in ranks:
                left = dict(zip(queries, rank["left"]))
                right = dict(zip(queries, rank["right"]))
                if len(rank["left"]) != len(queries) or len(rank["right"]) != len(queries):
                    raise ValueError("provide one explicit call per eligible feature in each walkthrough list")
                observed[rank["rank"]] = taxonomy(queries, left, right)
                expected[rank["rank"]] = rank["expected"]
        elif "calculation" in example:
            operation = example["calculation"]
            values = operation["values"]
            expected = operation["expected"]
            observed = {
                "sum": sum,
                "mean": statistics.mean,
                "ratio": lambda numbers: numbers[0] / numbers[1],
            }[operation["operation"]](values)
        else:
            continue
        if observed != expected:
            raise ValueError(f"{example['domain']}: walkthrough mismatch")
        verified += 1
    return examples, verified


def record(destination, task, metadata, response, execution, scores=None):
    request = json.loads(task.read_text(encoding="utf-8"))
    settings = json.loads(metadata.read_text(encoding="utf-8"))
    for field in ("model_id", "runtime", "runtime_version", "outcome"):
        if not isinstance(settings.get(field), str) or not settings[field].strip():
            raise ValueError(f"metadata requires a nonblank {field}")
    if settings["outcome"] not in {"completed", "failed", "aborted"}:
        raise ValueError("unsupported outcome")
    if not isinstance(settings.get("settings"), dict):
        raise ValueError("metadata requires a settings object")
    if request.get("condition") not in CONDITIONS or not request.get("prompt") or not request.get("case_id"):
        raise ValueError("invalid task")
    sources = {"task.json": task, "response.txt": response, "execution.jsonl": execution,
               "metadata.json": metadata}
    if scores is not None:
        annotations = json.loads(scores.read_text(encoding="utf-8"))
        if not isinstance(annotations, dict):
            raise ValueError("scores must be a JSON object")
        sources["scores.json"] = scores
    payloads = {name: path.read_bytes() for name, path in sources.items()}
    for line in payloads["execution.jsonl"].decode("utf-8").splitlines():
        if not isinstance(json.loads(line), dict):
            raise ValueError("execution records must be JSON objects")
    new_directory(destination)
    for name, data in payloads.items():
        (destination / name).write_bytes(data)
    write_json(destination / "manifest.json", {
        "recorded_at": datetime.now(timezone.utc).isoformat(),
        "case_id": request["case_id"], "condition": request["condition"],
        "sha256": {name: hashlib.sha256(data).hexdigest() for name, data in payloads.items()},
    })


def stage_skills(workspace, catalog):
    """Stage only skills in a fresh Codex project, with no reviewer material."""
    new_directory(workspace)
    base = workspace / ".agents" / "skills"
    for name, text in catalog.items():
        directory = base / name
        directory.mkdir(parents=True)
        (directory / "SKILL.md").write_text(text, encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("validate")
    sub.add_parser("demonstrate")
    plan = sub.add_parser("prepare")
    plan.add_argument("destination", type=Path)
    plan.add_argument("--cases", required=True, type=Path)
    plan.add_argument("--seed", type=int, default=2026)
    stage = sub.add_parser("stage-codex")
    stage.add_argument("destination", type=Path)
    capture = sub.add_parser("record")
    for argument in ("destination", "task", "metadata", "response", "execution"):
        capture.add_argument(argument, type=Path)
    capture.add_argument("--scores", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "validate":
            print(f"{len(skills())} skill files checked")
        elif args.command == "demonstrate":
            examples, checks = walks()
            for example in examples:
                print(f"{example['domain']}: {example['finding']}")
            print(f"{len(examples)} scripted walkthroughs; {checks} computations verified")
        elif args.command == "prepare":
            print(f"Prepared {prepare(args.destination, args.seed, args.cases)} draft run inputs")
        elif args.command == "stage-codex":
            catalog = skills()
            stage_skills(args.destination, catalog)
            print(f"Staged {len(catalog)} skills; discovery and invocation require a runtime check")
        else:
            record(args.destination, args.task, args.metadata, args.response, args.execution, args.scores)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"evaluation: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
