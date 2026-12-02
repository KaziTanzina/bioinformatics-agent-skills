---
name: bcr-prediction-validation
description: Evaluate antibody lineage prediction studies. Use when reviewing observed later lineage detection, participant-level splits, or whether embeddings improve on simple predictors.
---
# Audit antibody lineage prediction

## Purpose

Do pretrained representations add predictive value beyond biological features for observed later lineage detection?

## Inputs

Prediction time, participant IDs, endpoint and ascertainment, feature or checkpoint provenance, training split and held-out predictions.

## Procedure

1. Check participant overlap, post-baseline leakage and whether downstream preprocessing was fit inside folds. Record frozen or tuned representations, downstream fitting and known or unknown pretraining overlap.
2. Compare baseline and augmented predictions on identical held-out participants. Declare weighting, report prevalence and use a metric appropriate to the endpoint, such as average precision for rare events. Compare paired uncertainty and robustness to influential participants.
3. Treat Bayesian sensitivity as conditional on assumptions and exploratory structural scores as a separate evidence stream.

## Output and limitations

Report incremental performance, uncertainty, ascertainment and validation status. Observed detection does not establish persistence, binding, neutralization or vaccine efficacy.

## Example (synthetic)
A participant occurs in both training and test sets.

Expected behavior: If the target is prediction for unseen participants, flag overlap as leakage and require a participant-disjoint evaluation.
