from pathlib import Path
import sys
import unittest

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.scenario_simulator import KEEP_CURRENT, USE_BEST_GEOGRAPHIC, calculate_scenario

DATA = ROOT / "data" / "processed"


class InteractiveScenarioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.recommendations = pd.read_csv(DATA / "top_recommendations.csv")
        cls.workload = pd.read_csv(DATA / "factory_workload_changes.csv")
        summary = pd.read_csv(DATA / "scenario_summary.csv")
        cls.current_distance = float(
            summary.loc[summary["Metric"].eq("Current Total Distance (km)"), "Value"].iloc[0]
        )
        cls.submitted_saving = float(
            summary.loc[summary["Metric"].eq("Total Distance Saved (km)"), "Value"].iloc[0]
        )

    def baseline_choices(self):
        return {
            row["Product Name"]: (
                USE_BEST_GEOGRAPHIC
                if str(row["Recommendation_Priority"]).startswith("High Priority")
                else KEEP_CURRENT
            )
            for _, row in self.recommendations.iterrows()
        }

    def test_default_choices_reproduce_submitted_baseline(self):
        result, output, _ = calculate_scenario(
            self.recommendations, self.workload, self.current_distance, self.baseline_choices()
        )
        self.assertAlmostEqual(result["estimated_distance_saved_km"], self.submitted_saving, places=2)
        self.assertEqual(result["reassigned_orders"], 5692)
        self.assertEqual(result["reassigned_units"], 21412)
        submitted = self.workload.set_index("Factory")
        calculated = output.set_index("Factory")
        for factory in submitted.index:
            self.assertAlmostEqual(
                calculated.loc[factory, "Scenario_Units"], submitted.loc[factory, "Proposed_Units"]
            )
            self.assertAlmostEqual(
                calculated.loc[factory, "Scenario_Orders"], submitted.loc[factory, "Proposed_Orders"]
            )

    def test_all_products_can_stay_at_current_factory(self):
        choices = {name: KEEP_CURRENT for name in self.recommendations["Product Name"]}
        result, output, assignments = calculate_scenario(
            self.recommendations, self.workload, self.current_distance, choices
        )
        self.assertEqual(result["estimated_distance_saved_km"], 0)
        self.assertEqual(result["reassigned_orders"], 0)
        self.assertEqual(result["reassigned_units"], 0)
        self.assertTrue((assignments["Proposed Factory"] == assignments["Current Factory"]).all())
        self.assertTrue((output["Scenario_Units"] == output["Current_Units"]).all())

    def test_all_five_moves_preserve_total_workload(self):
        choices = {name: USE_BEST_GEOGRAPHIC for name in self.recommendations["Product Name"]}
        result, output, _ = calculate_scenario(
            self.recommendations, self.workload, self.current_distance, choices
        )
        self.assertGreater(result["estimated_distance_saved_km"], self.submitted_saving)
        self.assertAlmostEqual(output["Scenario_Units"].sum(), self.workload["Current_Units"].sum())
        self.assertAlmostEqual(output["Scenario_Orders"].sum(), self.workload["Current_Orders"].sum())


if __name__ == "__main__":
    unittest.main()
