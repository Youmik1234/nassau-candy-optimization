from pathlib import Path
import unittest

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"


class ScenarioOutputTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scenario = pd.read_csv(DATA / "scenario_summary.csv")
        cls.workload = pd.read_csv(DATA / "factory_workload_changes.csv")
        cls.capacity = pd.read_csv(DATA / "factory_capacity_assessment.csv")
        cls.recommendations = pd.read_csv(DATA / "top_recommendations.csv")

    def value(self, metric):
        row = self.scenario.loc[self.scenario["Metric"].eq(metric), "Value"]
        self.assertFalse(row.empty, f"Missing metric: {metric}")
        return float(row.iloc[0])

    def test_record_outcomes_reconcile(self):
        self.assertAlmostEqual(
            self.value("Records Benefiting") + self.value("Records with Increased Distance"),
            self.value("Reassigned Records"),
            places=6,
        )
        self.assertAlmostEqual(
            self.value("Reassigned Records") + self.value("Records Retaining Current Factory"),
            self.value("Total Order Records"),
            places=6,
        )

    def test_distance_difference_reconciles(self):
        calculated = (
            self.value("Current Total Distance (km)")
            - self.value("Proposed Total Distance (km)")
        )
        self.assertAlmostEqual(calculated, self.value("Total Distance Saved (km)"), places=3)

    def test_capacity_is_not_misrepresented_as_verified(self):
        self.assertTrue(self.capacity["Actual_Capacity_Units"].isna().all())
        self.assertTrue(self.capacity["Capacity_Status"].eq("Capacity data required").all())

    def test_recommendation_sample_has_five_ranked_rows(self):
        self.assertEqual(len(self.recommendations), 5)
        self.assertEqual(self.recommendations["Final_Rank"].tolist(), [1, 2, 3, 4, 5])

    def test_factory_workload_totals_are_preserved(self):
        self.assertEqual(int(self.workload["Current_Units"].sum()), 38_654)
        self.assertEqual(int(self.workload["Proposed_Units"].sum()), 38_654)


if __name__ == "__main__":
    unittest.main()
