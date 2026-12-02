---
name: workflow-reproducibility
description: Review computational workflow provenance. Use when rerunning an analysis or resolving missing reference versions, software environments, parameters or inputs.
---
# Review computational workflow provenance

## Purpose

Can a computational result be traced to comparable inputs and verified controls?

## Inputs

Commands or workflow logs, artifacts, build and coordinate declarations, checksums, software versions, normalization provenance and control evidence.

## Procedure

1. Compare claimed and recorded versions and inputs. Use the reference check for conflicting or missing metadata. Recompute checksums only when the authorized artifacts are available.
2. Check that coordinate conventions and variant representation are documented. Review supplied positive and negative control evidence against the intended workflow.
3. Prioritize the smallest reproducibility check that would change the interpretation and record the commands and evidence used.

## Output and limitations

Report verified artifacts, gaps and the scope of controls. Metadata matches alone do not verify coordinates, normalization or biological accuracy. Predicted sites require independent experimental evidence for editing claims.

## Example (synthetic)
Reference genome version is missing.

Expected behavior: Flag the missing build as a provenance gap and check available workflow records before concluding that verification is blocked.
