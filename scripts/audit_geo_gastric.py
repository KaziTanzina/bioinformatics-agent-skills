"""Audit GSE183904 linkage and optionally summarize verified epithelial annotations."""

import argparse
from collections import Counter
import csv
import gzip
import hashlib
import json
from pathlib import Path

from scripts.assess import assess


ACCESSION = "GSE183904"
STATE = "EpiInt1"
TISSUES = ("primary_tumor", "primary_normal", "peritoneal_tumor", "peritoneal_normal")
SOURCE = "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE183904"


def read_table(path, expected):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        if reader.fieldnames != list(expected):
            raise ValueError(f"{path.name} must have columns: {', '.join(expected)}")
        for row in reader:
            if set(row) != set(expected) or not all(row.values()):
                raise ValueError(f"invalid row {reader.line_num} in {path.name}")
            yield row


def metadata_audit(path):
    records = list(read_table(path, ("accession", "sample_file", "patient", "tissue")))
    if (not records or len({r["accession"] for r in records}) != len(records)
            or len({r["sample_file"] for r in records}) != len(records)
            or any(r["tissue"] not in TISSUES for r in records)):
        raise ValueError("sample mapping has duplicate, missing, or unknown entries")
    counts = Counter(r["tissue"] for r in records)
    patients = Counter(row["patient"] for row in records)
    return records, {
        "catalogue_samples": len(records),
        "distinct_manuscript_patient_ids": len(patients),
        "samples_by_tissue": {tissue: counts[tissue] for tissue in TISSUES},
        "patients_with_multiple_samples": sum(n > 1 for n in patients.values()),
        "primary_tumor_patients": len({r["patient"] for r in records if r["tissue"] == "primary_tumor"}),
    }


def patient_records(records, annotations, counts_dir):
    """Use a complete, provenance-reviewed post-QC annotation table, with qualified barcodes."""
    primary = {row["accession"]: row for row in records if row["tissue"] == "primary_tumor"}
    seen = set()
    observed = Counter()
    eligible, selected = Counter(), Counter()
    annotated_state_seen = False
    annotated_barcodes = {}
    for row in read_table(annotations, ("accession", "barcode", "lineage", "state")):
        accession = row["accession"]
        if accession not in primary:
            raise ValueError(f"annotation accession is not in the primary-tumor manifest: {accession}")
        key = accession, row["barcode"]
        if key in seen:
            raise ValueError(f"duplicate sample-qualified barcode: {accession}")
        seen.add(key)
        annotated_barcodes.setdefault(accession, set()).add(row["barcode"])
        observed[accession] += 1
        if row["state"] == STATE and row["lineage"] != "Epithelial":
            raise ValueError(f"{STATE} must be annotated as epithelial")
        if row["lineage"] == "Epithelial":
            patient = primary[accession]["patient"]
            eligible[patient] += 1
            if row["state"] == STATE:
                selected[patient] += 1
                annotated_state_seen = True
    if set(observed) != set(primary):
        raise ValueError("annotation table does not cover every primary-tumor sample")
    if not annotated_state_seen:
        raise ValueError(f"no verified {STATE} labels were found")
    for accession, row in primary.items():
        path = counts_dir / f"{accession}_{row['sample_file']}.gz"
        with gzip.open(path, "rt", encoding="utf-8-sig", newline="") as stream:
            header = next(csv.reader(stream), [])
        barcodes = header[1:]
        if not barcodes or len(set(barcodes)) != len(barcodes):
            raise ValueError(f"unrecognized or nonunique cell columns in {path.name}")
        if annotated_barcodes[accession] - set(barcodes):
            raise ValueError(f"unmatched annotation barcodes in {path.name}")
    return [
        {"patient": patient, "eligible": eligible[patient], "selected": selected[patient]}
        for patient in sorted({row["patient"] for row in primary.values()})
    ]


def assessment(counts=None):
    return assess({
        "question": f"Do primary-tumor patients have equal observed fractions for the {STATE} single-cell state?",
        "claim": {"kind": "equal_observed_within_patient_fractions",
                  "statement": f"Observed {STATE} fractions among annotated epithelial cells are equal across patients."},
        "data": {"records": counts} if counts is not None else None,
    })


def save_figure(summary, path):
    import matplotlib.pyplot as plt

    counts = summary["samples_by_tissue"]
    figure, axis = plt.subplots(figsize=(7, 3.5), layout="constrained")
    names = [name.replace("_", " ").capitalize() for name in counts]
    bars = axis.barh(names, list(counts.values()), color="#246d86")
    axis.bar_label(bars, padding=4)
    axis.invert_yaxis()
    axis.set_xlabel("GEO sample records")
    axis.set_xlim(0, max(counts.values()) + 4)
    axis.set_title("GSE183904 catalogue by tissue")
    figure.savefig(path, dpi=180)
    plt.close(figure)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sample_map", type=Path)
    parser.add_argument("--figure", type=Path)
    parser.add_argument("--annotations", type=Path)
    parser.add_argument("--counts-dir", type=Path)
    parser.add_argument("--annotation-provenance", type=Path,
                        help="reviewed record of source, barcode normalization, post-QC coverage and labels")
    args = parser.parse_args()
    try:
        if len([p for p in (args.annotations, args.counts_dir, args.annotation_provenance) if p]) not in (0, 3):
            raise ValueError("cell counts require annotations, source count matrices, and a reviewed provenance record")
        records, summary = metadata_audit(args.sample_map)
        result = {
            "accession": ACCESSION, "source": SOURCE, "metadata_sha256": sha256(args.sample_map),
            "metadata_audit": summary, "candidate_state": STATE,
        }
        counts = None
        if args.annotations:
            provenance = args.annotation_provenance.read_text().strip()
            if not provenance:
                raise ValueError("annotation provenance record is empty")
            counts = patient_records(records, args.annotations, args.counts_dir)
            result.update(annotation_sha256=sha256(args.annotations),
                          annotation_provenance_sha256=sha256(args.annotation_provenance),
                          patient_counts=counts)
        else:
            result["cell_analysis_status"] = "blocked: per-cell state annotations and barcode linkage unverified"
        result["assistant_assessment"] = assessment(counts)
        if args.figure:
            save_figure(summary, args.figure)
        print(json.dumps(result, indent=2))
    except (OSError, ValueError, EOFError, ImportError) as error:
        parser.exit(1, f"gastric GEO audit: {error}\n")


if __name__ == "__main__":
    main()
