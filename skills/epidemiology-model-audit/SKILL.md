---
name: epidemiology-model-audit
description: Review viral-load epidemiology simulations. Use when assessing models that link within-host dynamics to transmission or compare simulated intervention scenarios.
---
# Review viral-load epidemiology simulations

## Inputs
Research question, data description, sample identifiers or design summary, methods and available results. Request missing essential information rather than inventing it.

## Procedure
1. State the question and target population or experimental unit.
2. Specify state transitions, units, stochastic assumptions and age structure. Identify calibration data and reserve independent or held-out observations for validation where available. Propagate parameter and stochastic uncertainty, and describe scenario results as conditional on model assumptions.
3. List plausible technical and biological explanations and evidence for each.
4. Identify one minimum discriminating analysis. If authorized and tools are available, run it and record commands and outputs; otherwise label it proposed.
5. Assess robustness, limitations and independent validation requirements.

## Output
Return question, evidence, potential failure modes, next analysis, validation status and a conservative conclusion. Distinguish executed checks from recommendations. Never invent data or infer clinical utility without validation.

## Example (synthetic)
A simulated intervention reduces infections.

Expected behavior: Describe conditional model result, not observed intervention efficacy.
