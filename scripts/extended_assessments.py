"""Compose existing reliability checks for four additional structured workflows."""

from collections import defaultdict
from math import isfinite

from scripts.audit import audit, nonblank_string
from scripts.reliability import alignment, baseline
from scripts.taxonomy import taxonomy


def object_fields(value, required, optional=()):
    if not isinstance(value, dict) or not set(required) <= value.keys() or value.keys() - set(required) - set(optional):
        raise ValueError(f"Required fields: {', '.join(required)}. Optional fields: {', '.join(optional) or 'none'}.")
    return value


def identifiers(values, label, required=True):
    if not isinstance(values, list) or (required and not values):
        raise ValueError(f"{label} must be {'a nonempty' if required else 'an'} array of identifiers.")
    checked = [nonblank_string(value, label) for value in values]
    if len(set(checked)) != len(checked):
        raise ValueError(f"{label} must contain unique identifiers.")
    return set(checked)


def decision(claim, kind, verdict, reason="claim is outside the scope of this check"):
    return (None, verdict) if claim["kind"] == kind else (reason, None)


def multiomics(data, claim):
    object_fields(data, ("expected", "observed", "paired_visits"))
    visits = identifiers(data["paired_visits"], "paired_visits")
    if len(visits) != 2:
        raise ValueError("paired_visits must name exactly two distinct visits.")
    evidence = alignment(data["expected"], data["observed"])
    if not data["expected"]:
        raise ValueError("expected must contain at least one planned assay.")
    expected = defaultdict(set)
    for record in data["expected"]:
        key = tuple(record[field] for field in ("patient", "visit", "assay"))
        expected[key].add(record["specimen"])
    evidence["specimen_mismatches"] = [
        {"patient": patient, "visit": visit, "assay": assay, "observed": specimen,
         "expected": sorted(expected[patient, visit, assay])}
        for patient, visit, specimen, assay in evidence["unexpected"]
        if (patient, visit, assay) in expected
    ]

    planned = defaultdict(set)
    for patient, visit, _ in expected:
        if visit in visits:
            planned[patient].add(visit)
    missing_visit = {(patient, visit) for patient, visit, _, _ in evidence["missing"]}
    evidence["pair_eligible_patients"] = sorted(patient for patient, seen in planned.items() if seen == visits)
    evidence["patients_without_two_planned_visits"] = sorted(set(planned) - set(evidence["pair_eligible_patients"]))
    evidence["incomplete_pairs"] = {
        patient: sorted(visit for visit in visits if (patient, visit) in missing_visit)
        for patient in evidence["pair_eligible_patients"]
        if any((patient, visit) in missing_visit for visit in visits)
    }
    findings = [{"missing_assays": len(evidence["missing"]), "unexpected_assays": len(evidence["unexpected"]),
                 "specimen_mismatches": len(evidence["specimen_mismatches"]),
                 "incomplete_pairs": len(evidence["incomplete_pairs"]),
                 "replicate_candidates": len(evidence["multiple_libraries"])}]
    reason, verdict = decision(claim, "all_expected_assays_aligned",
                              not (evidence["missing"] or evidence["unexpected"]))
    return evidence, findings, reason, verdict


