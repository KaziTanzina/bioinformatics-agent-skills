---
name: survival-model-validation
description: Audit time-to-event prediction and its evaluation. Use when reviewing censoring, prediction horizons, patient-level validation, or feature-selection leakage.
---
# Audit survival prediction

## Inputs
Research question, data description, sample identifiers or design summary, methods and available results. Request missing essential information rather than inventing it.

## Procedure
1. State the question and target population or experimental unit.
2. Specify time origin, event coding, censoring, and prediction horizons. Use patient-level splits and perform feature selection and tuning within training data. Evaluate calibration and discrimination with censoring-aware measures and report assumptions and uncertainty. Check proportional hazards for models that assume it.
3. List plausible technical and biological explanations and evidence for each.
4. Identify one minimum discriminating analysis. If authorized and tools are available, run it and record commands and outputs; otherwise label it proposed.
5. Assess robustness, limitations and independent validation requirements.

## Output
Return question, evidence, potential failure modes, next analysis, validation status and a conservative conclusion. Distinguish executed checks from recommendations. Never invent data or infer clinical utility without validation.

## Example (synthetic)
Feature selection used all patients before cross-validation.

Expected behavior: Flag leakage; nest selection within training folds.
