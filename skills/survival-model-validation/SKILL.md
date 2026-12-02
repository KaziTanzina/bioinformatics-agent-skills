---
name: survival-model-validation
description: Audit time-to-event prediction and its evaluation. Use when reviewing censoring, prediction horizons, patient-level validation, or feature-selection leakage.
---
# Audit survival prediction

## Purpose

Does an expression or proliferation score add predictive value beyond clinical covariates?

## Inputs

Patient IDs, prediction time, endpoint and censoring, predictors and their availability, fold assignments and held-out predictions.

## Procedure

1. Check overlap by patient and verify that feature selection, preprocessing and tuning used training folds only. Define competing events and horizons with follow-up support.
2. Compare clinical-only and clinical-plus-expression predictions on identical held-out cases. Use endpoint- and censoring-appropriate discrimination, calibration and prediction error with paired uncertainty.
3. Check proportional hazards when assumed and assess how censoring and influential patients affect the comparison.

## Output and limitations

Report added value by horizon, assumptions and unsupported horizons. Internal cross-validation cannot establish transportability or clinical utility.

## Example (synthetic)
Feature selection used all patients before cross-validation.

Expected behavior: Flag leakage; nest selection within training folds.
