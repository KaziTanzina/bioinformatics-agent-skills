---
name: single-cell-heterogeneity
description: Assess patient-level evidence in single-cell studies. Use when a cluster, cell state, or expression contrast may be driven by a few donors or by batch.
---
# Assess patient-level single-cell evidence

## Purpose

Is a malignant epithelial state or associated program supported across patients?

## Inputs

Patient, specimen, batch, QC and state labels, raw counts for pseudobulk, and linked patient outcomes for survival claims.

## Procedure

1. Report both each patient’s share of state cells and the fraction of their eligible cells in the state. Use the contributions check when counts are available. Consider unequal cell yield, recovery, annotation and genuine enrichment.
2. Compare pre- and post-Harmony structure when integration could drive the observation. Review SingleR reference fit, marker agreement and RNA-inferred CNV separately.
3. If claiming differential expression, aggregate raw counts by patient and eligible state and check independent replication. Refit the same estimable contrast leaving out each patient. Evaluate survival programs with patient-level outcomes and independent validation.

## Output and limitations

Report both denominators, patient-level effect and uncertainty, and unsupported or unestimable contrasts. Cell concentration alone cannot establish influence or population prevalence. RNA-inferred CNV is indirect.

## Example (synthetic)
A cluster is dominated by two donors.

Expected behavior: Report donor concentration with explicit denominators and assess whether donor-level inference is supported.
