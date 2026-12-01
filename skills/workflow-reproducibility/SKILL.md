---
name: workflow-reproducibility
description: Review computational workflow provenance. Use when rerunning an analysis or resolving missing reference versions, software environments, parameters or inputs.
---
# Review computational workflow provenance

## Inputs
Research question, data description, sample identifiers or design summary, methods and available results. Request missing essential information rather than inventing it.

## Procedure
1. State the question and target population or experimental unit.
2. Record input checksums, reference versions, parameters, software environments, commands and outputs. Look for missing provenance in authorized workflow records and explain which conclusions remain unverifiable if recovery fails. Keep credentials and restricted data out of reports.
3. List plausible technical and biological explanations and evidence for each.
4. Identify one minimum discriminating analysis. If authorized and tools are available, run it and record commands and outputs; otherwise label it proposed.
5. Assess robustness, limitations and independent validation requirements.

## Output
Return question, evidence, potential failure modes, next analysis, validation status and a conservative conclusion. Distinguish executed checks from recommendations. Never invent data or infer clinical utility without validation.

## Example (synthetic)
Reference genome version is missing.

Expected behavior: Flag the missing build as a provenance gap and check available workflow records before concluding that verification is blocked.
