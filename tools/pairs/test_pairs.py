# SPDX-License-Identifier: LicenseRef-AlephN-ARL-1.0
"""End-to-end checks for the paired data contract and estimates."""

import csv
import io
import json
import subprocess
import sys
import unittest
from pathlib import Path

import pairs

HERE = Path(__file__).resolve().parent


class TestPairs(unittest.TestCase):
    def setUp(self):
        with (HERE / "synthetic.csv").open(encoding="utf-8", newline="") as source:
            self.rows = list(csv.DictReader(source))

    def run_analysis(self, rows, baseline="A", comparison="B"):
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=self.rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
        output.seek(0)
        return pairs.analyze(output, baseline, comparison, "plan")["groups"]

    def test_example_from_cli(self):
        output = subprocess.check_output(
            [sys.executable, "-B", str(HERE / "pairs.py"), str(HERE / "synthetic.csv"),
             "A", "B", "--vary", "plan", "--json"], text=True)
        result, = json.loads(output)["groups"]
        self.assertEqual(result["complete_pairs"], 5)
        self.assertEqual(result["baseline_success"], 2)
        self.assertEqual(result["comparison_success"], 3)
        self.assertEqual(result["difference_pp"], 20)
        self.assertEqual(result["possible_difference_pp"], [-12.5, 25])
        self.assertEqual(result["omitted_by_condition"]["A"]["error"], 1)
        self.assertEqual(result["omitted_by_condition"]["A"]["unscored"], 1)
        self.assertEqual(result["omitted_by_condition"]["B"]["absent"], 1)

    def test_change_reference_and_reorder(self):
        result, = self.run_analysis(reversed(self.rows), "B", "A")
        self.assertEqual(result["difference_pp"], -20)
        self.assertEqual(result["possible_difference_pp"], [-25, 12.5])

    def test_no_complete_pairs(self):
        result, = self.run_analysis(self.rows[10:])
        self.assertIsNone(result["difference_pp"])
        self.assertIsNone(result["hoeffding_95_pp"])
        self.assertEqual(result["complete_pairs"], 0)
        self.assertAlmostEqual(result["possible_difference_pp"][0], -200/3)
        self.assertAlmostEqual(result["possible_difference_pp"][1], 100/3)

    def test_trial_and_task_names_do_not_hide_version_or_criterion(self):
        more = [dict(self.rows[0], criterion="other", run_id="more1"),
                dict(self.rows[1], prompt_set_version="v2", run_id="more2")]
        groups = self.run_analysis(self.rows[:2] + more)
        self.assertEqual(sorted(g["complete_pairs"] for g in groups), [0, 0, 1])

    def test_pseudoreplication(self):
        rows = [dict(row, trial=str(i), run_id=f"{i}-{row['condition']}")
                for i in range(100) for row in self.rows[:2]]
        same, = self.run_analysis(rows)
        independent, = self.run_analysis([dict(r, task_id=r["trial"]) for r in rows])
        self.assertEqual(same["complete_pairs"], 100)
        self.assertEqual(same["hoeffding_95_pp"], [-100, 100])
        self.assertAlmostEqual(independent["hoeffding_95_pp"][1], 27.162, places=2)

    def test_duplicates_and_confounding(self):
        with self.assertRaisesRegex(ValueError, "Observed changes: none"):
            self.run_analysis([self.rows[0], dict(self.rows[1], plan="tier-A")])
        for change, message in [
            ({"run_id": self.rows[0]["run_id"]}, "duplicate run_id"),
            ({"condition": "A"}, "duplicate condition"),
            ({"region": "different"}, "region"),
            ({"plan": "tier-C"}, "changes within condition"),
            ({"condition": "third"}, "unexpected condition"),
            ({"settings": ""}, "empty settings"),
            ({"trial": ""}, "empty trial"),
            ({"utc_time": "2026-01-10T01:00:00"}, "UTC"),
            ({"score": "2"}, "blank"),
            ({"error_code": "503"}, "Errors require blank"),
        ]:
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, message):
                self.run_analysis(self.rows[:3] + [dict(self.rows[3], **change)])

    def test_model_mismatch_is_observable(self):
        rows = self.rows[:4]
        rows[1]["reported_model"] = "model-y"
        rows[3]["reported_model"] = ""
        result, = self.run_analysis(rows)
        self.assertEqual(result["complete_pairs"], 2)
        self.assertEqual(result["reported_model_changes"], 1)
        self.assertEqual(result["reported_model_unknown"], 1)


if __name__ == "__main__":
    unittest.main()
