# Scientific reliability in computational biology

**Kazi Tanzina Begum · Version 0.4.0**

What can the available evidence actually support? This research prototype pairs twelve written scientific skills with seven implemented, deterministic workflows for evaluating structured data and claims.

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

The [public GEO metadata audits](PUBLIC-DATASET-PLAN.md) document a sample catalogue and linkage checks. They do not establish biological effects, annotation correctness or clinical performance. A separate [historical agent demonstration](results/research-reliability-demo-01.md) records a manually instructed synthetic run.

The current research question is whether an evaluator interprets identical numerical results differently when experimental design evidence supports a contrast, shows that it is confounded, or leaves it unresolved. The planned study is a biological domain replication and extension, motivated by paired cancer genomics and participant-aware prediction. Independent review and model evaluation remain pending. Methodological novelty, improved LLM performance and automatic skill discovery have not been established. [Research portfolio](RESEARCH.md) · [Evaluation scope](EVALUATION.md) · [Test record](TEST-RESULTS.md)

**AI assistance.** AI assisted with drafting and revising skills, software, documentation and evaluation materials under the author's direction. Draft cases require independent scientific review.

Original materials the author has the right to distribute are available under the [MIT license](LICENSE). The [allowlist](RELEASE-INVENTORY.txt) defines the release contents. GEO records retain their source attribution.
