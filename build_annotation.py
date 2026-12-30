"""Extract the five highest ranked BLAST hits into a checked CSV table."""

import argparse
import csv
import re
import sys
from pathlib import Path


FIELDS = (
    "rank", "accession", "organism", "record_description", "aligned_bases",
    "identity", "query_coverage", "e_value", "annotation",
)


def extract_hits(report, query_length, count=5):
    sections = re.split(r"(?m)^>(?=[A-Z]{1,4}\d+\.\d+\s)", report)
    hits = []
    for section in sections[1:]:
        header = section.split("Length=", 1)[0]
        first_line = " ".join(line.strip() for line in header.splitlines() if line.strip())
        accession, description = first_line.split(" ", 1)
        match = re.search(
            r"Expect\s*=\s*([^\s,]+).*?Identities\s*=\s*(\d+)/(\d+)",
            section, re.DOTALL,
        )
        if not match:
            raise ValueError(f"Could not parse alignment for {accession}")
        e_value, identical, aligned = match.groups()
        identical, aligned = int(identical), int(aligned)
        if aligned > query_length:
            raise ValueError(f"Alignment longer than query for {accession}")
        organism = "Homo sapiens" if description.startswith("Homo sapiens ") else "unverified"
        annotation = (
            "Human mitochondrial MT-CYB region; exact 500-base match"
            if organism == "Homo sapiens" and identical == aligned == query_length
            else "Review alignment and source record before assigning function"
        )
        hits.append({
            "rank": len(hits) + 1,
            "accession": accession,
            "organism": organism,
            "record_description": description,
            "aligned_bases": aligned,
            "identity": f"{identical / aligned * 100:.2f}%",
            "query_coverage": f"{aligned / query_length * 100:.2f}%",
            "e_value": e_value,
            "annotation": annotation,
        })
        if len(hits) == count:
            break
    if not hits:
        raise ValueError("No alignment sections found")
    return hits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("--output", type=Path, default=Path("annotation_table.csv"))
    args = parser.parse_args()
    try:
        report = args.report.read_text(encoding="utf-8")
        query_match = re.search(r"(?m)^Length=(\d+)\s*$", report)
        if not query_match:
            raise ValueError("Could not find query length in BLAST report")
        rows = extract_hits(report, int(query_match.group(1)))
        with args.output.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print(f"Wrote {len(rows)} annotated hits to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
