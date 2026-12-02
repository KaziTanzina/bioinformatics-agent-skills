# Proposed public biological dataset validation

**Status:** Candidate records and feasibility gates only. No dataset was downloaded or analyzed in this extension. Public catalog visibility does not by itself permit reuse of every file.

| Candidate record | Proposed application and eligibility gate |
|---|---|
| [GEO GSE183904](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE183904) | Gastric single-cell atlas. Confirm raw count and sample-to-patient keys and define eligibility for an influence analysis. Use patient contribution and leave-one-patient-out checks. Drop survival endpoints if compatible linked outcomes are unavailable. |
| [GDC TCGA-LAML](https://portal.gdc.cancer.gov/projects/TCGA-LAML) | Candidate AML expression and survival cohort. Check file access, event definition, time zero, linkage, predictor availability, and follow-up. Predefine clinical baseline, grouped folds, and horizon support. No paired multi-omics capability is inferred. |
| [Bian et al. 2013, SRA073469](https://pmc.ncbi.nlm.nih.gov/articles/PMC3724812/) | Candidate 16S data for a modern microbiome comparison. Verify consent or reuse terms where applicable, sample manifest, marker region, and current accession mapping. Compare declared rank-specific agreement on harmonized outputs. Historical linkage remains unconfirmed. |

For paired CLL ATAC and AML multi-omics, first identify openly reusable sources with documented pairing, specimen and assay mapping, and compatible visit definitions. Advance only designs with estimable contrasts and enough independent units. For survey and longitudinal biomarkers, require permissible data with usable sampling and outcome definitions before planning evaluation. Keep reference declaration tests and publication evidence audits synthetic where file permissions or source provenance are unresolved.

## Execution gate

1. Freeze public source versions and access conditions. Record source, file list, checksums, eligibility and manifest fields. Keep identifiable or controlled material out of public artifacts.
2. Preregister the estimand, unit, split, exclusions, comparator, model settings and admissible alternatives. Document failures of metadata or design before any fit.
3. Obtain independent scientific review of the dataset and task before use. Freeze the validation artifacts and audit labels separately from development inputs.
4. On identical authorized inputs compare prespecified agents and deterministic checks. Log executed commands, model and tool versions, failures and denominators. Separate consistency findings from scientific interpretation.
5. Generalization requires a separately selected cohort or equivalent independent evidence with compatible endpoints. Report cohort differences, support restrictions and null results. A modern candidate analysis is separate from historical reproduction.
