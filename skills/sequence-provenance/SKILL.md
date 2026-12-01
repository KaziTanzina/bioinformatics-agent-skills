---
name: sequence-provenance
description: Audit exact sequence matches and record provenance. Use when identical strings appear across accessions or specimen IDs, or a deduplication policy could affect findings.
---
# Audit sequence metadata and duplicate records

## Inputs
Research question, data description, sample identifiers or design summary, methods and available results. Request missing essential information rather than inventing it.

## Procedure
1. State the question and target population or experimental unit.
2. Document sequence normalization and group exact normalized strings. Matching ambiguous codes leave underlying bases unresolved. Use specimen and submission metadata to distinguish independent samples from duplicate submissions, and compare justified record-inclusion policies.
3. List plausible technical and biological explanations and evidence for each.
4. Identify one minimum discriminating analysis. If authorized and tools are available, run it and record commands and outputs; otherwise label it proposed.
5. Assess robustness, limitations and independent validation requirements.

## Output
Return question, evidence, potential failure modes, next analysis, validation status and a conservative conclusion. Distinguish executed checks from recommendations. Never invent data or infer clinical utility without validation.

## Example (synthetic)
Identical synthetic sequences have different specimen IDs.

Expected behavior: Flag identical normalized strings and review specimen and submission provenance before deciding whether to remove any records.
