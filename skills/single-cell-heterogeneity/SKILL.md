---
name: single-cell-heterogeneity
description: Assess patient-level evidence in single-cell studies. Use when a cluster, cell state, or expression contrast may be driven by a few donors or by batch.
---
# Assess patient-level single-cell evidence

## Inputs
Research question, data description, sample identifiers or design summary, methods and available results. Request missing essential information rather than inventing it.

## Procedure
1. State the question and target population or experimental unit.
2. Review malignant-cell annotation, batch and donor composition. Report each donor's share of cluster cells and the cluster fraction among each donor's eligible cells, with denominators. For pseudobulk inference, verify independent donor replication and design estimability for the contrast. If replication is inadequate, limit conclusions to descriptive evidence.
3. List plausible technical and biological explanations and evidence for each.
4. Identify one minimum discriminating analysis. If authorized and tools are available, run it and record commands and outputs; otherwise label it proposed.
5. Assess robustness, limitations and independent validation requirements.

## Output
Return question, evidence, potential failure modes, next analysis, validation status and a conservative conclusion. Distinguish executed checks from recommendations. Never invent data or infer clinical utility without validation.

## Example (synthetic)
A cluster is dominated by two donors.

Expected behavior: Report donor concentration with explicit denominators and assess whether donor-level inference is supported.
