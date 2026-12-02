---
name: biomarker-model-audit
description: Review mechanistic biomarker models. Use when interpreting biomarker trajectories, nondetects, fitted ODE parameters, or clinical relevance of simulation results.
---
# Review mechanistic biomarker models

## Purpose

Do additional biomarker measurements improve parameter identification or prediction?

## Inputs

Observation and treatment times, CA-125 and ctDNA measures, detection limits, ODE and observation models, priors and patient trajectories.

## Procedure

1. Compare trajectory fit and parameter uncertainty with and without the additional measurement. Allow assay-specific noise and nondetect handling and distinguish a kinetic summary such as KELIM from a biological parameter.
2. If alternatives fit similarly, check optimization and assess practical identifiability under the actual observation schedule before drawing structural conclusions.
3. When prediction is the goal, compare held-out patient prediction error and interval coverage on the same schedule, with sensitivity to plausible priors and noise models.

## Output and limitations

Report changes in identifiability and predictive uncertainty separately. Synthetic recovery does not establish clinical validity.

## Example (synthetic)
Two parameter sets fit synthetic trajectories equally well.

Expected behavior: Flag possible practical identifiability or optimization issues. Establish structural nonidentifiability separately and avoid clinical performance claims.
