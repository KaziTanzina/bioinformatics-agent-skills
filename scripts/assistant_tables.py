"""Parse tabular inputs and present results from the existing assessment checks."""

import csv
from io import StringIO
import json
from pathlib import Path

from scripts.assess import select_skill


RECORD_COLUMNS = {
    "single-cell-heterogeneity": {"patient": str, "eligible": int, "selected": int},
    "bcr-prediction-validation": {"participant": str, "observation": str, "outcome": int,
                                  "baseline": float, "candidate": float},
}


def uploaded_data(question, filename, content, contrast_text):
    matches = select_skill(question)
    if len(matches) != 1:
        raise ValueError("For a table upload, enter a question that selects exactly one workflow.")
    skill = next(iter(matches))
    extension = Path(filename).suffix.lower()
    if extension not in {".csv", ".tsv"}:
        raise ValueError("Upload a .csv or .tsv file.")
    columns = RECORD_COLUMNS.get(skill)
    if columns is None and skill != "paired-accessibility":
        raise ValueError("This workflow uses structured JSON. Load its example for the schema.")
    try:
        stream = StringIO(content.decode("utf-8-sig"), newline="")
        reader = csv.reader(stream, delimiter="," if extension == ".csv" else "\t", strict=True)
        headers = [value.strip() for value in next(reader, [])]
        if not headers or "" in headers or len(set(headers)) != len(headers):
            raise ValueError("Use a header row with unique, nonblank column names.")
        if columns and set(headers) != set(columns):
            missing = ", ".join(sorted(set(columns) - set(headers))) or "none"
            extra = ", ".join(sorted(set(headers) - set(columns))) or "none"
            raise ValueError(f"Column mismatch. Missing: {missing}. Unexpected: {extra}.")
        rows = []
        for values in reader:
            if not values:
                continue
            if len(values) != len(headers) or any(not value.strip() for value in values):
                raise ValueError(f"Line {reader.line_num} must contain one nonblank value per column.")
            if columns:
                try:
                    rows.append({key: columns[key](value.strip()) for key, value in zip(headers, values)})
                except ValueError as error:
                    raise ValueError(f"Invalid numeric value on line {reader.line_num}.") from error
            else:
                rows.append([value.strip() for value in values])
    except (UnicodeError, csv.Error) as error:
        raise ValueError(f"Read the file as UTF-8 CSV or TSV. {error}") from error
    if not rows:
        raise ValueError("The table must contain at least one data row.")
    if columns:
        return {"records": rows}, headers
    try:
        contrast = json.loads(contrast_text)
    except ValueError as error:
        raise ValueError("Enter the design contrast as a JSON array in header order.") from error
    if not isinstance(contrast, list) or len(contrast) != len(headers):
        raise ValueError("Provide one contrast coefficient per design column.")
    return {"matrix": rows, "contrast": contrast}, headers


def percent(value):
    return "Undefined" if value is None else f"{value:.2%}"


def score(value):
    return f"{value:.10g}"


def list_or_none(values):
    return ", ".join(map(str, values)) or "None"


def alignment_summary(evidence):
    rows = []
    for key, label in (("missing", "Missing expected assay"), ("unexpected", "Unexpected assay")):
        rows.extend((label, " / ".join(row)) for row in evidence[key])
    rows.extend(("Specimen mismatch", f"{r['patient']} / {r['visit']} / {r['assay']}: "
                 f"expected {list_or_none(r['expected'])}, observed {r['observed']}")
                for r in evidence["specimen_mismatches"])
    rows.extend(("Incomplete pair", f"{patient}: {list_or_none(visits)}")
                for patient, visits in evidence["incomplete_pairs"].items())
    rows.extend(("Multiple libraries", f"{' / '.join(r['key'])}: {list_or_none(r['libraries'])}")
                for r in evidence["multiple_libraries"])
    rows.extend(("No two planned visits", patient) for patient in evidence["patients_without_two_planned_visits"])
    bars = [(label, len(evidence[key]), str(len(evidence[key]))) for label, key in (
        ("Missing assays", "missing"), ("Unexpected assays", "unexpected"),
        ("Specimen mismatches", "specimen_mismatches"), ("Incomplete pairs", "incomplete_pairs"),
        ("Multiple-library groups", "multiple_libraries"),
    )]
    return ("Exact patient, visit, specimen, and assay identifiers were compared against the manifest. "
            "Issue categories can overlap. Multiple libraries need replicate review.",
            ("Finding", "Identifiers"), rows or [("No discrepancies", "None reported")],
            ("Flagged counts by category", max(1, *(bar[1] for bar in bars)), bars))


