---
name: sequence-provenance
description: Audit exact sequence matches and record provenance. Use when identical strings appear across accessions or specimen IDs, or a deduplication policy could affect findings.
---
# Audit sequence metadata and duplicate records

## Purpose

Does exact string identity support a record-handling decision and materially change the descriptive result?

## Inputs

Versioned record IDs, normalization rules, provenance and specimen or submission metadata.

## Procedure

1. Group normalized strings on authorized nonsensitive inputs when useful. Keep ambiguity codes unresolved and distinguish record, specimen and study identities.
2. Reconcile accession and sample documentation to distinguish repeat submissions, independent specimens and unresolved cases.
3. Compare justified inclusion rules and report changes in eligible denominators and descriptive summaries.

## Output and limitations

Report exact matches, provenance evidence, inclusion decisions and sensitivity. String equality alone cannot establish technical duplication, biological identity or phenotype.

## Example (synthetic)
Identical synthetic sequences have different specimen IDs.

Expected behavior: Flag identical normalized strings and review specimen and submission provenance before deciding whether to remove any records.
