# Three question-driven demonstrations

Run from the repository root with Python 3.9 or later. All inputs are synthetic.

```sh
python3 -B -m scripts.reliability examples/question-driven-synthetic.json
```

## 1. Does cell concentration imply higher within-patient frequency?

P1 contributes 80 of the 100 state cells. All three patients have the same observed within-patient proportion of 40%. The apparent concentration reflects unequal numbers of eligible cells in this fixture. In other data, biological enrichment, differential recovery or QC, and annotation differences could also contribute.

The minimum check is to compare both denominators. Excluding P1 would leave 20 state cells among 50 eligible cells, still 40% in this fixture. This is a descriptive result for three sampled patients. It cannot establish population prevalence, a survival association, or influence on a fitted contrast.

## 2. Can a matched accessibility contrast distinguish visit from batch?

The design rows are P1 baseline, P1 follow-up, P2 baseline, P2 follow-up. The columns are intercept, P2 indicator, follow-up indicator, and batch B indicator. Both patients change batch at follow-up. A paired pattern could reflect biology, processing, or both.

The minimum check is whether the visit contrast is estimable after including patient and batch. The supplied matrix has rank 3 of 4 and the visit contrast is unestimable because the follow-up and batch B columns are identical. Omitting batch would produce a visit coefficient that mixes the two effects. A separate crossed-batch toy design in the unit tests makes the contrast estimable but leaves zero residual degrees of freedom. An informative analysis needs batch overlap and independent replication. Resampling the confounded pairs cannot separate the effects.

## 3. Do additional predictors improve on a biological baseline?

Two synthetic participants have supplied binary outcomes and paired probabilities from a hypothetical biological-feature baseline and an augmented predictor. The augmented predictor helps P1, who contributes three observations, and hurts P2, who contributes one. Differences could reflect genuine signal, group heterogeneity, or chance. In real data, timing, leakage, and ascertainment can also explain differences.

The minimum check is to score both predictors on the same observations and aggregate at the target unit. The code averages squared probability errors within each participant, then gives each participant equal weight.

| Scoring unit | Baseline Brier loss | Augmented Brier loss |
|---|---:|---:|
| P1 | 0.0625 | 0 |
| P2 | 0.0625 | 0.25 |
| Equal participant weight | 0.0625 | 0.125 |

Lower loss is better. Pooling all observations instead would yield a tie at 0.0625 because P1 contributes more observations. The weighting choice changes the result, and two participants cannot establish generalization. The probabilities are fixture values. An independent, participant-held-out comparison with an endpoint-appropriate metric and uncertainty is a proposed next analysis. Brier loss here is for fully observed binary outcomes and does not address censoring.

## Version 0.4 local assistant

Launch from the repository root with `python3 -B -m scripts.research_assistant --port 8000` and open [the local assistant](http://127.0.0.1:8000). The selector includes a case that abstains on a population claim. JSON inputs for the seven workflows can also run directly:

```sh
for example in examples/v0.4/*.json; do
  python3 -B -m scripts.assess "$example" || break
done
```

The examples use synthetic data. The CLI flag `--reasoning-packet` includes material for a separate reasoning step. Neither entry point executes a model. Use the report's computed limitations to assess whether evidence is sufficient for a particular claim.
