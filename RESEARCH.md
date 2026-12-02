# Research evidence and scope

These projects inform the portfolio’s scientific audit questions. Project evidence and prototype validation have separate scopes.

## Published research

Oleribe et al., including Kazi Tanzina Begum, *Generative artificial intelligence adoption and use in teaching and training healthcare professionals in higher education in the United States: a cross-sectional study*, BMC Medical Education 26, 932 (2026), DOI 10.1186/s12909-026-09291-8. The single-institution survey describes associations in the sampled population. Response bias and the absence of temporal ordering limit causal interpretation. [Publisher record](https://link.springer.com/article/10.1186/s12909-026-09291-8)

## Research preprints

### HIV-1 germline-targeting vaccination

Kazi Tanzina Begum and Kazi Abdul Gofur Rafea. *Exploratory positional differences in observed CDRH2 lineage-state transitions following HIV-1 germline-targeting vaccination*. bioRxiv preprint. DOI `10.64898/2026.11.07.765060`.

This work motivates the [BCR prediction validation skill](skills/bcr-prediction-validation/SKILL.md), particularly participant-held-out evaluation and defining observed lineage detection as the prediction endpoint. The research applied pretrained IgBERT and AbLang-2 representations and evaluated downstream predictors against biological features. It also included Bayesian sensitivity analysis and exploratory PyRosetta scoring. Pretraining those foundation models was outside the project. Sampling can affect observed detection. Persistence, binding, neutralization and vaccine efficacy require separate evidence.

**Source verification.** The title, authors, and DOI match bioRxiv’s own listing. The individual landing page could not be opened during verification. [bioRxiv listing](https://www.biorxiv.org/collection/immunology)

### Dengue DENV-3 sequence provenance

Kazi Tanzina Begum and Kazi Abdul Gofur Rafea. *Provenance-aware handling of identical dengue genome records alters inferred envelope-protein variation in Bangladesh DENV-3*. Preprint. DOI `10.64898/2026.11.04.764337`.

This work motivates the [sequence provenance skill](skills/sequence-provenance/SKILL.md), particularly checking specimen provenance and assessing how duplicate-record handling affects descriptive variation estimates. Identical sequence records alone cannot establish specimen identity or phenotype.

**Source verification.** The title, author initials, and DOI match a third-party index. The linked bioRxiv record returned HTTP 403 during verification, so primary-source confirmation remains pending. [Preprint Match index](https://preprints.epiforecasts.io/paper/10.64898/2026.11.04.764337)

## Undergraduate white rhinoceros gut microbiome research

Kazi Tanzina Begum, Siddiki AZ, and Shawrob KSM. *Validation of metagenomic Next Generation Sequencing (NGS) data analyses of gut microbiome of white rhinoceros through computational biology*. National Conference on Natural Science and Technology (NCNST 2017), Chittagong, Bangladesh. [Author-uploaded conference poster](https://www.researchgate.net/publication/363764264_Validation_of_metagenomic_Next_Generation_Sequencing_NGS_data_analyses_of_gut_microbiome_of_white_rhinoceros_through_computational_biology)

The project reanalyzed publicly available white rhinoceros gut microbiome NGS data. It explored PathoScope, Galaxy-based workflows, OneCodex, and CloVR to compare bacterial taxonomic assignments and investigate whether alternative tools and references could classify previously unresolved sequences. The abstract reported variation across approaches and up to 965 bacterial species-level hits. That figure describes reported classification output. The available evidence cannot establish the number of independently confirmed species.

The historical accession, sequencing modality, sample count, software parameters, reference database versions, species lists, and validation metrics have not been recovered. Bian et al. (2013) report accession `SRA073469`. That dataset is a candidate source whose use in the original analysis remains unconfirmed. A modern reconstruction is proposed and has yet to be executed. [Bian et al. source study](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0070103)

The variation across workflows motivates the [microbiome taxonomy validation skill](skills/microbiome-taxonomy-validation/SKILL.md) and connects the undergraduate work to current interests in computational reliability, database provenance, and reproducibility. The new development example uses synthetic classifier outputs. Historical reproduction and AI-agent validation remain unverified.

## Thesis research

*Data-Driven Modeling in Healthcare: From Generative AI in Healthcare Education to Epidemiological and Ovarian Cancer Biomarker Modeling*, MS thesis, Rutgers–Camden, May 2026, advised by Benedetto Piccoli. It covers the cross-sectional survey above, hybrid viral-load epidemiology, and CA-125, KELIM and ctDNA modeling using ordinary differential equations (ODEs) and Bayesian estimation. The epidemiology work examined ODE, agent-based and Markov models, including age structure, viral-load dynamics and immune heterogeneity. It motivates separating assumptions and calibration from independent observations. The biomarker work motivates checks on identifiability, measurement uncertainty and held-out predictive coverage. Prospective clinical validation remains open. Agent-based epidemiological simulation represents entities in a mathematical model. Agentic AI in the portfolio uses an AI agent to inspect and operate on evidence. [Author-uploaded thesis](https://www.researchgate.net/publication/406993572_Data-Driven_Modeling_in_Healthcare_From_Generative_AI_in_Healthcare_Education_to_Epidemiological_and_Ovarian_Cancer_Biomarker_Modeling)

## Cancer genomics and comparative workflows

- **Gastric cancer single-cell analysis.** Focused on malignant epithelial heterogeneity and interpretation across patients. Cell counts and inferred cell states alone cannot establish patient-level survival associations. [Single-cell skill](skills/single-cell-heterogeneity/SKILL.md)
- **CLL chromatin accessibility.** Considered differential accessibility in matched designs. Pairing, batch, and the comparison being estimated determine what the study can support. [Paired accessibility skill](skills/paired-accessibility/SKILL.md)
- **AML survival modeling.** Considered whether gene expression adds predictive value beyond clinical information. Evaluation depends on censoring, predictor timing, and patient-level splits. External validation remains open. [Survival skill](skills/survival-model-validation/SKILL.md)
- **Ongoing AML multi-omics design.** Examines how to align RNA-seq, ATAC-seq, and RRBS across diagnosis and relapse. Interpretation depends on specimen linkage, replication, and assay availability. External validation remains proposed. [Multi-omics skill](skills/multiomics-design/SKILL.md)
- **CRISPRme comparative resources.** Examined provenance requirements for population-aware nonhuman genomic resources. Reference and variant metadata support workflow checks. Experimental evidence is needed to confirm editing predictions. [Workflow reproducibility skill](skills/workflow-reproducibility/SKILL.md)

These summaries omit institutional datasets, unpublished findings, and project code.

## SARS-CoV-2 comparative genomics (2022)

Kazi Tanzina Begum collected and curated genomic data and metadata, performed multiple sequence alignment, identified conserved regions, conducted comparative genomic and phylogenetic analyses, and analyzed mutations and lineages. She contributed to interpretation and manuscript writing. The computational work does not establish experimental diagnostic performance.

## Research profile

[ResearchGate profile](https://www.researchgate.net/profile/Kazi-Tanzina-Begum)
