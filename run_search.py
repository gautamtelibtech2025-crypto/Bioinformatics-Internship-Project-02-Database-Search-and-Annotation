"""Submit the supplied FASTA query to NCBI BLAST and save its text report."""

import argparse
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


ENDPOINT = "https://blast.ncbi.nlm.nih.gov/Blast.cgi"
PARAMETERS = {
    "PROGRAM": "blastn",
    "DATABASE": "core_nt",
    "MEGABLAST": "on",
    "EXPECT": "1e-10",
    "HITLIST_SIZE": "20",
}
USER_AGENT = "sequence-handling-internship/1.0 (educational BLAST search)"


def request(parameters):
    data = urlencode(parameters).encode("ascii")
    req = Request(ENDPOINT, data=data, headers={"User-Agent": USER_AGENT})
    with urlopen(req, timeout=90) as response:
        return response.read().decode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", type=Path, help="FASTA query file")
    parser.add_argument("--output", type=Path, default=Path("blast_results.txt"))
    args = parser.parse_args()

    try:
        query = args.query.read_text(encoding="utf-8")
        if not query.startswith(">"):
            raise ValueError("query must be a FASTA file")
        submitted_at = datetime.now(timezone.utc).isoformat()
        submitted = request({"CMD": "Put", "QUERY": query, **PARAMETERS})
        rid_match = re.search(r"RID\s*=\s*(\S+)", submitted)
        rtoe_match = re.search(r"RTOE\s*=\s*(\d+)", submitted)
        if not rid_match:
            raise RuntimeError(f"NCBI did not return a request ID: {submitted[:300]}")
        rid = rid_match.group(1)
        print(f"Submitted RID {rid}; estimated wait {rtoe_match.group(1) if rtoe_match else '?'} seconds", flush=True)
        # NCBI asks clients not to poll more often than once every 10 seconds.
        time.sleep(max(10, int(rtoe_match.group(1))) if rtoe_match else 20)
        for _ in range(30):
            status = request({"CMD": "Get", "RID": rid, "FORMAT_OBJECT": "SearchInfo"})
            if "Status=READY" in status:
                if "ThereAreHits=no" in status:
                    raise RuntimeError("BLAST completed with no hits")
                break
            if "Status=FAILED" in status or "Status=UNKNOWN" in status:
                raise RuntimeError(f"BLAST job failed: {status[:300]}")
            print("Waiting for BLAST...", flush=True)
            time.sleep(20)
        else:
            raise TimeoutError("BLAST did not complete within the polling window")

        report = request({"CMD": "Get", "RID": rid, "FORMAT_TYPE": "Text"})
        if "BLASTN" not in report.upper():
            raise RuntimeError(f"Unexpected BLAST response: {report[:300]}")
        args.output.write_text(report, encoding="utf-8")
        Path("search_run.txt").write_text(
            f"UTC submission: {submitted_at}\n"
            f"RID: {rid}\nQuery file: {args.query}\n"
            + "\n".join(f"{key}: {value}" for key, value in PARAMETERS.items())
            + f"\nResult file: {args.output}\n",
            encoding="utf-8",
        )
        print(f"Saved {args.output}")
        return 0
    except (OSError, UnicodeError, ValueError, HTTPError, URLError, RuntimeError, TimeoutError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