def sequence_summary(evidence):
    cases = {"All records": evidence["all_records"], **{
        f"Exclusion: {name}": info for name, info in evidence["scenarios"].items()
    }}
    rows = [(name, info["retained_records"], info["distinct_normalized_strings"],
             "; ".join(", ".join(group) for group in info["identical_groups"]) or "None", "—")
            for name, info in cases.items()]
    rows.extend(("Metadata disagreement", "—", "—", list_or_none(row["group"]),
                 f"{row['field']}: " + "; ".join(f"{key}={value}" if value is not None else f"{key}=missing"
                                                for key, value in row["values"].items()))
                for row in evidence["metadata_disagreements"])
    rows.extend(("Missing metadata", "—", "—", list_or_none(row["group"]),
                 f"{row['field']}: {list_or_none(row['records'])}")
                for row in evidence["missing_group_metadata"])
    bars = [(name, info["distinct_normalized_strings"], str(info["distinct_normalized_strings"]))
            for name, info in cases.items()]
    return ("Exact normalized strings were counted under the supplied exclusions. Differences in declared "
            "metadata are flags for provenance review.",
            ("Scenario or finding", "Retained records", "Distinct strings", "Identical group IDs", "Metadata detail"),
            rows, ("Distinct normalized strings by scenario",
                   max(1, evidence["all_records"]["retained_records"]), bars))


def taxonomy_summary(evidence):
    rows, bars = [], []
    for rank, row in evidence["ranks"].items():
        counts = row["counts"]
        rows.append((rank, row["eligible"], counts["agree"], counts["disagree"],
                     counts["one_unclassified"], counts["both_unclassified"],
                     counts["missing_output"], percent(row["agreement"])))
        bars.append((rank, row["agreement"], percent(row["agreement"])))
    return (f"Compared calls under {evidence['declared_taxonomy']}. Unclassified and missing calls stay in the "
            "denominator and carry no agreement credit.",
            ("Rank", "Eligible", "Agree", "Disagree", "One unresolved", "Both unresolved",
             "Missing output", "Agreement"), rows, ("Agreement among all eligible queries", 1, bars))


def survival_summary(evidence):
    split = evidence["split"]
    rows = [
        ("Event and horizon", f"{evidence['event_definition']} by {evidence['horizon']} {evidence['time_unit']} "
                              f"from {evidence['time_origin']}"),
        ("Training / test patients", f"{split['train_count']} / {split['test_count']}"),
        ("Shared patient IDs", list_or_none(split["overlap"])),
        ("Early censoring", list_or_none(evidence["censored_before_horizon"])),
        ("Missing outcomes", list_or_none(evidence["missing_outcomes"])),
        ("Missing predictions", list_or_none(evidence["missing_predictions"])),
        ("Declared leakage risks", list_or_none(evidence["leakage_risks"])),
        ("Unverified controls", list_or_none(evidence["unverified_controls"])),
        ("Declared clinical baseline", evidence["clinical_baseline"]),
    ]
    scores = evidence["brier"]
    if scores is None:
        return ("A full-test-cohort Brier comparison was not computed because some outcomes or paired "
                "predictions are unavailable at the horizon.", ("Check", "Observed result"), rows, None)
    brier_rows = [("Clinical baseline Brier loss", scores["baseline_brier"]),
                  ("Candidate Brier loss", scores["candidate_brier"])]
    bars = [(label, value, score(value)) for label, value in brier_rows]
    rows.extend((label, score(value)) for label, value in brier_rows)
    return ("Fixed-horizon Brier loss summarizes paired probability errors on the supplied test records. "
            "Lower loss is better. Split and leakage flags qualify interpretation.",
            ("Check", "Observed result"), rows, ("Fixed-horizon Brier loss · scale 0–1", 1, bars))


