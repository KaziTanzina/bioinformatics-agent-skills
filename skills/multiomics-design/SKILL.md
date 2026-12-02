---
name: multiomics-design
description: Plan replicate-aware multi-omics integration. Use when aligning assays across patient visits or designing paired contrasts with missing modalities.
---
# Plan replicate-aware multi-omics integration

## Purpose

Which diagnosis–relapse changes can be compared within patients and across assays?

## Inputs

Expected specimen–assay manifest, unique library IDs, replicate relationships, assay QC and reference and feature definitions.

## Procedure

1. Reconcile patient, visit, specimen and assay using alignment. Separate missing visits, assays and library failures. Distinguish technical replication from biological sampling.
2. Define whether each analysis requires the same specimen or the same visit. Check paired contrast estimability and describe how complete-case exclusions change the cohort.
3. Compare assay-specific effects before attributing concordance or discordance to shared biology. Check timing, coverage and processing before proposing cross-cohort validation.

## Output and limitations

Report matched and unmatched units, replicate handling, and supported assay comparisons. Unverified mappings and selective missingness limit interpretation. External validation remains proposed until executed.

## Example (synthetic)
RNA and ATAC sample identifiers differ.

Expected behavior: Require a verified mapping across patient, visit, specimen and assay before integration.
