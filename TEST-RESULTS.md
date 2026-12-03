# Test and reproducibility record

## Software verification

All **71 tests** passed in the staged release on Python **3.9.6** and **3.13.9** using `python3 -B -m unittest discover -s tests -q` with the corresponding interpreter. The suite includes synthetic calculation checks, local HTTP handler tests, table upload and export coverage, and public metadata parser tests. HTTP handler tests use in-memory connections.

The validator checked **12 skill files**. The scripted walkthrough command ran **12 walkthroughs** and verified **eight computations**. The legacy audit and question-driven reliability script passed. All **seven v0.4 JSON examples** executed through the assessment CLI. The GSE194122 catalogue and GSE183904 aggregate outputs replayed byte for byte. The gastric replay used the existing local crosswalk, which is outside the public release.

The checks above ran locally on macOS. GitHub Actions uses Ubuntu 24.04 with Python 3.9 and 3.12. Software tests run #5 succeeded for the public v0.4.0 release commit `9c7500a`. [Run #7](https://github.com/KaziTanzina/bioinformatics-agent-skills/actions/runs/46962837753) succeeded for `5f73c9d` on `main`, with both Python jobs completing successfully.

The [native Codex demonstration](results/native-codex-demonstration.md) documents two synthetic feasibility sessions. Comparative agent experiments remain pending.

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

## Historical agent demonstration

The author explicitly prompted an agent to load the research-reliability instructions and execute the synthetic audit. That single manually instructed demonstration took place before the revisions and is documented separately from the Python tests. At that stage, ten other skills had no documented execution, and all eleven development cases remained unrun. No comparative performance improvement has been demonstrated. [Saved demonstration](results/research-reliability-demo-01.md) · [Evaluation plan](EVALUATION.md)

## Version 0.2.0 candidate rerun

The self-contained public candidate passed all 22 software tests on Python 3.9.6 with `python3 -B -m unittest discover -s tests -v`. The candidate's planner and pilot tests use disposable synthetic software fixtures. The private draft cases are excluded. The candidate also verified seven computations across eleven scripted walkthroughs and reproduced the original synthetic audit output. The historical agent demonstration was the only recorded agent execution at that stage.

## Version 0.3.0 staged release

All **33 tests passed** inside the release directory on both Python **3.9.6** and **3.13.9** using `python3 -B -m unittest discover -s tests -v` and `python3.13 -B -m unittest discover -s tests -v`. On both interpreters, the catalog check found 12 skill files, the walkthrough runner verified eight checks across twelve examples, and the historical synthetic audit reproduced its output. Both structured reliability fixtures ran successfully. The public evaluation tests use disposable synthetic inputs.

The [question-driven fixture](examples/question-driven-synthetic.json) returned an 80% share of the state cells for P1 and a 40% within-patient fraction for each patient, an unestimable visit contrast with rank 3 of 4, and equal-participant Brier losses of 0.0625 for the baseline and 0.125 for the augmented predictor. [Interpretation](DEMONSTRATIONS.md)

The GitHub Actions workflow uses Ubuntu 24.04. [Hosted Software tests run #4](https://github.com/KaziTanzina/bioinformatics-agent-skills/actions?query=branch%3Amain) succeeded for the public v0.3.0 release commit `efafdf6`.
