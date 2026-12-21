from pathlib import Path
import sys
import unittest
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.scenario_simulator import calculate_scenario

DATA = ROOT / "data" / "processed"
FACTORIES = ["Lot's O' Nuts", "Wicked Choccy's", "Sugar Shack", "Secret Factory", "The Other Factory"]


class ScenarioSimulatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.matrix = pd.read_csv(DATA / "product_factory_distance_matrix.csv")
        cls.assignments = dict(zip(cls.matrix["Product Name"], cls.matrix["Current Factory"]))

    def test_current_assignments_reconcile_exactly(self):
        metrics, workload, _ = calculate_scenario(self.matrix, self.assignments, FACTORIES)
        source_total = sum(
            self.matrix.loc[i, f"Total Distance - {row['Current Factory']} (km)"]
            for i, row in self.matrix.iterrows()
        )
        self.assertAlmostEqual(metrics["current_straight_line_distance_km"], source_total, places=4)
        self.assertAlmostEqual(metrics["scenario_straight_line_distance_km"], source_total, places=4)
        self.assertAlmostEqual(metrics["estimated_straight_line_distance_saved_km"], 0, places=4)
        self.assertEqual(metrics["moved_products"], 0)
        self.assertEqual(int(workload["Current_Order_Lines"].sum()), 10194)
        self.assertEqual(int(workload["Scenario_Order_Lines"].sum()), 10194)
        self.assertEqual(int(workload["Current_Units"].sum()), 38654)
        self.assertEqual(int(workload["Scenario_Units"].sum()), 38654)

    def test_all_products_can_be_assigned_to_any_factory(self):
        for factory in FACTORIES:
            assignments = {p: factory for p in self.matrix["Product Name"]}
            metrics, workload, products = calculate_scenario(self.matrix, assignments, FACTORIES)
            self.assertEqual(set(products["Scenario Factory"]), {factory})
            self.assertEqual(metrics["moved_products"], sum(1 for p, current in self.assignments.items() if current != factory))
            self.assertEqual(int(workload["Scenario_Order_Lines"].sum()), 10194)
            self.assertEqual(int(workload["Scenario_Units"].sum()), 38654)

    def test_three_product_reference_scenario_recalculates(self):
        assignments = dict(self.assignments)
        for product in [
            "Wonka Bar -Scrumdiddlyumptious",
            "Wonka Bar - Nutty Crunch Surprise",
            "Wonka Bar - Fudge Mallows",
        ]:
            assignments[product] = "Secret Factory"
        metrics, _, _ = calculate_scenario(self.matrix, assignments, FACTORIES)
        self.assertEqual(metrics["moved_products"], 3)
        self.assertEqual(metrics["moved_order_lines"], 5692)
        self.assertEqual(metrics["moved_units"], 21412)
        self.assertAlmostEqual(metrics["straight_line_distance_reduction_pct"], 17.30213931168987, places=6)

    def test_invalid_factory_is_rejected(self):
        assignments = dict(self.assignments)
        assignments[next(iter(assignments))] = "Nonexistent Factory"
        with self.assertRaises(ValueError):
            calculate_scenario(self.matrix, assignments, FACTORIES)

    def test_unknown_constraints_never_report_feasible(self):
        capacity = pd.read_csv(DATA / "factory_capacity_template.csv")
        compatibility = pd.read_csv(DATA / "product_factory_compatibility_template.csv")
        metrics, _, _ = calculate_scenario(self.matrix, self.assignments, FACTORIES, capacity, compatibility)
        self.assertIn("Not validated", metrics["operational_screen_status"])

    def test_explicit_incompatibility_flags_scenario(self):
        capacity = pd.DataFrame({
            "Factory": FACTORIES, "Available_Capacity_Units": [50000] * 5,
            "Capacity_Period": ["same planning window"] * 5,
            "Planning_Period_Aligned": ["Yes"] * 5, "Equipment_Status": ["Ready"] * 5,
            "Staffing_Status": ["Ready"] * 5, "Production_Capability_Confirmed": ["Yes"] * 5,
        })
        compatibility = pd.MultiIndex.from_product(
            [self.matrix["Product Name"], FACTORIES], names=["Product Name", "Factory"]
        ).to_frame(index=False)
        compatibility["Compatible"] = "Yes"
        compatibility["Equipment_Compatible"] = "Yes"
        compatibility["Production_Capability_Confirmed"] = "Yes"
        first = self.matrix.iloc[0]
        compatibility.loc[
            (compatibility["Product Name"] == first["Product Name"])
            & (compatibility["Factory"] == first["Current Factory"]), "Compatible"
        ] = "No"
        metrics, _, _ = calculate_scenario(self.matrix, self.assignments, FACTORIES, capacity, compatibility)
        self.assertIn("Fails", metrics["operational_screen_status"])

    def test_incomplete_route_file_is_not_used_as_actual_distance(self):
        route = pd.DataFrame({
            "Product Name": [self.matrix.iloc[0]["Product Name"]],
            "Factory": [self.matrix.iloc[0]["Current Factory"]],
            "Average Road Distance (km)": [100.0],
        })
        metrics, _, _ = calculate_scenario(self.matrix, self.assignments, FACTORIES, route_data=route)
        self.assertFalse(metrics["route_data_applied"])
        self.assertIn("route_data_note", metrics)

    def test_capacity_values_without_period_alignment_are_not_a_pass(self):
        capacity = pd.DataFrame({
            "Factory": FACTORIES, "Available_Capacity_Units": [100000] * 5,
            "Capacity_Period": ["same planning window"] * 5,
            "Planning_Period_Aligned": ["Unknown"] * 5, "Equipment_Status": ["Ready"] * 5,
            "Staffing_Status": ["Ready"] * 5, "Production_Capability_Confirmed": ["Yes"] * 5,
        })
        compatibility = pd.MultiIndex.from_product(
            [self.matrix["Product Name"], FACTORIES], names=["Product Name", "Factory"]
        ).to_frame(index=False)
        compatibility["Compatible"] = "Yes"
        compatibility["Equipment_Compatible"] = "Yes"
        compatibility["Production_Capability_Confirmed"] = "Yes"
        metrics, _, _ = calculate_scenario(self.matrix, self.assignments, FACTORIES, capacity, compatibility)
        self.assertIn("Not validated", metrics["operational_screen_status"])
        self.assertFalse(metrics["capacity_inputs_complete"])

    def test_complete_road_freight_and_transit_inputs_are_used_independently(self):
        pairs = pd.MultiIndex.from_product(
            [self.matrix["Product Name"], FACTORIES], names=["Product Name", "Factory"]
        ).to_frame(index=False)
        pairs["Average Road Distance (km)"] = [100.0 + i for i in range(len(pairs))]
        pairs["Average Freight Cost per Order Line"] = [10.0 + i for i in range(len(pairs))]
        pairs["Freight Currency"] = "USD"
        pairs["Average Transit Time (days)"] = [2.0 + (i % len(FACTORIES)) for i in range(len(pairs))]
        pairs["Service Level"] = "Standard"
        assignments = dict(self.assignments)
        assignments[next(iter(assignments))] = FACTORIES[-1]
        metrics, _, _ = calculate_scenario(
            self.matrix, assignments, FACTORIES, route_data=pairs
        )
        self.assertTrue(metrics["road_distance_applied"])
        self.assertTrue(metrics["freight_cost_applied"])
        self.assertTrue(metrics["transit_time_applied"])
        self.assertEqual(metrics["freight_currency"], "USD")

    def test_missing_one_staff_requirement_does_not_pass_staffing_screen(self):
        capacity = pd.DataFrame({
            "Factory": FACTORIES,
            "Available_Capacity_Units": [100000] * 5,
            "Available_Staff_Hours": [100000] * 5,
            "Capacity_Period": ["same planning window"] * 5,
            "Planning_Period_Aligned": ["Yes"] * 5,
            "Equipment_Status": ["Ready"] * 5,
            "Staffing_Status": ["Ready"] * 5,
            "Production_Capability_Confirmed": ["Yes"] * 5,
        })
        compatibility = pd.MultiIndex.from_product(
            [self.matrix["Product Name"], FACTORIES], names=["Product Name", "Factory"]
        ).to_frame(index=False)
        compatibility["Compatible"] = "Yes"
        compatibility["Equipment_Compatible"] = "Yes"
        compatibility["Production_Capability_Confirmed"] = "Yes"
        compatibility["Required_Staff_Hours"] = 1.0
        first_product = self.matrix.iloc[0]["Product Name"]
        current_factory = self.assignments[first_product]
        compatibility.loc[
            (compatibility["Product Name"] == first_product)
            & (compatibility["Factory"] == current_factory), "Required_Staff_Hours"
        ] = pd.NA
        metrics, _, _ = calculate_scenario(
            self.matrix, self.assignments, FACTORIES, capacity, compatibility
        )
        self.assertIn("Not validated", metrics["operational_screen_status"])
        self.assertFalse(metrics["facility_readiness_inputs_complete"])

    def test_mismatched_capacity_periods_are_not_accepted(self):
        capacity = pd.read_csv(DATA / "factory_capacity_template.csv")
        capacity["Available_Capacity_Units"] = 100000
        capacity["Planning_Period_Aligned"] = "Yes"
        capacity["Capacity_Period"] = capacity["Capacity_Period"].astype("object")
        capacity.loc[0, "Capacity_Period"] = "monthly"
        capacity.loc[1:, "Capacity_Period"] = "quarterly"
        compatibility = pd.read_csv(DATA / "product_factory_compatibility_template.csv")
        metrics, _, _ = calculate_scenario(
            self.matrix, self.assignments, FACTORIES, capacity, compatibility
        )
        self.assertIn("Not validated", metrics["operational_screen_status"])
        self.assertFalse(metrics["capacity_inputs_complete"])

    def test_aligned_capacity_breach_is_flagged(self):
        capacity = pd.DataFrame({
            "Factory": FACTORIES, "Available_Capacity_Units": [100, 100000, 100000, 100000, 100000],
            "Planning_Period_Aligned": ["Yes"] * 5, "Capacity_Period": ["same planning window"] * 5,
            "Equipment_Status": ["Ready"] * 5, "Staffing_Status": ["Ready"] * 5,
            "Production_Capability_Confirmed": ["Yes"] * 5,
        })
        compatibility = pd.MultiIndex.from_product(
            [self.matrix["Product Name"], FACTORIES], names=["Product Name", "Factory"]
        ).to_frame(index=False)
        compatibility["Compatible"] = "Yes"
        compatibility["Equipment_Compatible"] = "Yes"
        compatibility["Production_Capability_Confirmed"] = "Yes"
        metrics, workload, _ = calculate_scenario(self.matrix, self.assignments, FACTORIES, capacity, compatibility)
        self.assertIn("Fails", metrics["operational_screen_status"])
        self.assertTrue(
            (workload.loc[workload["Factory"].eq(FACTORIES[0]), "Capacity_Status"] == "Over stated capacity").any()
        )


if __name__ == "__main__":
    unittest.main()