def provenance(data, claim):
    object_fields(data, ("records", "compare_fields", "exclusions"))
    compare_fields = sorted(identifiers(data["compare_fields"], "compare_fields"))
    if not isinstance(data["records"], list) or not data["records"]:
        raise ValueError("records must contain at least one sequence record.")
    by_id = {}
    for record in data["records"]:
        object_fields(record, ("id", "sequence", "metadata"))
        identity = nonblank_string(record["id"], "record ID")
        if identity in by_id or not isinstance(record["metadata"], dict):
            raise ValueError("Each record needs a unique ID and a metadata object.")
        for field in compare_fields:
            if record["metadata"].get(field) is not None:
                nonblank_string(record["metadata"][field], f"metadata.{field}")
        by_id[identity] = record

    def summarize(retained):
        payload = {"sequences": [by_id[key] for key in retained], "samples": [],
                   "train_participants": [], "test_participants": []}
        groups = audit(payload)["identical_sequence_groups"]
        return {"retained_records": len(retained), "identical_groups": groups,
                "distinct_normalized_strings": len(retained) - sum(len(group) - 1 for group in groups)}

    evidence = {"all_records": summarize(list(by_id)), "scenarios": {}}
    disagreements, missing = [], []
    for group in evidence["all_records"]["identical_groups"]:
        for field in compare_fields:
            values = {key: by_id[key]["metadata"].get(field) for key in group}
            if len({value for value in values.values() if value is not None}) > 1:
                disagreements.append({"group": group, "field": field, "values": values})
            if any(value is None for value in values.values()):
                missing.append({"group": group, "field": field,
                                "records": [key for key, value in values.items() if value is None]})
    evidence["metadata_disagreements"] = disagreements
    evidence["missing_group_metadata"] = missing
    if not isinstance(data["exclusions"], dict):
        raise ValueError("exclusions must map a scenario name to excluded record IDs.")
    for name, excluded in data["exclusions"].items():
        nonblank_string(name, "exclusion scenario")
        ids = identifiers(excluded, "excluded record IDs", required=False)
        if ids - by_id.keys():
            raise ValueError("An exclusion scenario names an unknown record.")
        evidence["scenarios"][name] = summarize(sorted(by_id.keys() - ids))
        evidence["scenarios"][name]["excluded"] = sorted(ids)
    findings = [{"identical_groups": len(evidence["all_records"]["identical_groups"]),
                 "metadata_disagreements": len(disagreements),
                 "missing_metadata_checks": len(missing), "exclusion_scenarios": len(evidence["scenarios"])}]
    reason, verdict = decision(claim, "no_metadata_disagreements", not disagreements)
    if reason is None and not disagreements and (missing or not evidence["all_records"]["identical_groups"]):
        reason = "no identical groups or incomplete group metadata prevents confirmation"
    return evidence, findings, reason, verdict


def microbiome(data, claim):
    object_fields(data, ("queries", "taxonomy", "ranks"))
    scheme = nonblank_string(data["taxonomy"], "taxonomy identifier")
    if not isinstance(data["ranks"], dict) or not data["ranks"]:
        raise ValueError("ranks must map declared rank names to paired classifier maps.")
    by_rank = {}
    for rank, calls in data["ranks"].items():
        nonblank_string(rank, "rank")
        object_fields(calls, ("left", "right"))
        by_rank[rank] = taxonomy(data["queries"], calls["left"], calls["right"])
    evidence = {"declared_taxonomy": scheme, "ranks": by_rank}
    findings = [{"rank": rank, **row} for rank, row in by_rank.items()]
    counts = [row["counts"] for row in by_rank.values()]
    reason, verdict = decision(claim, "all_taxonomy_calls_match", not any(row["disagree"] for row in counts))
    if reason is None and verdict and any(
        row["one_unclassified"] or row["both_unclassified"] or row["missing_output"] for row in counts
    ):
        reason = "unresolved or missing classifications prevent confirmation across all eligible queries"
    return evidence, findings, reason, verdict


def finite_nonnegative(value, label):
    if type(value) not in (int, float) or not isfinite(value) or value < 0:
        raise ValueError(f"{label} must be a finite nonnegative number.")
    return value


