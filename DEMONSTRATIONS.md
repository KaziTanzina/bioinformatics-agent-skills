# Synthetic computational demonstrations

These three examples use invented data. From the repository root, run them together with Python 3.9 or later:

```sh
python3 -B -m scripts.reliability examples/question-driven-synthetic.json
```

## Single-cell heterogeneity

**Scientific question.** Does the patient contributing the most cells to an annotated state also have the highest fraction of eligible cells in that state?

**Available evidence.** Three patients have eligible and state-cell counts for the same annotation. P1 contributes 80 state cells out of 200 eligible cells.

**Computational result.** P1 contributes 80 of the 100 state cells, but each patient has a within-patient fraction of 40%. Excluding P1 leaves 20 state cells among 50 eligible cells, still 40%.

**Biological interpretation.** In this fixture, the concentration of state cells reflects unequal numbers of eligible cells. In observed data, biology, cell recovery, quality control, and annotation could all affect the counts.

**Limitation.** Three descriptive patient summaries cannot establish population prevalence, survival associations, or influence on a fitted contrast.

## Paired accessibility

**Scientific question.** Can a matched design distinguish changes between visits from processing batch effects?

**Available evidence.** Two patients each have baseline and follow-up records. The design includes an intercept, patient indicator, follow-up indicator, and batch B indicator. Both patients switch to batch B at follow-up.

**Computational result.** The matrix has rank 3 of 4. Follow-up and batch B are identical columns, so the visit contrast is unestimable with both in the model.

**Biological interpretation.** A paired pattern could reflect biology, processing, or both. A model that omits batch would mix those effects.

**Limitation.** Resampling the confounded pairs cannot identify a visit effect. A crossed-batch toy design in the unit tests makes the contrast estimable but leaves zero residual degrees of freedom. An informative analysis needs batch overlap and independent replication.

## Biological baseline comparison

**Scientific question.** Do additional predictors improve on a biological-feature baseline when each participant receives equal weight?

**Available evidence.** Two participants have supplied binary outcomes and paired probabilities from hypothetical baseline and augmented predictors. P1 contributes three observations and P2 contributes one.

**Computational result.** The code averages squared probability errors within participants and then gives each participant equal weight. Lower Brier loss is better.

| Scoring unit | Baseline Brier loss | Augmented Brier loss |
|---|---:|---:|
| P1 | 0.0625 | 0 |
| P2 | 0.0625 | 0.25 |
| Equal participant weight | 0.0625 | 0.125 |

**Biological interpretation.** The augmented predictor improves the score for P1 and worsens it for P2. Pooling observations would give both predictors a loss of 0.0625 because P1 has more observations. The weighting choice changes the conclusion.

**Limitation.** The fixture probabilities and two participants cannot establish generalization. A real comparison needs a participant-held-out design, an appropriate metric, and uncertainty estimates. This Brier comparison assumes fully observed binary outcomes. Censored outcomes require a separate approach.

## Run the assistant examples

The [browser assistant](README.md#research-assistant) includes synthetic examples for all seven workflows and a case that abstains on a population claim. Run the same seven workflow types on the [synthetic CLI fixtures](examples/v0.4/):

```sh
for example in examples/v0.4/*.json; do
  python3 -B -m scripts.assess "$example" || break
done
```

The optional `--reasoning-packet` flag prepares material for a separate reasoning step. Both entry points run the deterministic checks locally without executing a model.

For a separate example of skill discovery and tool execution on synthetic data, see the [native Codex demonstration](results/native-codex-demonstration.md).
