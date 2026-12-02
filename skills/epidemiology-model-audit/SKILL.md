---
name: epidemiology-model-audit
description: Review viral-load epidemiology simulations. Use when assessing models that link within-host dynamics to transmission or compare simulated intervention scenarios.
---
# Review viral-load epidemiology simulations

## Purpose

Which simulation conclusions depend on calibration, model structure or uncertain inputs?

## Inputs

Model equations or transitions, parameter provenance, age structure, immune heterogeneity, calibration targets and independent observations if available.

## Procedure

1. Distinguish measured, fitted and assumed inputs. Reconcile observation units and timing with the outputs used for calibration.
2. Check numerical or stochastic repeatability as appropriate, then vary the assumptions most relevant to the conclusion. Use independent or held-out observations where available.
3. Describe which results are stable and which depend on the assumed dynamics or population structure.

## Output and limitations

Report conditional outputs, assumptions driving them, and whether validation used independent observations. Agent-based simulation describes modeled entities. It cannot establish observed intervention effects.

## Example (synthetic)
A simulated intervention reduces infections.

Expected behavior: Describe conditional model result, not observed intervention efficacy.
