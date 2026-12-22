"""Scenario calculations for Nassau Candy product-to-factory allocation."""
from __future__ import annotations

from typing import Mapping
import pandas as pd
import numpy as np

DISTANCE_COLUMN = "Avg Distance - {factory} (km)"
TOTAL_DISTANCE_COLUMN = "Total Distance - {factory} (km)"


def _require_columns(df: pd.DataFrame, required: set[str], label: str) -> None:
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"{label} is missing required columns: {sorted(missing)}")


def calculate_scenario(
    distance_matrix: pd.DataFrame,
    assignments: Mapping[str, str],
    factory_names: list[str],
    capacity: pd.DataFrame | None = None,
    compatibility: pd.DataFrame | None = None,
    route_data: pd.DataFrame | None = None,
) -> tuple[dict, pd.DataFrame, pd.DataFrame]:
    """Recalculate the allocation for any of the five listed factories.

    The default objective uses postal-area-centroid Haversine distances.
    Optional road/freight/transit inputs are applied only when supplied and
    complete for the current and proposed product/factory lanes. Unknown
    capacity, staffing, equipment or compatibility never implies feasibility.
    """
    required = {
        "Product Name", "Current Factory", "Order Lines", "Unique Orders", "Units",
        "Sales", "Gross Profit", "Cost",
    }
    for factory in factory_names:
        required.add(DISTANCE_COLUMN.format(factory=factory))
        required.add(TOTAL_DISTANCE_COLUMN.format(factory=factory))
    _require_columns(distance_matrix, required, "Distance matrix")

    data = distance_matrix.copy()
    numeric_required = ["Order Lines", "Unique Orders", "Units", "Sales", "Gross Profit", "Cost"]
    numeric_required += [DISTANCE_COLUMN.format(factory=f) for f in factory_names]
    numeric_required += [TOTAL_DISTANCE_COLUMN.format(factory=f) for f in factory_names]
    for column in numeric_required:
        data[column] = pd.to_numeric(data[column], errors="coerce")
        if data[column].isna().any() or not np.isfinite(data[column].to_numpy(dtype=float)).all():
            raise ValueError(f"Distance matrix column {column!r} contains missing or non-finite values.")
    if (data[["Order Lines", "Unique Orders", "Units"]] < 0).any().any():
        raise ValueError("Order-line, order and unit counts cannot be negative.")
    distance_cols = (
        [DISTANCE_COLUMN.format(factory=f) for f in factory_names]
        + [TOTAL_DISTANCE_COLUMN.format(factory=f) for f in factory_names]
    )
    if (data[distance_cols] < 0).any().any():
        raise ValueError("Distance values cannot be negative.")
    if data["Product Name"].duplicated().any():
        raise ValueError("Product Name must be unique in the product-factory matrix.")
    if set(data["Current Factory"]) - set(factory_names):
        raise ValueError("Current assignments contain a factory not found in factory locations.")
    if set(assignments) != set(data["Product Name"]):
        missing = set(data["Product Name"]) - set(assignments)
        extra = set(assignments) - set(data["Product Name"])
        raise ValueError(f"Assignments must cover all products. Missing={sorted(missing)}, extra={sorted(extra)}")
    invalid = set(assignments.values()) - set(factory_names)
    if invalid:
        raise ValueError(f"Unknown factory choices: {sorted(invalid)}")

    data["Scenario Factory"] = data["Product Name"].map(assignments)
    data["Current Total Distance (km)"] = data.apply(
        lambda r: float(r[TOTAL_DISTANCE_COLUMN.format(factory=r["Current Factory"])]), axis=1
    )
    data["Scenario Total Distance (km)"] = data.apply(
        lambda r: float(r[TOTAL_DISTANCE_COLUMN.format(factory=r["Scenario Factory"])]), axis=1
    )
    data["Current Avg Distance (km)"] = data.apply(
        lambda r: float(r[DISTANCE_COLUMN.format(factory=r["Current Factory"])]), axis=1
    )
    data["Scenario Avg Distance (km)"] = data.apply(
        lambda r: float(r[DISTANCE_COLUMN.format(factory=r["Scenario Factory"])]), axis=1
    )
    data["Estimated Distance Change (km)"] = (
        data["Current Total Distance (km)"] - data["Scenario Total Distance (km)"]
    )
    data["Change per Order Line (km)"] = (
        data["Current Avg Distance (km)"] - data["Scenario Avg Distance (km)"]
    )

    base_total = float(data["Current Total Distance (km)"].sum())
    proposed_total = float(data["Scenario Total Distance (km)"].sum())
    saved = base_total - proposed_total
    line_count = float(data["Order Lines"].sum())
    moved = data[data["Scenario Factory"] != data["Current Factory"]]

    # Workload is explicitly labelled as order-line count, not unique orders.
    workload = pd.DataFrame({"Factory": factory_names})
    current = data.groupby("Current Factory").agg(
        Current_Order_Lines=("Order Lines", "sum"), Current_Units=("Units", "sum")
    )
    proposed = data.groupby("Scenario Factory").agg(
        Scenario_Order_Lines=("Order Lines", "sum"), Scenario_Units=("Units", "sum")
    )
    workload = workload.join(current, on="Factory").join(proposed, on="Factory").fillna(0)
    workload["Order_Line_Change"] = workload["Scenario_Order_Lines"] - workload["Current_Order_Lines"]
    workload["Unit_Change"] = workload["Scenario_Units"] - workload["Current_Units"]

    # Capacity comparisons are meaningful only when the supplied planning
    # horizon is explicitly confirmed as aligned with the source workload.
    if capacity is not None and not capacity.empty:
        _require_columns(
            capacity,
            {"Factory", "Available_Capacity_Units", "Capacity_Period", "Planning_Period_Aligned",
             "Equipment_Status", "Staffing_Status", "Production_Capability_Confirmed"},
            "Capacity input",
        )
        cap = capacity.copy()
        if cap["Factory"].duplicated().any():
            raise ValueError("Capacity input must contain exactly one row per factory.")
        cap["Available_Capacity_Units"] = pd.to_numeric(
            cap["Available_Capacity_Units"], errors="coerce"
        ).astype(float)
        if (cap["Available_Capacity_Units"].dropna() < 0).any():
            raise ValueError("Available capacity cannot be negative.")
        if "Available_Staff_Hours" in cap.columns:
            cap["Available_Staff_Hours"] = pd.to_numeric(
                cap["Available_Staff_Hours"], errors="coerce"
            ).astype(float)
            if (cap["Available_Staff_Hours"].dropna() < 0).any():
                raise ValueError("Available staff hours cannot be negative.")
        keep_cols = [
            c for c in [
                "Factory", "Available_Capacity_Units", "Available_Staff_Hours",
                "Capacity_Period", "Planning_Period_Aligned", "Equipment_Status",
                "Staffing_Status", "Production_Capability_Confirmed",
            ] if c in cap.columns
        ]
        workload = workload.merge(cap[keep_cols], on="Factory", how="left")
    else:
        workload["Available_Capacity_Units"] = pd.NA
    workload["Available_Capacity_Units"] = pd.to_numeric(
        workload["Available_Capacity_Units"], errors="coerce"
    ).astype(float)
    if "Planning_Period_Aligned" in workload.columns and "Capacity_Period" in workload.columns:
        period_values = workload["Capacity_Period"].astype("string").fillna("").str.strip()
        one_shared_period = period_values.ne("").all() and period_values.nunique() == 1
        user_confirmed_alignment = workload["Planning_Period_Aligned"].fillna("Unknown").astype(str).str.strip().str.lower().isin(
            {"yes", "true", "1", "aligned"}
        )
        period_aligned = user_confirmed_alignment & bool(one_shared_period)
    else:
        period_aligned = pd.Series(False, index=workload.index)

    workload["Capacity_Status"] = "Unknown - capacity or planning-period alignment not confirmed"
    known_cap = workload["Available_Capacity_Units"].notna() & period_aligned
    workload.loc[
        known_cap & (workload["Scenario_Units"] > workload["Available_Capacity_Units"]),
        "Capacity_Status",
    ] = "Over stated capacity"
    workload.loc[
        known_cap & (workload["Scenario_Units"] <= workload["Available_Capacity_Units"]),
        "Capacity_Status",
    ] = "Within stated capacity"
    if "Available_Staff_Hours" in workload.columns:
        workload["Available_Staff_Hours"] = pd.to_numeric(
            workload["Available_Staff_Hours"], errors="coerce"
        ).astype(float)

    # Selected product/factory compatibility must be expressly confirmed.
    selected = data[[
        "Product Name", "Current Factory", "Scenario Factory", "Order Lines",
        "Unique Orders", "Units", "Sales", "Gross Profit", "Cost",
        "Current Avg Distance (km)", "Scenario Avg Distance (km)",
        "Estimated Distance Change (km)", "Change per Order Line (km)",
    ]].copy()
    selected["Compatibility_Status"] = "Unknown - compatibility not supplied"
    if compatibility is not None and not compatibility.empty:
        _require_columns(
            compatibility,
            {"Product Name", "Factory", "Compatible", "Equipment_Compatible", "Production_Capability_Confirmed"},
            "Compatibility input",
        )
        comp = compatibility.copy()
        if comp[["Product Name", "Factory"]].duplicated().any():
            raise ValueError("Compatibility input must contain one row per product-factory pair.")
        comp["Compatible"] = comp["Compatible"].fillna("Unknown").astype(str).str.strip().str.lower()
        if "Required_Staff_Hours" in comp.columns:
            comp["Required_Staff_Hours"] = pd.to_numeric(
                comp["Required_Staff_Hours"], errors="coerce"
            )
            if (comp["Required_Staff_Hours"].dropna() < 0).any():
                raise ValueError("Required staff hours cannot be negative.")
        key = comp.set_index(["Product Name", "Factory"])
        lookup = key["Compatible"].to_dict()
        values = [
            lookup.get((r["Product Name"], r["Scenario Factory"]), "unknown")
            for _, r in selected.iterrows()
        ]
        selected["Compatibility_Status"] = [
            "Confirmed compatible" if v in {"yes", "true", "1", "compatible"}
            else "Not compatible" if v in {"no", "false", "0", "incompatible"}
            else "Unknown - not verified"
            for v in values
        ]
        for input_col, output_col in [
            ("Required_Staff_Hours", "Required_Staff_Hours"),
            ("Equipment_Compatible", "Equipment_Compatibility_Status"),
            ("Production_Capability_Confirmed", "Product_Capability_Status"),
        ]:
            if input_col in key.columns:
                extra = key[input_col].to_dict()
                selected[output_col] = [
                    extra.get((r["Product Name"], r["Scenario Factory"]))
                    for _, r in selected.iterrows()
                ]

    facility_readiness_known = True
    facility_readiness_ok = True
    if "Required_Staff_Hours" in selected.columns:
        selected["Required_Staff_Hours"] = pd.to_numeric(
            selected["Required_Staff_Hours"], errors="coerce"
        )
        staff_requirements_complete = bool(selected["Required_Staff_Hours"].notna().all())
        staff_req = selected.groupby("Scenario Factory")["Required_Staff_Hours"].sum(min_count=1)
        workload["Required_Staff_Hours"] = workload["Factory"].map(staff_req)
        if "Available_Staff_Hours" in workload.columns:
            staff_known = (
                workload["Required_Staff_Hours"].notna()
                & workload["Available_Staff_Hours"].notna()
                & period_aligned
                & staff_requirements_complete
            )
            workload["Staffing_Capacity_Status"] = "Unknown - staff hours or planning-period alignment missing"
            workload.loc[
                staff_known & (workload["Required_Staff_Hours"] > workload["Available_Staff_Hours"]),
                "Staffing_Capacity_Status",
            ] = "Over stated staff hours"
            workload.loc[
                staff_known & (workload["Required_Staff_Hours"] <= workload["Available_Staff_Hours"]),
                "Staffing_Capacity_Status",
            ] = "Within stated staff hours"

    metrics = {
        "current_straight_line_distance_km": base_total,
        "scenario_straight_line_distance_km": proposed_total,
        "estimated_straight_line_distance_saved_km": saved,
        "straight_line_distance_reduction_pct": (saved / base_total * 100) if base_total else 0.0,
        "moved_products": int(len(moved)),
        "moved_order_lines": int(moved["Order Lines"].sum()),
        "moved_product_unique_orders_sum": int(moved["Unique Orders"].sum()),
        "moved_units": int(moved["Units"].sum()),
        "total_order_lines": int(line_count),
        "route_data_applied": False,
    }

    # Optional lane data is applied only if all relevant current and selected
    # product/factory pairs have a valid value. Never use the Haversine value
    # as a silent substitute for road distance or carrier data.
    if route_data is not None and not route_data.empty:
        _require_columns(route_data, {"Product Name", "Factory"}, "Route input")
        route = route_data.copy()
        if route[["Product Name", "Factory"]].duplicated().any():
            raise ValueError("Route input must have one row per product-factory pair.")
        weights = data["Order Lines"].astype(float).to_numpy()

        if "Average Road Distance (km)" in route.columns:
            route["Average Road Distance (km)"] = pd.to_numeric(route["Average Road Distance (km)"], errors="coerce")
            if (route["Average Road Distance (km)"].dropna() <= 0).any():
                raise ValueError("Average road distance must be greater than zero when supplied.")
            lookup = route.set_index(["Product Name", "Factory"])["Average Road Distance (km)"].to_dict()
            current_values = [lookup.get((r["Product Name"], r["Current Factory"])) for _, r in data.iterrows()]
            proposed_values = [lookup.get((r["Product Name"], r["Scenario Factory"])) for _, r in data.iterrows()]
            if all(pd.notna(v) and float(v) > 0 for v in current_values + proposed_values):
                current_total = float(np.dot(np.asarray(current_values, dtype=float), weights))
                proposed_total = float(np.dot(np.asarray(proposed_values, dtype=float), weights))
                metrics.update({
                    "current_road_distance_km": current_total,
                    "scenario_road_distance_km": proposed_total,
                    "road_distance_saved_km": current_total - proposed_total,
                    "route_data_applied": True,
                    "road_distance_applied": True,
                })
                selected["Scenario Road Distance (km)"] = proposed_values
            elif route["Average Road Distance (km)"].notna().any():
                metrics["route_data_note"] = "Road-distance input must cover every current and selected product-factory lane; centroid estimates retained."

        freight_field = "Average Freight Cost per Order Line"
        if freight_field in route.columns:
            route[freight_field] = pd.to_numeric(route[freight_field], errors="coerce")
            if (route[freight_field].dropna() < 0).any():
                raise ValueError("Freight cost cannot be negative.")
            lookup = route.set_index(["Product Name", "Factory"])[freight_field].to_dict()
            current_values = [lookup.get((r["Product Name"], r["Current Factory"])) for _, r in data.iterrows()]
            proposed_values = [lookup.get((r["Product Name"], r["Scenario Factory"])) for _, r in data.iterrows()]
            currency_ok = False
            if "Freight Currency" in route.columns:
                currency_lookup = route.set_index(["Product Name", "Factory"])["Freight Currency"].to_dict()
                currencies = [currency_lookup.get((r["Product Name"], f)) for _, r in data.iterrows() for f in (r["Current Factory"], r["Scenario Factory"])]
                normalized_currencies = [str(v).strip().upper() for v in currencies if pd.notna(v) and str(v).strip()]
                currency_ok = len(normalized_currencies) == len(currencies) and len(set(normalized_currencies)) == 1
            if all(pd.notna(v) and float(v) >= 0 for v in current_values + proposed_values) and currency_ok:
                current_total = float(np.dot(np.asarray(current_values, dtype=float), weights))
                proposed_total = float(np.dot(np.asarray(proposed_values, dtype=float), weights))
                metrics["current_freight_cost"] = current_total
                metrics["scenario_freight_cost"] = proposed_total
                metrics["freight_cost_change"] = current_total - proposed_total
                metrics["freight_currency"] = normalized_currencies[0]
                metrics["freight_cost_applied"] = True
            elif route[freight_field].notna().any():
                metrics["freight_cost_note"] = "Freight cost needs complete current/selected lanes and one explicit currency."

        transit_field = "Average Transit Time (days)"
        if transit_field in route.columns:
            route[transit_field] = pd.to_numeric(route[transit_field], errors="coerce")
            if (route[transit_field].dropna() < 0).any():
                raise ValueError("Transit time cannot be negative.")
            lookup = route.set_index(["Product Name", "Factory"])[transit_field].to_dict()
            current_values = [lookup.get((r["Product Name"], r["Current Factory"])) for _, r in data.iterrows()]
            proposed_values = [lookup.get((r["Product Name"], r["Scenario Factory"])) for _, r in data.iterrows()]
            service_ok = False
            if "Service Level" in route.columns:
                service_lookup = route.set_index(["Product Name", "Factory"])["Service Level"].to_dict()
                services = [service_lookup.get((r["Product Name"], f)) for _, r in data.iterrows() for f in (r["Current Factory"], r["Scenario Factory"])]
                normalized_services = [str(v).strip().lower() for v in services if pd.notna(v) and str(v).strip()]
                service_ok = len(normalized_services) == len(services) and len(set(normalized_services)) == 1
            if all(pd.notna(v) and float(v) >= 0 for v in current_values + proposed_values) and service_ok:
                current_total = float(np.dot(np.asarray(current_values, dtype=float), weights))
                proposed_total = float(np.dot(np.asarray(proposed_values, dtype=float), weights))
                metrics["current_weighted_transit_days"] = current_total / line_count if line_count else 0
                metrics["scenario_weighted_transit_days"] = proposed_total / line_count if line_count else 0
                metrics["transit_time_change_days"] = metrics["current_weighted_transit_days"] - metrics["scenario_weighted_transit_days"]
                metrics["transit_time_applied"] = True
            elif route[transit_field].notna().any():
                metrics["transit_time_note"] = "Transit times need complete current/selected lanes and one consistent service level."


    capacity_known_all = bool(workload["Available_Capacity_Units"].notna().all() and period_aligned.all())
    no_capacity_breach = not workload["Capacity_Status"].eq("Over stated capacity").any()
    compat_known_all = selected["Compatibility_Status"].eq("Confirmed compatible").all()
    no_compat_fail = not selected["Compatibility_Status"].eq("Not compatible").any()

    for status_col in ["Equipment_Compatibility_Status", "Product_Capability_Status"]:
        if status_col in selected.columns:
            normalized = selected[status_col].fillna("unknown").astype(str).str.strip().str.lower()
            if normalized.isin({"no", "false", "0", "not compatible", "not confirmed"}).any():
                no_compat_fail = False
            if not normalized.isin({"yes", "true", "1", "ready", "confirmed", "compatible"}).all():
                compat_known_all = False

    status_cols = [
        c for c in ["Equipment_Status", "Staffing_Status", "Production_Capability_Confirmed"]
        if c in workload.columns
    ]
    if "Staffing_Capacity_Status" in workload.columns:
        if not workload["Staffing_Capacity_Status"].eq("Within stated staff hours").all():
            facility_readiness_known = False
        if workload["Staffing_Capacity_Status"].eq("Over stated staff hours").any():
            facility_readiness_ok = False

    for column in status_cols:
        normalized = workload[column].fillna("unknown").astype(str).str.strip().str.lower()
        facility_readiness_known = facility_readiness_known and normalized.isin(
            {"ready", "yes", "confirmed", "available"}
        ).all()
        facility_readiness_ok = facility_readiness_ok and not normalized.isin(
            {"not ready", "no", "unavailable", "failed"}
        ).any()

    if not no_capacity_breach or not no_compat_fail or not facility_readiness_ok:
        feasibility = "Fails one or more supplied constraint checks"
    elif capacity_known_all and compat_known_all and facility_readiness_known:
        feasibility = "Passes supplied checks only; inventory, MOQ, quality and service sign-off still required"
    else:
        feasibility = "Not validated - capacity, staffing, equipment or product compatibility is incomplete"
    metrics["operational_screen_status"] = feasibility
    metrics["capacity_inputs_complete"] = bool(capacity_known_all)
    metrics["compatibility_inputs_complete"] = bool(compat_known_all)
    metrics["facility_readiness_inputs_complete"] = bool(facility_readiness_known)

    # Conservation checks are mandatory: moving products cannot create or lose demand.
    if int(workload["Current_Order_Lines"].sum()) != int(data["Order Lines"].sum()):
        raise AssertionError("Current factory order-line workload does not reconcile.")
    if int(workload["Scenario_Order_Lines"].sum()) != int(data["Order Lines"].sum()):
        raise AssertionError("Scenario factory order-line workload does not reconcile.")
    if int(workload["Current_Units"].sum()) != int(data["Units"].sum()):
        raise AssertionError("Current factory unit workload does not reconcile.")
    if int(workload["Scenario_Units"].sum()) != int(data["Units"].sum()):
        raise AssertionError("Scenario factory unit workload does not reconcile.")

    return metrics, workload, selected
