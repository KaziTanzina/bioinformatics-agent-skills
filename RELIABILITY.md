# Scientific reliability framework

State the question, unit of inference, comparator, and timing. Trace the inputs and design before computing a result. Report the smallest check that addresses the question, its denominator and limitations, and the evidence still needed. Distinguish executed checks from proposed validation.

## Deterministic tools

Run from the repository root:

```sh
python3 -B -m scripts.reliability examples/reliability-synthetic.json
python3 -B scripts/audit.py examples/synthetic.json
```

The first command accepts a nonempty JSON object keyed by check name. Supply only the checks relevant to the available evidence. Each check takes the corresponding argument object shown in the fixture. Invalid input gives exit 1. A valid audit that finds a discrepancy exits 0. IDs match literally.

| Check | Inputs and computed evidence | Limits |
|---|---|---|
| `design` | Nonempty rectangular matrix and a coefficient contrast in the same column order. Rational integers, finite decimal values, and rational strings are accepted. Reports rank, residual dimension, and whether appending the contrast increases rank. | Intended for small coded designs. Exact rank can treat near-collinear decimal columns as independent. Residual dimension is algebraic and does not establish inferential degrees of freedom, usable events, pairing, or adequate precision. |
| `alignment` | Expected patient–visit–specimen–assay tuples and observed tuples with unique library IDs. Reports missing and unexpected tuples and bundles multiple libraries on one tuple. | Depends on the completeness and correctness of the expected manifest. Cannot infer visits, establish specimen identity, or determine whether libraries are technical replicates. |
| `contributions` | Unique patient IDs and integer eligible/selected counts for a fixed state and cohort. Reports share of selected cells and fraction within each patient. Zero denominators yield null. | Counts do not estimate population prevalence or establish statistical influence. A fitted leave-one-patient-out analysis is separate. |
| `taxonomy` | Unique eligible query IDs and two call maps harmonized externally to a shared rank and taxonomy. Missing keys are absent output. Null values are explicit unclassified calls. Reports agreement across all eligible queries and mutually exclusive counts. | Cannot harmonize taxa, verify rank or classifier accuracy, validate reference coverage, or establish species presence. |
| `reference` | Expected string-valued assembly fingerprints and artifact declarations. Reports missing and unequal fields. | Compares declarations only. Does not read underlying sequences, recompute hashes, validate VCF/BCF normalization or coordinates, or establish biological correctness. |
| `baseline` | Records keyed by participant and observation, with binary outcome and paired baseline and candidate probabilities. Reports mean Brier loss within each participant and averages those means equally across participants. | Requires fully observed binary outcomes. Cannot detect training leakage, establish censoring-aware performance, assess calibration separately, or estimate uncertainty. |
| Existing `audit` | Exact participant intersections, case/whitespace-normalized DNA grouping, and incomplete required condition labels. | Cannot resolve aliases, determine specimen provenance, or detect missing patients absent from the sample table. Distinguish identical strings from biological identity. |

The synthetic fixture contains complete confounding, a specimen mismatch, repeated libraries, concentrated patient contribution, uncertain taxon calls, and a reference mismatch. It contains no historical data or biological validation.

## Existing sequence and participant audit input

Pass one path to a UTF-8 JSON file containing an object. The four required arrays may be empty. Extra fields are ignored. IDs and condition labels must be nonblank strings.

| Field | Required | Contents |
|---|---|---|
| `sequences` | Yes | Objects with a unique, nonblank `id` and a nonempty DNA `sequence`. |
| `train_participants` | Yes | Participant ID strings from training. |
| `test_participants` | Yes | Participant ID strings from testing. |
| `samples` | Yes | Objects with `patient` and `condition` strings. |
| `required_conditions` | No | A nonempty array of required labels. Defaults to `diagnosis` and `relapse`. |

### Output and limits

- `identical_sequence_groups` groups record IDs by exact sequence string after removing whitespace and uppercasing. Accepted DNA codes are `ACGTRYSWKMBDHVN`, in either case. Ambiguity codes compare literally. These groups do not establish biological sequence identity or specimen provenance.
- `participant_overlap` is the set intersection of exact training and test IDs. Case and surrounding whitespace are significant in IDs and condition labels. Repeated participant IDs collapse to one entry. Aliases and mismatched IDs require a separate identity check.
- `incomplete_pairs` lists required condition labels missing for each patient represented in `samples`. Repeated labels collapse to one observation for this check, and additional labels are allowed. The utility cannot detect patients absent from the sample table, establish one-to-one pairing, verify visit order or specimen linkage, or determine why a sample is missing.
- Exit **0** means the audit ran and wrote JSON to stdout, even when it found issues. Exit **1** indicates an unreadable file, invalid JSON, or schema error, with a diagnostic on stderr. Exit **2** indicates incorrect CLI usage. `--help` exits with **0**.

## Version 0.4 assistant inputs

Use the v0.4 [demonstrations](DEMONSTRATIONS.md#version-04-local-assistant) to load exact schemas. The CLI accepts JSON files with a question, structured claim and workflow data. The browser accepts JSON pasted into the data field. It accepts UTF-8 CSV or TSV uploads for single-cell, paired design and biological baseline checks, with workflow-specific column validation. The other four workflows use nested JSON. The upload hint displays the supported columns for table inputs.

The browser runs on loopback and accepts requests up to 1 MB. It displays a chart where the computed evidence supports one and offers downloadable plain-text and JSON reports. It is intended for local use. The free-text claim and optional reasoning packet should be reviewed before sharing with any external model. Survival prediction comparisons are limited to the implemented fixed-horizon evidence contract and do not replace censoring-aware evaluation.
