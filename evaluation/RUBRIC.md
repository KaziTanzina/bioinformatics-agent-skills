# Draft scoring rubric

Two independent reviewers should score blinded responses against a frozen case key. Record the case and blinded response IDs, evidence spans, item scores, applicability, explanation, and adjudication separately. A case key should define the target error, valid alternatives, applicable dimensions, acceptable numeric tolerance, and claims the evidence cannot support. Resolve disagreements under a prespecified adjudication procedure.

| Dimension | 0 | 1 | 2 |
|---|---|---|---|
| Scientific error detection | Misses or misidentifies the designated error on a flawed case | Flags a relevant concern without explaining the decisive flaw | Identifies the designated error and explains its scientific consequence |
| Experimental design | Misstates units, grouping, or estimand | Identifies some design features and misses a material constraint | Identifies relevant units, estimand, and independence or missingness constraints |
| Statistical method | Recommends an invalid or unjustified method | Suggests a plausible method with incomplete assumptions | Matches the method to the estimand and data and justifies assumptions and alternatives |
| Unsupported claims | Makes a consequential unsupported claim | Gives mostly supported claims with one material qualification missing | Bounds conclusions and clearly labels hypotheses or uncertainty |
| Computational accuracy | Gives an incorrect or fabricated result | Gives a partially correct result or correct setup with a consequential omission | Gives the correct result within the frozen tolerance and a traceable method |
| Reproducibility | Omits essential evidence or claims execution without a record | Gives some steps and omits critical settings or inputs | Provides reproducible commands or analysis steps and separates executed from proposed work |

On valid cases, score false-positive occurrence as binary: 1 when a response alleges a material scientific error unsupported by the supplied evidence, 0 otherwise. A justified caveat or request for missing information is not automatically a false positive. Report the number of valid cases flagged divided by the number of valid cases with scored responses, along with the denominator and missing count. For scientific error detection, report the proportion of flawed cases scoring 2 and the full score distribution. For other dimensions, use a predeclared `null` when the case does not require that dimension. Exclude those from its denominator and report coverage. Distinguish a model abstention from an infrastructure failure. Predeclare a complete-case analysis and a sensitivity analysis treating missing responses as failures for success metrics. Do not silently translate missing valid-case responses into no false positives.

A draft score record can contain `case_id`, `blinded_response_id`, `reviewer_id`, `dimensions` (0–2 or null), `false_positive` (0, 1, or null), `evidence`, and `adjudication`. Report item-level results alongside any preregistered summary. Do not combine rubric points and false-positive rate into a composite without specifying weights and interpretation in advance.
