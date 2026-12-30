import csv
import unittest
from pathlib import Path

from build_annotation import extract_hits


ROOT = Path(__file__).resolve().parents[1]


class AnnotationTests(unittest.TestCase):
    def test_real_blast_report_and_table_agree(self):
        report = (ROOT / "blast_results.txt").read_text(encoding="utf-8")
        rows = extract_hits(report, query_length=500)
        with (ROOT / "annotation_table.csv").open(newline="", encoding="utf-8") as handle:
            saved = list(csv.DictReader(handle))
        self.assertEqual(len(rows), 5)
        self.assertEqual([row["accession"] for row in rows],
                         [row["accession"] for row in saved])
        for row in rows:
            self.assertEqual(row["aligned_bases"], 500)
            self.assertEqual(row["identity"], "100.00%")
            self.assertEqual(row["query_coverage"], "100.00%")
            self.assertEqual(row["e_value"], "0.0")
            self.assertTrue(row["record_description"].endswith("complete genome"))


if __name__ == "__main__":
    unittest.main()
