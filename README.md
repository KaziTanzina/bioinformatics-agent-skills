# Agentic AI for Scientific Reliability in Computational Biology

Kazi Tanzina Begum | Independent Research | Version 0.4.0

During my research in computational biology, I often found that obtaining a result was easier than determining what that result actually meant. In some projects, changing the statistical design substantially changed the findings. In others, more complex machine learning models did not perform better than simpler biological models. These experiences made me interested in how AI could help researchers evaluate their results more carefully.

I started this project to explore how AI agents can be used in bioinformatics, not only to perform analyses but also to examine whether the available evidence supports a biological conclusion.

The project draws on my previous research in cancer genomics, antibody repertoire analysis, epigenomics, multi-omics integration and biological sequence analysis.

## What I am building

I am developing a collection of reusable scientific skills and computational tools that can work alongside existing AI models. These skills guide the analysis, while the computational tools perform checks that can be independently reproduced.

The current prototype includes twelve scientific skills, seven computational workflows and a browser-based research assistant. Researchers can supply data and a scientific claim, examine the calculated results and identify limitations in the available evidence.

## What I want to investigate

My main research question is whether providing AI agents with biological context, statistical guidance and verified computational evidence can improve their interpretation of scientific results.

I am particularly interested in situations where the same numerical result can lead to different scientific conclusions depending on how the experiment was designed.

This is an ongoing independent research project. The computational workflows are implemented, while comparative AI experiments and independent scientific evaluation are still in preparation.

[![Software tests](https://github.com/KaziTanzina/bioinformatics-agent-skills/actions/workflows/software-tests.yml/badge.svg?branch=main)](https://github.com/KaziTanzina/bioinformatics-agent-skills/actions/workflows/software-tests.yml)

## Start locally

Use Python 3.9 or later. Clone the repository and launch the assistant from its root. The browser assistant and core checks use the Python standard library.

```sh
git clone https://github.com/KaziTanzina/bioinformatics-agent-skills.git
cd bioinformatics-agent-skills
python3 -B -m scripts.research_assistant --port 8000
```

Open [the local assistant](http://127.0.0.1:8000). Select a synthetic example or supply a research question, a supported structured claim type, and data. The assistant shows its rule-based workflow selection, computed findings, tables and charts where applicable, and scientific limitations. It exports text and JSON assessments. An optional reasoning packet can be copied manually into an external model interface. The assistant makes no model calls.

| Workflow | Browser data input |
|---|---|
| Single-cell patient-level heterogeneity | JSON, CSV or TSV |
| Paired experimental design and confounding | JSON, CSV or TSV |
| Biological baseline comparison | JSON, CSV or TSV |
| Multi-omics specimen and assay alignment | JSON |
| Sequence provenance | JSON |
| Microbiome taxonomy validation | JSON |
| Survival model validation | JSON |

## Reproduce an example

Run the included paired-design example to see why pairing alone cannot recover a visit contrast when visit and batch coincide.

```sh
python3 -B -m scripts.assess examples/v0.4/paired.json
python3 -B -m unittest discover -s tests -q
```

The [synthetic demonstrations](DEMONSTRATIONS.md) and [tool reference](RELIABILITY.md) cover the other examples and input requirements. Free-text claim wording is retained for context. Deterministic verdicts apply to the selected structured claim and supplied inputs.

## Evidence and research

The [public GEO metadata audits](PUBLIC-DATASET-PLAN.md) document a sample catalogue and linkage checks. They do not establish biological effects, annotation correctness or clinical performance. A separate [historical agent demonstration](results/research-reliability-demo-01.md) records a manually instructed synthetic run. See the [native Codex demonstration](results/native-codex-demonstration.md) for a separate synthetic run with recorded skill discovery and execution.

The planned study is a biological domain replication and extension. Methodological novelty, improved LLM performance and automatic skill discovery have not been established. [Research portfolio](RESEARCH.md) · [Evaluation scope](EVALUATION.md) · [Test record](TEST-RESULTS.md)

**AI assistance.** AI assisted with drafting and revising skills, software, documentation and evaluation materials under the author's direction. Draft cases require independent scientific review.

Original materials the author has the right to distribute are available under the [MIT license](LICENSE). The [allowlist](RELEASE-INVENTORY.txt) defines the release contents. GEO records retain their source attribution.
