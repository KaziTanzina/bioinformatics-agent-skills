# Academic Research Portfolio

Kazi Tanzina Begum · Computational biology and scientific reliability

## Research Overview

In my computational biology work, I often found it easier to get a result than to decide what it meant. The same number can support different conclusions depending on how samples were collected, what counts as an independent observation, and which comparisons the design allows. I built this project to make those checks easier to run and explain.

[Research experience](RESEARCH.md) · [Publications](#publications) · [Try the assistant](#research-assistant) · [See the evidence](#validation-and-reproducibility)

## Research Questions

- Can biological context, statistical guidance, and reproducible computation help AI agents judge which conclusions the evidence supports?
- Can an agent recognize when the same numerical result supports a different interpretation because the study design changed?
- When does a more complex predictor add value beyond a simpler biological baseline?

## Research Portfolio

My work spans cancer genomics, epigenomics, multi-omics, immunology, viral genomics, mathematical modeling, microbiome analysis, and healthcare AI. These projects inform the portfolio's questions about experimental design, data provenance, and interpretation. [Research experience and sources](RESEARCH.md)

## Computational Methods

The executable checks use supplied evidence to compute a result and report its scope. The workflow determines which structured claims the software can assess.

| Workflow | What it checks | Input |
|---|---|---|
| Single-cell heterogeneity | Each patient's share of state cells and fraction among eligible cells | JSON, CSV, TSV |
| Paired design | Whether a specified contrast is estimable | JSON, CSV, TSV |
| Biological baseline comparison | Participant-weighted Brier loss for paired predictions | JSON, CSV, TSV |
| Multi-omics alignment | Expected and observed specimen and assay records | JSON |
| Sequence provenance | Exact sequence groups and sensitivity to declared record exclusions | JSON |
| Microbiome taxonomy | Agreement and unresolved calls at a supplied taxonomic rank | JSON |
| Survival prediction | Fixed-horizon comparison eligibility and loss where supported | JSON |

See the [methods and input reference](RELIABILITY.md) for the data each check requires and its interpretation limits.

## Scientific Skills

The [twelve scientific skills](skills/) are reusable instructions for framing questions, assessing study design, selecting checks, and reporting limitations. They cover topics such as participant-held-out validation, paired contrasts, taxonomy agreement, and workflow provenance. The seven executable workflows implement specific checks alongside this broader guidance.

## Research Assistant

Use Python 3.9 or later. From the repository root, run:

```sh
python3 -B -m scripts.research_assistant --port 8000
```

Open [the local assistant](http://127.0.0.1:8000) and choose a synthetic example, or supply a question, a supported structured claim, and data. The assistant selects a workflow by rules, shows results in tables or charts where applicable, and exports text and JSON reports. The verdict applies to the structured claim. Free-text wording provides context. An optional packet can be used in a separate reasoning step. The assistant makes no model calls.

```mermaid
flowchart TD
    I["Research question, structured claim, and data"] --> E["Browser form or JSON CLI"]
    E --> R["Match workflow rules to the question"]
    R -->|"One match and data supplied"| C["Run the selected deterministic check"]
    R -->|"No unique match or missing data"| A["Abstain with a reason"]
    C --> V["Assess the structured claim and report limitations"]
    C -->|"Evidence cannot assess this claim"| A
    V --> O["Browser report or CLI JSON"]
    A --> O
```

A check can also abstain after computation when the supplied evidence cannot assess the structured claim. The optional reasoning packet is prepared for manual use with an external model.

## Scientific Demonstrations

The [synthetic demonstrations](DEMONSTRATIONS.md) show how to interpret patient-level cell counts, detect a visit effect confounded with processing batch, and compare predictions with equal participant weights. Each example states its scientific question, evidence, computation, interpretation, and limits.

Try the paired-design example from the repository root:

```sh
python3 -B -m scripts.assess examples/v0.4/paired.json
```

In this synthetic design, both patients change processing batch at follow-up. The visit and batch columns are identical. The computed matrix rank is **3 of 4**, and the visit contrast is **unestimable** after adjusting for patient and batch. Pairing alone cannot separate a visit effect from batch under these conditions. The check does not estimate a biological effect. See the [worked interpretation](DEMONSTRATIONS.md#paired-accessibility).

## Validation and Reproducibility

- **Software.** The 71-test suite covers calculations, input handling, browser request handlers, and metadata parsers. [Test record](TEST-RESULTS.md) · [GitHub Actions](https://github.com/KaziTanzina/bioinformatics-agent-skills/actions/workflows/software-tests.yml)
- **Public data.** Two GEO audits checked catalogue coverage and sample linkage. Biological effects, annotation accuracy, and clinical performance require separate evidence. [Public dataset audits](PUBLIC-DATASET-PLAN.md)
- **Native agent integration.** Two synthetic Codex sessions recorded repository skill discovery, skill-file reads, and utility execution. These observations establish feasibility for the recorded sessions. Automatic injection of the skill body and comparative performance remain unverified. [Native Codex sessions](results/native-codex-demonstration.md)

**AI assistance.** AI-assisted tools were used for software development and debugging.

The [MIT license](LICENSE) covers original materials I have the right to distribute. The [release inventory](RELEASE-INVENTORY.txt) lists the public files. GEO records retain their source attribution.

## Publications

- [BMC Medical Education article on generative AI in healthcare education](RESEARCH.md#healthcare-ai-and-medical-education)
- [HIV-1 antibody lineage and dengue sequence provenance preprints](RESEARCH.md#immunology-and-viral-genomics)
- [Rutgers–Camden MS thesis on healthcare and mathematical modeling](RESEARCH.md#mathematical-modeling-and-ms-thesis)
- [Conference poster on white rhinoceros gut microbiome analysis](RESEARCH.md#undergraduate-white-rhinoceros-gut-microbiome-research)

## Ongoing Research

### Statistical identifiability and scientific AI

My current research examines whether AI agents can distinguish a correct computational result from a scientifically justified conclusion.

Consider a simple measurement-error model:

$$
X = T + \epsilon_0, \qquad
Y = \alpha + \beta T + \epsilon_1
$$

Here, $T$ represents an underlying biological quantity, while $X$ and $Y$ are observed measurements. Without sufficient information about measurement error, different values of the biological relationship parameter can be compatible with the same observed covariance structure.

This motivates my investigation of AI-assisted scientific reasoning:

- Identifying assumptions required for a biological interpretation.
- Determining whether those assumptions can be assessed using available evidence.
- Constructing mathematical counterexamples to unsupported conclusions.
- Selecting and executing appropriate computational verification.
- Comparing scientific reasoning across conventional and verification-assisted AI agents.

My preliminary development experiments examine cases where numerical correctness and biological validity do not necessarily agree. I am evaluating these limitations through mathematical analysis, reproducible computation, and scientific review.

This is ongoing research rather than an established new AI methodology. Comparative effectiveness and generalizability remain under investigation.

### Repository-specific evaluation

My next study asks whether specialized skills and executable checks improve an agent's interpretation of evidence. The planned comparison focuses on whether a paired contrast can be estimated from the design, with participant isolation as a secondary question. Independent scientific review, comparative agent performance, and generalization to biological analyses remain open. The study adapts existing evaluation methods to computational biology. Methodological novelty remains unestablished. [Evaluation scope](EVALUATION.md) · [Study design and scoring](evaluation/README.md)

More broadly, I am interested in when computational results provide enough evidence for a biological conclusion and when additional measurements are needed. This includes distinguishing evidence that corroborates an interpretation from evidence that identifies a molecular source, with the longer-term goal of more reliable multi-omics inference. Unpublished experimental findings are maintained separately from this public software release.
