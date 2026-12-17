"""Transparent what-if calculations from the repository's aggregate recommendation data."""
from __future__ import annotations

from typing import Mapping
import pandas as pd

KEEP_CURRENT = "Keep current factory"
USE_BEST_GEOGRAPHIC = "Best geographic factory"
CHOICES = (KEEP_CURRENT, USE_BEST_GEOGRAPHIC)

REQUIRED_RECOMMENDATION_COLUMNS = {
    "Product Name", "Current Factory", "Best Geographic Factory",
    "Potential Saving (km)", "Order_Count", "Units",
}


def calculate_scenario(
    recommendations: pd.DataFrame,
    current_workload: pd.DataFrame,
    current_total_distance_km: float,
    selections: Mapping[str, str],
) -> tuple[dict[str, float], pd.DataFrame, pd.DataFrame]:
    """Calculate distance and workload for current-vs-best-geographic choices.

    Potential Saving (km) is multiplied by Order_Count. For the default choices,
    this recreates the submitted scenario's aggregate distance saving.
    """
    missing = REQUIRED_RECOMMENDATION_COLUMNS - set(recommendations.columns)
    if missing:
        raise ValueError(f"Missing recommendation columns: {sorted(missing)}")
    workload_required = {"Factory", "Current_Orders", "Current_Units"}
    missing_workload = workload_required - set(current_workload.columns)
    if missing_workload:
        raise ValueError(f"Missing workload columns: {sorted(missing_workload)}")
    if pd.isna(current_total_distance_km) or current_total_distance_km <= 0:
        raise ValueError("Current total distance must be positive.")

    recs = recommendations.copy().reset_index(drop=True)
    for column in ["Potential Saving (km)", "Order_Count", "Units"]:
        recs[column] = pd.to_numeric(recs[column], errors="coerce")
    if recs[["Potential Saving (km)", "Order_Count", "Units"]].isna().any().any():
        raise ValueError("Distance, order-count and unit values must be numeric.")
    if (recs[["Potential Saving (km)", "Order_Count", "Units"]] < 0).any().any():
        raise ValueError("Recommendation values cannot be negative.")
    if recs["Product Name"].duplicated().any():
        raise ValueError("Product names must be unique in the recommendation data.")
    if set(selections) - set(recs["Product Name"]):
        raise ValueError("A selected product is not present in the recommendation data.")
    if set(selections.values()) - set(CHOICES):
        raise ValueError("Unsupported allocation choice.")

    choices = recs["Product Name"].map(selections).fillna(KEEP_CURRENT)
    moved = recs.loc[choices.eq(USE_BEST_GEOGRAPHIC)].copy()
    moved["Estimated_Distance_Saved_km"] = moved["Potential Saving (km)"] * moved["Order_Count"]

    saved = float(moved["Estimated_Distance_Saved_km"].sum())
    current_distance = float(current_total_distance_km)
    metrics = {
        "current_distance_km": current_distance,
        "proposed_distance_km": current_distance - saved,
        "estimated_distance_saved_km": saved,
        "distance_reduction_pct": saved / current_distance * 100,
        "reassigned_orders": float(moved["Order_Count"].sum()),
        "reassigned_units": float(moved["Units"].sum()),
    }

    output = current_workload[["Factory", "Current_Orders", "Current_Units"]].copy()
    output["Scenario_Orders"] = pd.to_numeric(output["Current_Orders"], errors="raise").astype(float)
    output["Scenario_Units"] = pd.to_numeric(output["Current_Units"], errors="raise").astype(float)
    factories = set(output["Factory"])
    for _, product in moved.iterrows():
        source = product["Current Factory"]
        target = product["Best Geographic Factory"]
        if source not in factories or target not in factories:
            raise ValueError(f"Factory missing from workload data: {source} -> {target}")
        source_idx = output.index[output["Factory"].eq(source)][0]
        target_idx = output.index[output["Factory"].eq(target)][0]
        output.loc[source_idx, "Scenario_Orders"] -= float(product["Order_Count"])
        output.loc[source_idx, "Scenario_Units"] -= float(product["Units"])
        output.loc[target_idx, "Scenario_Orders"] += float(product["Order_Count"])
        output.loc[target_idx, "Scenario_Units"] += float(product["Units"])

    if (output[["Scenario_Orders", "Scenario_Units"]] < -1e-8).any().any():
        raise ValueError("Selected moves exceed a factory's current workload.")
    output[["Scenario_Orders", "Scenario_Units"]] = output[
        ["Scenario_Orders", "Scenario_Units"]
    ].clip(lower=0)

    assignments = recs[[
        "Product Name", "Current Factory", "Best Geographic Factory",
        "Order_Count", "Units", "Potential Saving (km)",
    ]].copy()
    assignments["Scenario Assignment"] = choices.to_numpy()
    assignments["Proposed Factory"] = assignments["Current Factory"]
    mask = choices.eq(USE_BEST_GEOGRAPHIC)
    assignments.loc[mask, "Proposed Factory"] = assignments.loc[mask, "Best Geographic Factory"]
    assignments["Estimated Distance Difference (km)"] = 0.0
    assignments.loc[mask, "Estimated Distance Difference (km)"] = moved[
        "Estimated_Distance_Saved_km"
    ].to_numpy()

    return metrics, output, assignments
