"""Offline checks against the published four-flow summary."""
import json
from dataclasses import asdict
from pathlib import Path
import unittest

from evaluate import Counts, score


class ScoreTests(unittest.TestCase):
    def setUp(self):
        self.report = json.loads(Path(__file__).with_name("observed.json").read_text())
        self.rows = self.report["rows"]

    def test_observed_in_reverse_order(self):
        counts = score(self.rows[::-1])
        self.assertEqual(counts, Counts(2, 0, 0, 2))
        self.assertEqual(asdict(counts), self.report["counts"])
        self.assertEqual(counts.rates(), self.report["rates"])

    def test_missing_alert_evidence_is_not_silence(self):
        self.rows[0]["alerts"] = None
        with self.assertRaises(ValueError):
            score(self.rows)

    def test_missing_or_duplicate_case_is_not_a_negative(self):
        for rows in (self.rows[:-1], self.rows[:-1] + self.rows[:1]):
            with self.assertRaises(ValueError):
                score(rows)

    def test_repeated_alert_counts_once(self):
        for row in self.rows:
            row["alerts"] *= 2
        self.assertEqual(score(self.rows), Counts(2, 0, 0, 2))

    def test_injected_errors_are_counted(self):
        for row in self.rows:
            if row["case"] == "split":
                row["alerts"] = [] if row["sample"] == "marker" else [10]
        self.assertEqual(score(self.rows), Counts(1, 1, 1, 1))


if __name__ == "__main__":
    unittest.main()
