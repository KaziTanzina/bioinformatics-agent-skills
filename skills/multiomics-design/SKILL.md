---
name: multiomics-design
description: Plan replicate-aware multi-omics integration. Use when aligning assays across patient visits or designing paired contrasts with missing modalities.
---
# Plan replicate-aware multi-omics integration

## Inputs
Research question, data description, sample identifiers or design summary, methods and available results. Request missing essential information rather than inventing it.

## Procedure
1. State the question and target population or experimental unit.
2. Verify the mapping across patient, visit, specimen and assay. Check replication, paired contrasts, genomic build, feature definitions and missing assays. Reproduce published results when the necessary data and methods are available. Use independent data for independent validation.
3. List plausible technical and biological explanations and evidence for each.
4. Identify one minimum discriminating analysis. If authorized and tools are available, run it and record commands and outputs; otherwise label it proposed.
5. Assess robustness, limitations and independent validation requirements.

## Output
Return question, evidence, potential failure modes, next analysis, validation status and a conservative conclusion. Distinguish executed checks from recommendations. Never invent data or infer clinical utility without validation.

## Example (synthetic)
RNA and ATAC sample identifiers differ.

Expected behavior: Require a verified mapping across patient, visit, specimen and assay before integration.
