# Agentic AI for Scientific Reliability in Computational Biology

**Kazi Tanzina Begum · Research portfolio · Version 0.2.0**

This initial research prototype investigates whether specialized instructions and executable checks help AI agents assess scientific evidence in computational biology. Its skills guide agents to check experimental units, study design, data provenance, statistical assumptions, and the limits of scientific claims. The proposed evaluation is designed to measure detection of genuine errors and false alarms on valid analyses.

## What Version 0.2.0 contains

- **Eleven scientific skill prototypes** and **22 passing Python software tests** on Python 3.9.6. [Test results](TEST-RESULTS.md)
- **Eleven synthetic walkthroughs**, including **seven verified computations**. These scripted examples document expected reasoning and deterministic checks. [Walkthroughs](evaluation/development/demonstrations.json)
- **One manually instructed synthetic agent demonstration**, conducted before the revisions. The other ten skills have no documented agent execution. [Historical demonstration](results/research-reliability-demo-01.md)
- **110 AI-generated draft evaluation cases**, plus **six additional draft pilot cases** that yield **24 planned tasks**. The four-arm infrastructure supports a baseline, general scientific instructions, specialized instructions, and specialized instructions with executable tools. The public package contains development examples and methodology. The unreviewed draft pools and reviewer materials are kept separately. [Evaluation methodology](evaluation/README.md)

**Validation status.** Automatic skill discovery, comparative agent performance, independent benchmark review, and validation on real biological datasets remain unverified. The software tests and synthetic walkthroughs establish deterministic behavior on the tested inputs. No comparative performance improvement has been demonstrated.

**AI assistance.** The initial skill templates, code, walkthroughs, and evaluation drafts were developed with AI assistance, drawing on the author's research experience. The author directed the original local checks and manually instructed agent demonstration through the coding assistant. The draft evaluation cases require independent human scientific review.

## Selected research

| Status | Research |
|---|---|
| Published | Collaborative cross-sectional study of generative AI adoption at one institution. [BMC Medical Education](https://link.springer.com/article/10.1186/s12909-026-09291-8) |
| Preprint | Observed CDRH2 lineage-state transitions after HIV-1 germline-targeting vaccination. Previously corroborated in the bioRxiv listing. |
| Independent research | Dengue DENV-3 sequence provenance and sensitivity to duplicate-record handling. Primary-source confirmation of the preprint citation remains pending. |
| MS thesis | GenAI survey analysis, hybrid viral-load epidemiology, and computational ovarian cancer biomarker modeling at Rutgers–Camden. [Author-uploaded thesis](https://www.researchgate.net/publication/406993572_Data-Driven_Modeling_in_Healthcare_From_Generative_AI_in_Healthcare_Education_to_Epidemiological_and_Ovarian_Cancer_Biomarker_Modeling) |
| Self-reported internship experience | Experience with computational analysis and reproducible bioinformatics workflows. |
| Earlier and ongoing work | Earlier comparative genomics and microbiome work, and ongoing AML multi-omics study design. |

See the [research evidence and scope](RESEARCH.md) for sources and verification status.

## Skills

Each directory contains a `SKILL.md` in the [Agent Skills](https://agentskills.io/specification) format.
- [Audit research claims and experimental units](skills/research-reliability/SKILL.md)
- [Audit sequence metadata and duplicate records](skills/sequence-provenance/SKILL.md)
- [Audit antibody lineage prediction](skills/bcr-prediction-validation/SKILL.md)
- [Assess patient-level single-cell evidence](skills/single-cell-heterogeneity/SKILL.md)
- [Audit paired differential accessibility](skills/paired-accessibility/SKILL.md)
- [Audit survival prediction](skills/survival-model-validation/SKILL.md)
- [Review mechanistic biomarker models](skills/biomarker-model-audit/SKILL.md)
- [Review viral-load epidemiology simulations](skills/epidemiology-model-audit/SKILL.md)
- [Review cross-sectional healthcare survey evidence](skills/survey-analysis-audit/SKILL.md)
- [Plan replicate-aware multi-omics integration](skills/multiomics-design/SKILL.md)
- [Review computational workflow provenance](skills/workflow-reproducibility/SKILL.md)

## Manual skill use

Choose the relevant skill from the list and explicitly ask an agent to read its `SKILL.md`. Supply the research question, the experimental unit or design summary, and the available evidence. The saved demonstration also names the synthetic fixture and explicitly directs the agent to run the audit command. Automatic installation, activation, and tool discovery have no documented validation. [Saved demonstration](results/research-reliability-demo-01.md)

## Run deterministic checks

From the repository root, use Python 3.9 or later. The utility and tests use only the standard library. See the [test results](TEST-RESULTS.md) for the tested interpreter.

```sh
python3 -B -m unittest discover -s tests -v
python3 -B scripts/audit.py examples/synthetic.json
```

### Input schema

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

The [MIT license](LICENSE) applies to original materials the author has the right to distribute. See the [release checklist](RELEASE-CHECKLIST.md) for publication status.

## Public research links

See [research evidence and scope](RESEARCH.md) for the publisher, thesis, and public research profile links.
