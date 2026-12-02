---
name: paired-accessibility
description: Audit paired differential chromatin accessibility. Use when reviewing longitudinal ATAC-seq counts, missing visits, repeated samples, or paired model designs.
---
# Audit paired differential accessibility

## Purpose

Can a within-patient accessibility difference be separated from batch and other design effects?

## Inputs

Expected pairs, library and batch manifest, count matrix, peak universe and requested contrast.

## Procedure

1. Reconcile expected and observed pairs and record exclusions and replicate handling. Examine condition-by-batch support and check the actual design matrix and contrast with the design check.
2. When the contrast is estimable, compare prespecified defensible models and normalizations using a common eligible cohort and peak universe where possible. Report effects and uncertainty across specifications. If checking resampling stability, bootstrap patient pairs and report fit failures.
3. If interpreting motif enrichment, use a defensible comparable background and report how region selection affects it.

## Output and limitations

Report analyzed pairs, confounding, estimability and region stability. Bootstrap cannot resolve complete confounding. Motif enrichment suggests regulatory hypotheses and requires independent evidence for binding or causality.

## Example (synthetic)
One patient lacks a relapse sample.

Expected behavior: Flag the missing expected relapse sample, specify handling of incomplete pairs, and describe the resulting analyzed population.
