---
name: microbiome-taxonomy-validation
description: Audit bacterial microbiome taxonomic assignments when classifiers or reference databases disagree, assignments remain unresolved, or reported species richness depends on classification.
---
# Audit microbiome taxonomic assignments

Start with the biological question, sample manifest, library metadata, classifier outputs, and reference build records. State the biological unit (such as an animal or specimen) separately from the classification unit (read, read pair, ASV, or contig).

1. **Identify the sequencing modality.** Cross-check the study methods and run metadata for library strategy, target marker and region or primers, platform, and read layout. Platform alone cannot distinguish marker-gene amplicons from shotgun metagenomics. If sources conflict or remain missing, record modality as unresolved and defer modality-dependent comparisons.
2. **Pin the reference and taxonomy.** Record the database name, release or build date, source accessions and selection rules where available, taxonomy release, and index checksum or build manifest. Record a hosted service's database and tool versions as unknown if undisclosed. A classifier version alone cannot identify its reference build.
3. **Align the comparison.** Use the same samples and eligible input units, preprocessing, and denominator. Record any classifier-specific filtering and retain missing outputs separately from explicit unclassified calls. Compare like outputs at a shared rank. Keep read counts, marker-feature counts, and model-estimated abundances separate. Compare per specimen when biological inference is intended.
4. **Evaluate supported rank.** Map taxonomy identifiers and lineages to a documented common taxonomy before comparing labels. Verify that the observed marker region or sequence evidence can discriminate taxa at the claimed rank. Inspect ties, near matches, shared markers, uneven reference coverage, and confidence rules. Roll up to a supported common ancestor when justified. Otherwise retain ambiguous, unsupported, or unclassified status and report these counts. A higher fraction classified may reflect more permissive assignment.
5. **Separate output from biological evidence.** Define whether a hit counts a query, an alignment, or a distinct label. Report hits and distinct reported labels with their denominators and criteria. A species-rank hit is a classifier output. Claims of species presence or richness require evidence of specificity, appropriate controls, and independent corroboration where feasible. Agreement across tools with shared references offers limited independent evidence.
6. **Record provenance and propose sensitivity checks.** Save input identifiers and checksums, sample mapping, processing commands or exported workflow, parameters, software and reference versions, environment, and output checksums. On fixed inputs, vary the classifier, reference build, confidence rule, or reporting rank one at a time where compatible. If tool and database are inseparable, compare the full pipelines and disclose the confounding. Report paired agreement and unresolved fractions with explicit denominators, changes in taxon calls, and effects of controls or mock communities if available. Label proposed and executed analyses separately.

## Report

Summarize modality and input comparability, database provenance, rank-specific agreement and unresolved calls, biological limits, and the minimum reproducible follow-up. State which checks ran and what evidence would support finer resolution.

## Executable comparison

Run `python3 -B -m scripts.evaluate demonstrate` from the repository root for the synthetic comparison. The `scripts.taxonomy.taxonomy` function compares already harmonized identifiers at one declared rank. Supply explicit nulls for unclassified features and omit only missing output. It does not infer taxonomy, roll up labels, or score accuracy.

## Synthetic example

Two hypothetical workflows use the same eight marker features and a common taxonomy. Three features agree at species rank, three have different species calls within the same genus, one has a genus call from each workflow, and one is unclassified by both. Species agreement is 3/8 across all features. Genus agreement is 7/8 after supported rollup. Jointly unclassified features remain in the denominator and contribute no taxonomic agreement. No ground truth is supplied.