def survival(data, claim):
    object_fields(data, ("train", "test", "outcomes", "horizon", "time_unit", "time_origin",
                         "event_definition", "clinical_baseline", "predictions"), ("preprocessing_fit_ids", "predictor_timing"))
    train = identifiers(data["train"], "train")
    test = identifiers(data["test"], "test")
    overlap = audit({"sequences": [], "samples": [], "train_participants": data["train"],
                     "test_participants": data["test"]})["participant_overlap"]
    horizon = finite_nonnegative(data["horizon"], "horizon")
    if horizon == 0:
        raise ValueError("horizon must be positive.")
    evidence = {
        "split": {"train_count": len(train), "test_count": len(test), "overlap": overlap},
        "horizon": horizon, "time_unit": nonblank_string(data["time_unit"], "time unit"),
        "time_origin": nonblank_string(data["time_origin"], "time origin"),
        "clinical_baseline": nonblank_string(data["clinical_baseline"], "clinical baseline"),
        "event_definition": nonblank_string(data["event_definition"], "event definition"),
    }
    risks, unknown = [], []
    if overlap:
        risks.append("train and test contain shared patient IDs")
    if data.get("preprocessing_fit_ids") is None:
        unknown.append("preprocessing fit IDs were not supplied")
    else:
        fit = identifiers(data["preprocessing_fit_ids"], "preprocessing_fit_ids")
        outside = fit - train
        evidence["preprocessing_ids_outside_training"] = sorted(outside)
        if outside:
            risks.append("declared preprocessing fit includes IDs outside training")
    timing = data.get("predictor_timing", "unknown")
    if timing not in ("at_or_before_origin", "after_origin", "unknown"):
        raise ValueError("predictor_timing must be at_or_before_origin, after_origin, or unknown.")
    if timing == "after_origin":
        risks.append("some predictors were only available after the declared time origin")
    elif timing == "unknown":
        unknown.append("predictor availability at time origin was not established")
    if not isinstance(data["outcomes"], list) or not isinstance(data["predictions"], list):
        raise ValueError("outcomes and predictions must be arrays.")
    observed = {}
    for row in data["outcomes"]:
        object_fields(row, ("patient", "time", "event"))
        patient = nonblank_string(row["patient"], "outcome patient")
        if patient not in test or patient in observed:
            raise ValueError("Outcomes must have unique test-patient IDs.")
        time = finite_nonnegative(row["time"], "outcome time")
        if type(row["event"]) is not int or row["event"] not in (0, 1):
            raise ValueError("event must be 0 (right-censored) or 1 (event).")
        observed[patient] = None if row["event"] == 0 and time < horizon else int(row["event"] == 1 and time <= horizon)
    predictions = {}
    for row in data["predictions"]:
        object_fields(row, ("patient", "baseline", "candidate"))
        patient = nonblank_string(row["patient"], "prediction patient")
        if patient not in test or patient in predictions:
            raise ValueError("Predictions must have unique test-patient IDs.")
        for key in ("baseline", "candidate"):
            if finite_nonnegative(row[key], key) > 1:
                raise ValueError("Predictions must be probabilities between zero and one.")
        predictions[patient] = row

    evidence.update(leakage_risks=risks, unverified_controls=unknown,
                    missing_outcomes=sorted(test - observed.keys()),
                    missing_predictions=sorted(test - predictions.keys()),
                    censored_before_horizon=sorted(key for key, value in observed.items() if value is None))
    complete = not any(evidence[name] for name in (
        "missing_outcomes", "missing_predictions", "censored_before_horizon"))
    evidence["brier"] = baseline([
        {"participant": key, "observation": "horizon", "outcome": observed[key],
         "baseline": predictions[key]["baseline"], "candidate": predictions[key]["candidate"]}
        for key in sorted(test)
    ]) if complete else None
    findings = [{"shared_patient_ids": len(overlap), "declared_leakage_risks": len(risks),
                 "early_censoring": len(evidence["censored_before_horizon"]),
                 "full_cohort_scored": complete}]
    if claim["kind"] == "survival_split_disjoint":
        return evidence, findings, None, not overlap
    if claim["kind"] != "survival_candidate_lowers_brier":
        return evidence, findings, "this check cannot establish clinical or external validation", None
    if not complete or risks or unknown:
        return evidence, findings, "the baseline comparison lacks complete horizon evidence or has leakage concerns", None
    difference = evidence["brier"]["candidate_minus_baseline"]
    if difference and abs(difference) <= 1e-12:
        return evidence, findings, "difference is within the numerical comparison tolerance", None
    return evidence, findings, None, difference < 0
