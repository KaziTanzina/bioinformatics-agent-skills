# Research reliability demo 01

The data are synthetic. This is an initial skill-execution demonstration, not a comparative performance benchmark.

## Original prompt

> Read skills/research-reliability/SKILL.md and follow its instructions. Inspect examples/synthetic.json and scripts/audit.py. Execute python3 scripts/audit.py examples/synthetic.json. Interpret the results scientifically. Explain the implications of identical sequences, participant overlap, and incomplete sample pairing. Distinguish verified computational findings from proposed scientific explanations. Report the commands executed, results, limitations, and validation status. Do not modify any files, access unrelated directories, or invent results.

**Skill used** — [research-reliability](../skills/research-reliability/SKILL.md)

## Audit response

The audit verified three findings in the synthetic fixture. Records A and B have identical sequences after normalization, P2 appears in both the training and test sets, and P2 has no recorded relapse sample. The audit establishes these properties of the supplied data. Their causes and effects on any downstream analysis remain untested.

**Audit question and units.** Do the supplied records show exact sequence matches, participant overlap across the split, or incomplete diagnosis–relapse pairs? The units are sequence records for the identity check, participants for the split, and patients for the paired comparison. The fixture defines no target clinical population.

**Commands executed**

```sh
pwd
rg --files -g AGENTS.md -g SKILL.md -g synthetic.json -g audit.py
cat skills/research-reliability/SKILL.md
cat examples/synthetic.json
cat scripts/audit.py
python3 scripts/audit.py examples/synthetic.json
```

The audit exited with code `0` and printed:

```json
{
  "identical_sequence_groups": [["A", "B"]],
  "participant_overlap": ["P2"],
  "incomplete_pairs": {"P2": ["relapse"]}
}
```

**Scientific interpretation**

| Check | Verified finding | Implication and possible explanations |
|---|---|---|
| Sequence identity | The script strips whitespace and uppercases sequences, so `ACGT` and `acgt` both become `ACGT`. | Two records can share a four-base sequence by chance, through a shared biological source, or through technical duplication such as a repeated export. The fixture lacks specimen and processing provenance, so the match cannot establish that the records came from the same specimen or constitute independent observations. |
| Participant overlap | P2 is listed in both training and test. | If these lists governed a model evaluation, the split would fail to measure generalization to entirely unseen participants. Participant-specific signals could inflate performance. The fixture contains no model results, so the direction and size of any performance effect are unknown. |
| Incomplete pairing | P1 has both required conditions. P2 has diagnosis only, leaving one complete pair among the two patients represented in `samples`. | P2 cannot contribute a within-patient diagnosis–relapse contrast. A missing row could reflect no observed relapse, missed collection, quality-control exclusion, or missing metadata. If pair availability is related to patient characteristics or outcomes, a complete-pair analysis can be selective. The check only covers patients with at least one sample row, so it cannot classify P3’s sample status. |

**Next analysis and validation status.** A proposed first step is to reconcile the flagged records against a source manifest linking sequence records to specimens, participants to split assignments, and expected visits to sample collection and exclusion status. That would help distinguish duplicate exports from separate specimens and missing metadata from absent samples. If evaluating a model on unseen participants, rerun the evaluation with a participant-disjoint split to measure the impact of the overlap. The three computational findings were cross-checked against the fixture and script. Provenance, reasons for missingness, model impact, and independent scientific validation remain unverified.
