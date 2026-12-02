# Version 0.2 evaluation methodology

## Four-arm experiment

| Arm | Instructions | Tools |
|---|---|---|
| A | Common scientific task only | Disabled |
| B | Common task plus general scientific audit instructions | Disabled |
| C | Common task plus the relevant domain skill text | Disabled |
| D | Same initial prompt as C | Approved computation only |

Use a fresh session per task. Hold the model version, effective settings, context, evidence, response budget, and timeout constant. Freeze case labels, tools, conditions, and endpoints after independent scientific review. Compare C versus B on correct error detection, report false-positive rates on scientifically valid cases, and preregister D eligibility before comparing D versus C. Explicitly supplied skill text tests the effect of instructions. Automatic runtime skill discovery needs a separate experiment.

Keep reviewer keys, private files, other arm inputs, and scores out of the model's readable environment. A task file's tool-policy field records the intended policy. The runtime or operator must enforce it. A fixed operator-mediated tool changes the interaction as well as tool availability, so its comparison estimates the combined effect. Use the [reviewer rubric](RUBRIC.md), blind reviewers to condition where feasible, and report denominators, missing outputs, uncertainty, and per-domain results.

## Public examples and software

This release contains twelve [synthetic walkthroughs](development/demonstrations.json) and the unrun development prompts in the repository-root `benchmarks/` directory. The separate 110-case draft pool and six pilot drafts require independent scientific review. Their companion answers and task bundles are outside this package. Replace exposed drafts with independently authored held-out cases before formal evaluation.

The microbiome walkthrough checks species- and genus-level agreement counts from synthetic classifier outputs. The original 110-case pool covers eleven domains. The microbiome prototype has no draft case pairs or pilot task in those pools.

Run from the package root with Python 3.9 or later. No third-party Python modules or API credentials are required.

```sh
python3 -B -m scripts.evaluate validate
python3 -B -m scripts.evaluate demonstrate
python3 -B -m unittest discover -s tests -v
```

To generate tasks for your own cases, prepare a JSON array of objects with exactly `id`, `domain` (a skill directory name), and `scenario`. Supply only model-visible evidence. The CLI writes four task JSON files per input case in seeded order to a fresh output directory. Scientific and security review of content remains the operator's responsibility.

```sh
python3 -B -m scripts.evaluate prepare work-plan --seed 2026 --cases your-cases.json
```

For structured pilot cases, supply the same fields plus a `data` object. Available summaries cover participant ID overlap, donor and cell counts, condition-by-batch counts, sequence formatting with provenance fields, residual differences, and exact specimen tuples. The code shows the input shape for each domain. The public tests use invented software fixtures rather than the draft pilot cases. Only pass the summary for the current D case to its agent. [Pilot utility](../scripts/pilot.py) · [Public test fixtures](../tests/test_pilot.py)

```sh
python3 -B -m scripts.pilot --cases your-pilot-inputs.json prepare pilot-plan --seed 2026
python3 -B -m scripts.pilot --cases your-pilot-inputs.json summarize CASE_ID
```

The skill stager can copy all twelve definitions to a fresh project under `.agents/skills/`. Catalog discovery and invocation remain unverified on the tested runtime. The local catalog checker verifies the repository's minimal metadata convention.

```sh
python3 -B -m scripts.evaluate stage-codex local-project
```

## Record a run

Use the task JSON, metadata JSON, final response text, and a JSON Lines execution log. Metadata requires `model_id`, `runtime`, `runtime_version`, `outcome` (`completed`, `failed`, or `aborted`), and a `settings` object. Include effective inference settings, tool inventory, versions, and timing where available. Use an empty execution log for zero events. Optional `--scores` accepts reviewer-supplied JSON. Keep reviewed, sanitized artifacts separate from the inference workspace.

```sh
python3 -B -m scripts.evaluate record run-001 task.json metadata.json response.txt execution.jsonl
```

The recorder copies supplied artifacts and writes hashes. It does not execute a model, enforce tool policy, redact secrets, or score responses. The pilot is proposed and has yielded no comparative evidence. [Test record](../TEST-RESULTS.md)
