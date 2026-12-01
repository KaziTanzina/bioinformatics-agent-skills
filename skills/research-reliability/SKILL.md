---
name: research-reliability
description: Audit the evidentiary basis of biomedical claims. Use when the experimental unit is unclear, subsamples may be treated as independent, or proposed explanations need a discriminating check.
---
# Audit research claims and experimental units

## Inputs
Research question, data description, sample identifiers or design summary, methods and available results. Request missing essential information rather than inventing it.

## Procedure
1. State the question and target population or experimental unit.
2. Identify the independent experimental units, distinguish observations from explanations, and choose a check that discriminates between plausible alternatives. For leave-one-donor-out sensitivity, establish adequate independent replication first and report folds where the contrast is unestimable.
3. List plausible technical and biological explanations and evidence for each.
4. Identify one minimum discriminating analysis. If authorized and tools are available, run it and record commands and outputs; otherwise label it proposed.
5. Assess robustness, limitations and independent validation requirements.

## Output
Return question, evidence, potential failure modes, next analysis, validation status and a conservative conclusion. Distinguish executed checks from recommendations. Never invent data or infer clinical utility without validation.

## Example (synthetic)
A cell-level association is driven by one donor.

Expected behavior: Use the donor as the unit of inference. Assess leave-one-donor-out sensitivity when replication permits and report any unestimable contrasts.
