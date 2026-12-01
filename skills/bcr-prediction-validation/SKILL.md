---
name: bcr-prediction-validation
description: Evaluate antibody lineage prediction studies. Use when reviewing observed later lineage detection, participant-level splits, or whether embeddings improve on simple predictors.
---
# Audit antibody lineage prediction

## Inputs
Research question, data description, sample identifiers or design summary, methods and available results. Request missing essential information rather than inventing it.

## Procedure
1. State the question and target population or experimental unit.
2. Define later observed lineage detection as an endpoint influenced by sampling, distinct from persistence or function. For generalization to unseen participants, treat participant overlap as leakage, hold out entire participants, and fit preprocessing and tuning inside training folds. Compare a simple baseline with embeddings using average precision (AP). Report endpoint prevalence, how AP is aggregated or weighted across participants, and participant-level uncertainty.
3. List plausible technical and biological explanations and evidence for each.
4. Identify one minimum discriminating analysis. If authorized and tools are available, run it and record commands and outputs; otherwise label it proposed.
5. Assess robustness, limitations and independent validation requirements.

## Output
Return question, evidence, potential failure modes, next analysis, validation status and a conservative conclusion. Distinguish executed checks from recommendations. Never invent data or infer clinical utility without validation.

## Example (synthetic)
A participant occurs in both training and test sets.

Expected behavior: If the target is prediction for unseen participants, flag overlap as leakage and require a participant-disjoint evaluation.