EXTENDED_PRESENTATION = {
    "multiomics": alignment_summary, "provenance": sequence_summary,
    "microbiome": taxonomy_summary, "survival": survival_summary,
}


def summarize_evidence(result):
    """Format executed values without rerunning a check or inferring new evidence."""
    execution = result["execution"]
    if execution["status"] != "executed":
        return "No computational check ran.", (), [], None
    evidence = execution["evidence"]
    utility = execution["utility"].rsplit(".", 1)[-1]
    if utility in EXTENDED_PRESENTATION:
        return EXTENDED_PRESENTATION[utility](evidence)
    if utility == "contributions":
        rows = [(patient, row["eligible"], row["selected"], percent(row["share_of_selected"]),
                 percent(row["within_patient_fraction"])) for patient, row in evidence.items()]
        bars = [(f"{patient} · {label}", row[key], percent(row[key]))
                for patient, row in evidence.items()
                for key, label in (("share_of_selected", "share of state cells"),
                                   ("within_patient_fraction", "within-patient fraction"))]
        if not evidence:
            message = "No patient records were available for the count comparison."
        else:
            finding = result["findings"][0]
            leaders = ", ".join(finding["top_contributors"])
            if leaders:
                message = (
                    f"Among the {finding['patient_count']} supplied patients, the highest observed state-cell count "
                    f"belongs to {leaders} (ties listed together). Share of all state cells and within-patient "
                    "state fraction use different denominators."
                )
            else:
                message = "No state cells were observed. Share of all state cells is undefined."
        return message, ("Patient", "Eligible cells", "State cells", "Share of state cells", "Within-patient fraction"), rows, (
            "Observed cell fractions · scale 0–100%", 1, bars)
    if utility == "design":
        rank, columns = evidence["rank"], evidence["columns"]
        estimable = evidence["estimable"]
        message = (
            f"The supplied design has rank {rank} of {columns}. "
            + ("The specified contrast is algebraically estimable under this coding."
               if estimable else "The specified contrast is not separable under this coding.")
        )
        return message, ("Design columns", "Rank", "Residual dimension", "Contrast estimable"), [
            (columns, rank, evidence["residual_df"], "Yes" if estimable else "No")
        ], ("Design rank · maximum is the number of columns", columns, [("Rank", rank, f"{rank} / {columns}")])

    base, candidate = evidence["baseline_brier"], evidence["candidate_brier"]
    difference = evidence["candidate_minus_baseline"]
    if difference == 0:
        comparison = "The computed candidate and baseline losses are equal."
    elif abs(difference) <= 1e-12:
        comparison = "The difference is within the comparison tolerance."
    else:
        comparison = f"The candidate has {'lower' if difference < 0 else 'higher'} loss on the supplied records."
    rows = [(participant, row["observations"], score(row["baseline_brier"]), score(row["candidate_brier"]))
            for participant, row in evidence["participants"].items()]
    rows.append(("Equal participant weight", "—", score(base), score(candidate)))
    return f"{comparison} Lower Brier loss indicates less squared probability error.", (
        "Participant", "Observations", "Baseline Brier loss", "Candidate Brier loss"
    ), rows, ("Equal-participant Brier loss · scale 0–1", 1, [
        ("Baseline", base, score(base)), ("Candidate", candidate, score(candidate))
    ])
