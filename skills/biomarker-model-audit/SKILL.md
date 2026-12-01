---
name: biomarker-model-audit
description: Review mechanistic biomarker models. Use when interpreting biomarker trajectories, nondetects, fitted ODE parameters, or clinical relevance of simulation results.
---
# Review mechanistic biomarker models

## Inputs
Research question, data description, sample identifiers or design summary, methods and available results. Request missing essential information rather than inventing it.

## Procedure
1. State the question and target population or experimental unit.
2. Specify units, ODE states, observation model, nondetect handling and prior sensitivity. Comparable fits can reflect practical identifiability problems, weak data or optimizer ambiguity. Check optimization and use an appropriate identifiability analysis before drawing structural conclusions. Report synthetic and clinical validation separately.
3. List plausible technical and biological explanations and evidence for each.
4. Identify one minimum discriminating analysis. If authorized and tools are available, run it and record commands and outputs; otherwise label it proposed.
5. Assess robustness, limitations and independent validation requirements.

## Output
Return question, evidence, potential failure modes, next analysis, validation status and a conservative conclusion. Distinguish executed checks from recommendations. Never invent data or infer clinical utility without validation.

## Example (synthetic)
Two parameter sets fit synthetic trajectories equally well.

Expected behavior: Flag possible practical identifiability or optimization issues. Establish structural nonidentifiability separately and avoid clinical performance claims.
