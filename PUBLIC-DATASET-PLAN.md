# Public dataset audits

The completed work checks catalogue coverage and sample linkage. Biological analyses and independent validation remain proposed.

## Completed metadata audits

| Source | Computed result | Interpretation limit |
|---|---|---|
| [GSE194122](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE194122) | The transcribed [public catalogue](results/real-data/GSE194122/geo-multiome-catalog.tsv) contains 26 assay records, 10 donor labels, and 13 donor–site keys with both ATAC and GEX. [Saved result](results/real-data/GSE194122/analysis.json) | Donor–site is a catalogue key. Matching labels do not verify shared specimens or cell-level links. The saved run uses a pinned transcription. Official Family SOFT replay was blocked by DNS in that run. |
| [GSE183904](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE183904) | The [aggregate output](results/real-data/GSE183904/analysis.json) records 40 sample entries linked to 29 manuscript patient codes, with 26 primary tumor records. The [original study](https://pmc.ncbi.nlm.nih.gov/articles/PMC9394383/) reports 48 samples from 31 patients for its broader study. | The aggregate counts apply to the mapped catalogue records. Original EpiInt1 cell labels and barcode linkage were unverified, so the assistant abstained from cell-level computation. Patient-level crosswalks and expression matrices are excluded. |

### Reproduce the metadata checks

Replay the included GSE194122 catalogue with `python3 -B -m scripts.audit_geo_multiome results/real-data/GSE194122/geo-multiome-catalog.tsv`.

The source tables for the gastric audit are described in the [GEO record](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE183904) and [original study](https://pmc.ncbi.nlm.nih.gov/articles/PMC9394383/). Replay of the gastric aggregate requires rebuilding an authorized sample map with accession, sample_file, patient and tissue fields. The included gastric audit utility accepts that map as its positional argument. The release includes the gastric aggregate and its abstention. The audit reached the sample level. Cell-state fractions, expression effects, and model performance were outside the completed work. Public catalogue visibility does not establish permission to redistribute every file.

## Proposed biological analyses

| Candidate record | Proposed application and eligibility gate |
|---|---|
| [GEO GSE183904](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE183904) | Gastric single-cell atlas. Confirm raw count and sample-to-patient keys and define eligibility for an influence analysis. Use patient contribution and leave-one-patient-out checks. Drop survival endpoints if compatible linked outcomes are unavailable. |
| [GDC TCGA-LAML](https://portal.gdc.cancer.gov/projects/TCGA-LAML) | Candidate AML expression and survival cohort. Check file access, event definition, time zero, linkage, predictor availability, and follow-up. Predefine clinical baseline, grouped folds, and horizon support. No paired multi-omics capability is inferred. |
| [Bian et al. 2013, SRA073469](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0070103) | Candidate 16S data for a modern microbiome comparison. Verify consent or reuse terms where applicable, sample manifest, marker region, and current accession mapping. Compare declared rank-specific agreement on harmonized outputs. Historical linkage remains unconfirmed. |

For paired CLL ATAC and AML multi-omics, first identify openly reusable sources with documented pairing, specimen and assay mapping, and compatible visit definitions. Advance only designs with estimable contrasts and enough independent units. For survey and longitudinal biomarkers, require permissible data with usable sampling and outcome definitions before planning evaluation. Keep reference declaration tests and publication evidence audits synthetic where file permissions or source provenance are unresolved.

## Before running a validation study

1. Freeze public source versions and access conditions. Record source, file list, checksums, eligibility and manifest fields. Keep identifiable or controlled material out of public artifacts.
2. Preregister the estimand, unit, split, exclusions, comparator, model settings and admissible alternatives. Document failures of metadata or design before any fit.
3. Obtain independent scientific review of the dataset and task before use. Freeze the validation artifacts and audit labels separately from development inputs.
4. On identical authorized inputs compare prespecified agents and deterministic checks. Log executed commands, model and tool versions, failures and denominators. Separate consistency findings from scientific interpretation.
5. Generalization requires a separately selected cohort or equivalent independent evidence with compatible endpoints. Report cohort differences, support restrictions and null results. A modern candidate analysis is separate from historical reproduction.
