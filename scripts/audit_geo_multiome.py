"""Audit the donor-site assay catalogue for the public GEO series GSE194122."""

import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
from io import StringIO
import json
from pathlib import Path
import re

from scripts.reliability import alignment


SERIES = "GSE194122"
SOURCE = f"https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc={SERIES}"
HEADERS = ["accession", "site", "donor", "assay"]
ASSAYS = ("ATAC", "GEX")
TITLE = re.compile(r"Site (\d+) Donor (\d+) Multiome \((GEX|ATAC)\)")


def parse_tsv(data):
    reader = csv.DictReader(StringIO(data.decode("utf-8")), delimiter="\t")
    if reader.fieldnames != HEADERS:
        raise ValueError("unexpected catalogue columns")
    rows = []
    for row in reader:
        if set(row) != set(HEADERS) or not all(row.values()):
            raise ValueError("catalogue rows require all four fields")
        rows.append(tuple(row[name] for name in HEADERS))
    return rows


def parse_soft(data):
    records = gzip.decompress(data).decode("utf-8").splitlines()
    if f"^SERIES = {SERIES}" not in records:
        raise ValueError("download is not the expected GEO series")
    listed = {line.partition(" = ")[2] for line in records if line.startswith("!Series_sample_id = ")}
    rows = []
    accession = None
    for line in records:
        if line.startswith("^"):
            accession = line.partition(" = ")[2] if line.startswith("^SAMPLE = ") else None
        if accession and line.startswith("!Sample_title = "):
            match = TITLE.fullmatch(line.partition(" = ")[2])
            if match:
                if accession not in listed:
                    raise ValueError("sample accession is not declared in series membership")
                rows.append((accession, *match.groups()))
    return rows


def catalogue_audit(rows):
    if not rows:
        raise ValueError("no Multiome records found")
    sites_by_donor = defaultdict(set)
    observed = []
    for accession, site, donor, assay in rows:
        if not re.fullmatch(r"GSM\d+", accession) or not site.isdecimal() or not donor.isdecimal():
            raise ValueError("invalid GEO accession, site, or donor")
        if assay not in ASSAYS:
            raise ValueError("unexpected assay")
        sites_by_donor[donor].add(site)
        observed.append({"patient": donor, "visit": "unspecified", "specimen": f"donor{donor}-site{site}",
                         "assay": assay, "library": accession})
    expected = [
        {"patient": donor, "visit": "unspecified", "specimen": f"donor{donor}-site{site}", "assay": assay}
        for donor, sites in sorted(sites_by_donor.items()) for site in sorted(sites) for assay in ASSAYS
    ]
    checks = alignment(expected, observed)
    keys_by_assay = {assay: {(site, donor) for _, site, donor, name in rows if name == assay}
                     for assay in ASSAYS}
    return {
        "catalogue_records": len(rows), "donors": len(sites_by_donor),
        "sites": sorted({site for sites in sites_by_donor.values() for site in sites}),
        "records_by_assay": dict(sorted(Counter(row[3] for row in rows).items())),
        "observed_donor_site_keys": len(set.union(*keys_by_assay.values())),
        "keys_with_both_assays": len(set.intersection(*keys_by_assay.values())),
        "donors_at_multiple_sites": {donor: sorted(sites) for donor, sites in sorted(sites_by_donor.items())
                                    if len(sites) > 1},
        "manifest_check": checks,
        "unit_note": "Donor is the biological unit. Donor-site is a catalogue key, not a verified specimen ID.",
        "expectation_note": "Both assays are expected for each donor-site key appearing in either Multiome assay.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="checked-in catalogue TSV or official family SOFT gzip")
    parser.add_argument("--compare-catalogue", type=Path, help="verify SOFT records against the saved catalogue TSV")
    args = parser.parse_args()
    try:
        content = args.input.read_bytes()
        soft = args.input.suffix == ".gz"
        rows = parse_soft(content) if soft else parse_tsv(content)
        if args.compare_catalogue:
            if not soft or sorted(rows) != sorted(parse_tsv(args.compare_catalogue.read_bytes())):
                raise ValueError("SOFT catalogue differs from saved GEO snapshot")
        result = catalogue_audit(rows)
        print(json.dumps({
            "series": SERIES, "source": SOURCE, "input": args.input.name,
            "input_type": "official_family_soft" if soft else "transcribed_geo_series_catalogue",
            "input_sha256": hashlib.sha256(content).hexdigest(),
            "counts": result,
        }, indent=2))
    except (OSError, EOFError, ValueError) as error:
        parser.exit(1, f"GEO audit: {error}\n")


if __name__ == "__main__":
    main()
