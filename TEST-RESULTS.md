# Executed checks

## Historical baseline

The original Python suite passed five tests covering sequence case normalization, an invalid base, participant overlap, one incomplete pair, and empty input. The pre-publication audit reproduced that result on Python 3.9.6 with `python3 -B -m unittest discover -s tests -v`. The revised input contract now requires explicitly empty arrays for an empty audit.

## Proposed v0.1 verification

On Python 3.9.6, `python3 -B -m unittest discover -s tests -v` passed all **14 tests**. The expanded suite covers input shape and types, missing fields, whitespace normalization, custom conditions, repeated identifiers and labels, CLI usage and input errors, and synthetic fixture output.

`python3 -B scripts/audit.py examples/synthetic.json` exited successfully and reproduced the historical result:

```json
{
  "identical_sequence_groups": [["A", "B"]],
  "participant_overlap": ["P2"],
  "incomplete_pairs": {"P2": ["relapse"]}
}
```

## Agent demonstration

The author explicitly prompted an agent to load the research-reliability instructions and execute the synthetic audit. That single manually instructed demonstration took place before the revisions and is documented separately from the Python tests. Ten other skills have no documented execution, and all eleven development cases remain unrun. No comparative performance improvement has been demonstrated. [Saved demonstration](results/research-reliability-demo-01.md) · [Evaluation plan](EVALUATION.md)

## Version 0.2.0 candidate rerun

The self-contained public candidate passed all 22 software tests on Python 3.9.6 with `python3 -B -m unittest discover -s tests -v`. The candidate's planner and pilot tests use disposable synthetic software fixtures. The private draft cases are excluded. The candidate also verified seven computations across eleven scripted walkthroughs and reproduced the original synthetic audit output. The historical agent demonstration remains the only recorded agent execution.
