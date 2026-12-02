# Agentic AI for scientific reliability in computational biology

**Kazi Tanzina Begum · Version 0.3.0 release candidate**

Can specialized scientific instructions help an AI agent spot a methodological error? This research prototype offers twelve skills and small Python checks for study design, data provenance, statistical evaluation, and interpretation.

The [research portfolio](RESEARCH.md) documents the projects behind the skills, including work on microbiome classification, comparative genomics, cancer genomics, quantitative modeling, and a cross-sectional survey on generative AI use.

## Try the three demonstrations

```sh
python3 -B -m scripts.reliability examples/question-driven-synthetic.json
python3 -B -m unittest discover -s tests -v
```

The [demonstrations](DEMONSTRATIONS.md) compare patient-level cell denominators, check a visit contrast confounded by batch, and compare probabilities against a biological baseline. Python 3.9 or later is required. The software uses the Python standard library.

For manual skill use, explicitly name the relevant `skills/<name>/SKILL.md` and provide the scientific question, study design, and available evidence. The [tool reference](RELIABILITY.md) describes inputs and limits.

The software checks use synthetic data. One pre-revision, manually instructed agent run is [documented separately](results/research-reliability-demo-01.md). Automatic skill discovery, comparative agent performance, independent benchmark review, and real-data validation remain unverified. See the [evaluation plan](EVALUATION.md) and [test record](TEST-RESULTS.md).

**AI assistance.** AI assisted with drafting and revising skills, software, documentation, and evaluation materials under the author's direction. Draft evaluation cases require independent scientific review.

Original materials the author has the right to distribute are available under the [MIT license](LICENSE). The [file inventory](RELEASE-INVENTORY.txt) defines the release contents.
