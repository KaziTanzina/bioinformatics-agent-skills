---
name: paired-accessibility
description: Audit paired differential chromatin accessibility. Use when reviewing longitudinal ATAC-seq counts, missing visits, repeated samples, or paired model designs.
---
# Audit paired differential accessibility

## Inputs
Research question, data description, sample identifiers or design summary, methods and available results. Request missing essential information rather than inventing it.

## Procedure
1. State the question and target population or experimental unit.
2. Use the expected patient–visit roster to define complete pairs. Verify sample IDs and count matrices, establish how repeated samples are handled, and test design estimability and condition–batch confounding. Describe how excluding incomplete pairs changes the analyzed population and assess whether missingness may be selective.
3. List plausible technical and biological explanations and evidence for each.
4. Identify one minimum discriminating analysis. If authorized and tools are available, run it and record commands and outputs; otherwise label it proposed.
5. Assess robustness, limitations and independent validation requirements.

## Output
Return question, evidence, potential failure modes, next analysis, validation status and a conservative conclusion. Distinguish executed checks from recommendations. Never invent data or infer clinical utility without validation.

## Example (synthetic)
One patient lacks a relapse sample.

Expected behavior: Flag the missing expected relapse sample, specify handling of incomplete pairs, and describe the resulting analyzed population.
