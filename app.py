from pathlib import Path
import sys

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "processed"
sys.path.insert(0, str(ROOT))
from src.scenario_simulator import calculate_scenario  # noqa: E402
from src.ui_inputs import prepare_text_columns  # noqa: E402

st.set_page_config(page_title="Nassau Candy | Allocation Simulator", page_icon="🍫", layout="wide")
st.markdown(
    """<style>
    .block-container{padding-top:1.6rem;padding-bottom:2.6rem}
    [data-testid="stMetric"]{border:1px solid rgba(128,128,128,.22);border-radius:12px;padding:12px 14px}
    </style>""",
    unsafe_allow_html=True,
)

@st.cache_data
def load_csv(name: str) -> pd.DataFrame:
    path = DATA / name
    if not path.exists():
        raise FileNotFoundError(f"Required project file is missing: {name}")
    return pd.read_csv(path)

try:
    matrix = load_csv("product_factory_distance_matrix.csv")
    cluster_profile = load_csv("customer_cluster_profile.csv")
    date_quality = load_csv("date_quality_summary.csv")
    geo_coverage = load_csv("geocoding_coverage.csv")
    project_summary = load_csv("recalculated_project_summary.csv")
    capacity_template = load_csv("factory_capacity_template.csv")
    compatibility_template = load_csv("product_factory_compatibility_template.csv")
    route_template = load_csv("road_freight_transit_template.csv")
except Exception as exc:
    st.error(str(exc))
    st.stop()

# CSV columns containing only blanks are inferred by pandas as float64.
# Normalize intended text inputs before passing them to Streamlit data editors.
capacity_template = prepare_text_columns(capacity_template, ["Capacity_Period"])
compatibility_template = prepare_text_columns(
    compatibility_template, ["Required_Equipment", "Validation_Source"]
)
route_template = prepare_text_columns(
    route_template,
    ["Freight Currency", "Service Level", "Source / Carrier Quote", "Quote Date"],
)

FACTORIES = [
    "Lot's O' Nuts", "Wicked Choccy's", "Sugar Shack", "Secret Factory", "The Other Factory"
]
PRODUCTS = matrix["Product Name"].tolist()
CURRENT = dict(zip(matrix["Product Name"], matrix["Current Factory"]))
NEAREST = dict(zip(matrix["Product Name"], matrix["Best Geographic Factory"]))
REFERENCE = CURRENT.copy()
for product in [
    "Wonka Bar -Scrumdiddlyumptious",
    "Wonka Bar - Nutty Crunch Surprise",
    "Wonka Bar - Fudge Mallows",
]:
    if product in REFERENCE:
        REFERENCE[product] = "Secret Factory"

st.title("🍫 Nassau Candy Distributor")
st.subheader("Factory Reallocation & Shipping Optimization Recommendation System")
st.caption("Unified Mentor · Supply Chain Analytics · Interactive decision-support prototype")
st.info(
    "All 15 products can be assigned to any of the five factories. Built-in distances are "
    "order-line-weighted ZIP/FSA-centroid Haversine estimates—not road distances, freight costs or delivery times."
)

sim_tab, ops_tab, product_tab, quality_tab, method_tab = st.tabs([
    "Interactive simulator", "Operational inputs & validation", "Product × factory analysis",
    "Data quality & customer segments", "Methodology & sources"
])

# Render editable operational tables before scenario calculation on every rerun.
with ops_tab:
    st.markdown("### Factory capacity, staffing and readiness")
    st.write(
        "The source project has no verified factory capacities, equipment availability, staffing or "
        "production-capability data. Fill these fields only from an authoritative operations source. "
        "Capacity and staff hours must be aligned to the same planning horizon as the workload; confirm that explicitly."
    )
    capacity = st.data_editor(
        capacity_template, key="factory_capacity_editor", hide_index=True,
        use_container_width=True, num_rows="fixed",
        column_config={
            "Available_Capacity_Units": st.column_config.NumberColumn("Available capacity (units)", min_value=0, step=1),
            "Available_Staff_Hours": st.column_config.NumberColumn("Available staff hours", min_value=0, step=1),
            "Capacity_Period": st.column_config.TextColumn("Capacity period / horizon"),
            "Planning_Period_Aligned": st.column_config.SelectboxColumn("Aligned to data period?", options=["Unknown", "Yes", "No"], required=True),
            "Equipment_Status": st.column_config.SelectboxColumn("Equipment readiness", options=["Unknown", "Ready", "Not ready"], required=True),
            "Staffing_Status": st.column_config.SelectboxColumn("Staffing readiness", options=["Unknown", "Ready", "Not ready"], required=True),
            "Production_Capability_Confirmed": st.column_config.SelectboxColumn("Factory capability confirmed", options=["Unknown", "Yes", "No"], required=True),
        },
    )
    st.download_button("Download edited factory-capacity inputs", capacity.to_csv(index=False).encode(),
                       "nassau_factory_capacity_inputs.csv", "text/csv")

    st.markdown("### Product-factory compatibility (15 × 5 = 75 combinations)")
    st.write("Confirm product compatibility, equipment availability and product capability for each factory-product pair.")
    compatibility = st.data_editor(
        compatibility_template, key="product_factory_compatibility_editor", hide_index=True,
        use_container_width=True, num_rows="fixed",
        column_config={
            "Compatible": st.column_config.SelectboxColumn("Product compatible?", options=["Unknown", "Yes", "No"], required=True),
            "Required_Staff_Hours": st.column_config.NumberColumn("Required staff hours", min_value=0, step=0.5),
            "Equipment_Compatible": st.column_config.SelectboxColumn("Required equipment available?", options=["Unknown", "Yes", "No"], required=True),
            "Production_Capability_Confirmed": st.column_config.SelectboxColumn("Product capability confirmed?", options=["Unknown", "Yes", "No"], required=True),
            "Required_Equipment": st.column_config.TextColumn("Required equipment (optional)"),
            "Validation_Source": st.column_config.TextColumn("Validation source / reference"),
        },
    )
    st.download_button("Download edited compatibility inputs", compatibility.to_csv(index=False).encode(),
                       "nassau_product_factory_compatibility.csv", "text/csv")

    st.markdown("### Optional road distance, freight cost and transit time (75 lanes)")
    st.write(
        "Enter or upload verified data for each product/factory lane. Road, cost and time values are used "
        "only when complete for all current and selected lanes. No synthetic values are supplied."
    )
    route = st.data_editor(
        route_template, key="route_data_editor", hide_index=True,
        use_container_width=True, num_rows="fixed",
        column_config={
            "Average Road Distance (km)": st.column_config.NumberColumn("Average road distance (km)", min_value=0, step=1),
            "Average Freight Cost per Order Line": st.column_config.NumberColumn("Freight cost per order line", min_value=0, step=0.01),
            "Freight Currency": st.column_config.TextColumn("Freight currency (e.g. USD)"),
            "Average Transit Time (days)": st.column_config.NumberColumn("Transit time (days)", min_value=0, step=0.1),
            "Service Level": st.column_config.TextColumn("Service level (must be consistent)"),
            "Source / Carrier Quote": st.column_config.TextColumn("Source / carrier quote"),
            "Quote Date": st.column_config.TextColumn("Quote date (YYYY-MM-DD)"),
        },
    )
    st.download_button("Download road / freight / transit template", route.to_csv(index=False).encode(),
                       "nassau_road_freight_transit_inputs.csv", "text/csv")
    st.caption("Specify currency, service level, quote date, route source and planning horizon in the source/quote fields.")

    with st.expander("Upload completed CSV inputs instead of editing the tables"):
        cap_file = st.file_uploader("Factory-capacity CSV", type="csv", key="cap_upload")
        compat_file = st.file_uploader("Product-factory compatibility CSV", type="csv", key="compat_upload")
        route_file = st.file_uploader("Road / freight / transit CSV", type="csv", key="route_upload")
        if cap_file is not None:
            try:
                capacity = pd.read_csv(cap_file)
                st.success("Uploaded capacity data will be used for this session.")
            except Exception as exc:
                st.error(f"Capacity CSV error: {exc}")
        if compat_file is not None:
            try:
                compatibility = pd.read_csv(compat_file)
                st.success("Uploaded compatibility data will be used for this session.")
            except Exception as exc:
                st.error(f"Compatibility CSV error: {exc}")
        if route_file is not None:
            try:
                route = pd.read_csv(route_file)
                st.success("Uploaded route data will be used for this session.")
            except Exception as exc:
                st.error(f"Route CSV error: {exc}")

with sim_tab:
    st.markdown("### Assign any product to any factory")
    st.caption("Use the factory dropdown in the Scenario Factory column. All five factories are available for all 15 products.")
    p1, p2, p3 = st.columns(3)
    with p1:
        if st.button("Reset to current assignments", use_container_width=True):
            st.session_state["allocation_preset"] = "current"
            st.session_state.pop("allocation_editor", None)
            st.rerun()
    with p2:
        if st.button("Load three-product reference scenario", use_container_width=True):
            st.session_state["allocation_preset"] = "reference"
            st.session_state.pop("allocation_editor", None)
            st.rerun()
    with p3:
        if st.button("Set all products to nearest factory", use_container_width=True):
            st.session_state["allocation_preset"] = "nearest"
            st.session_state.pop("allocation_editor", None)
            st.rerun()

    preset = st.session_state.get("allocation_preset", "current")
    defaults = CURRENT if preset == "current" else REFERENCE if preset == "reference" else NEAREST
    input_assignments = pd.DataFrame({
        "Product Name": PRODUCTS,
        "Current Factory": [CURRENT[p] for p in PRODUCTS],
        "Scenario Factory": [defaults[p] for p in PRODUCTS],
        "Order Lines": matrix["Order Lines"].astype(int),
        "Units": matrix["Units"].astype(int),
    })
    edited = st.data_editor(
        input_assignments, key="allocation_editor", hide_index=True, use_container_width=True,
        num_rows="fixed", disabled=["Product Name", "Current Factory", "Order Lines", "Units"],
        column_config={
            "Scenario Factory": st.column_config.SelectboxColumn(
                "Choose proposed factory", options=FACTORIES, required=True,
                help="All five factories can be selected for each product.",
            )
        },
    )
    assignments = dict(zip(edited["Product Name"], edited["Scenario Factory"]))

    route_has_values = any(
        c in route.columns and route[c].notna().any()
        for c in ["Average Road Distance (km)", "Average Freight Cost per Order Line", "Average Transit Time (days)"]
    )
    try:
        metrics, workload, product_results = calculate_scenario(
            matrix, assignments, FACTORIES,
            capacity=capacity,
            compatibility=compatibility,
            route_data=route if route_has_values else None,
        )
    except Exception as exc:
        st.error(f"Scenario validation failed: {exc}")
        st.stop()

    st.markdown("### Recalculated scenario")
    saved = metrics["estimated_straight_line_distance_saved_km"]
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Current centroid distance", f"{metrics['current_straight_line_distance_km']:,.0f} km")
    m2.metric("Selected centroid distance", f"{metrics['scenario_straight_line_distance_km']:,.0f} km")
    m3.metric(
        "Estimated distance saving" if saved >= 0 else "Estimated distance increase",
        f"{abs(saved):,.0f} km",
        delta=f"{metrics['straight_line_distance_reduction_pct']:+.2f}%",
    )
    m4.metric("Products moved", f"{metrics['moved_products']} / 15")
    m5, m6, m7 = st.columns(3)
    m5.metric("Order-line records moved", f"{metrics['moved_order_lines']:,}")
    m6.metric("Units moved", f"{metrics['moved_units']:,}")
    m7.metric("Product assignments", f"{len(assignments)} / 15")

    st.plotly_chart(
        px.bar(pd.DataFrame({
            "Scenario": ["Current", "Selected"],
            "Centroid Haversine distance (km)": [metrics["current_straight_line_distance_km"], metrics["scenario_straight_line_distance_km"]],
        }), x="Scenario", y="Centroid Haversine distance (km)", text_auto=",.0f",
             title="Current vs selected allocation — geographic estimate"),
        use_container_width=True,
    )
    st.markdown("#### Product-level effect")
    product_view = product_results[[
        "Product Name", "Current Factory", "Scenario Factory", "Order Lines", "Units",
        "Current Avg Distance (km)", "Scenario Avg Distance (km)",
        "Estimated Distance Change (km)", "Compatibility_Status",
    ]].copy()
    st.dataframe(product_view.style.format({
        "Current Avg Distance (km)": "{:.1f}", "Scenario Avg Distance (km)": "{:.1f}",
        "Estimated Distance Change (km)": "{:+,.0f}",
    }), use_container_width=True, hide_index=True)
    st.caption("Positive distance change means a shorter estimate; negative means a longer estimate for the product's customer mix.")

    st.markdown("#### Factory workload")
    workload_chart = workload.melt(
        id_vars="Factory", value_vars=["Current_Units", "Scenario_Units"],
        var_name="Scenario", value_name="Units",
    )
    workload_chart["Scenario"] = workload_chart["Scenario"].map({"Current_Units": "Current", "Scenario_Units": "Selected"})
    st.plotly_chart(px.bar(workload_chart, x="Factory", y="Units", color="Scenario", barmode="group",
                           title="Units by factory — current vs selected"), use_container_width=True)
    st.dataframe(workload, use_container_width=True, hide_index=True)

    status = metrics["operational_screen_status"]
    if status.startswith("Fails"):
        st.error(status)
    elif status.startswith("Passes"):
        st.success(status)
    else:
        st.warning(status)
    st.warning("A passing screen is not operational approval. Verify inventory, MOQ, quality, service levels and management sign-off.")

    if metrics["road_distance_applied"] or metrics["freight_cost_applied"] or metrics["transit_time_applied"]:
        st.markdown("#### User-supplied operating estimates")
        rc = st.columns(3)
        if metrics["road_distance_applied"]:
            rc[0].metric("Road-distance saving", f"{metrics['road_distance_saved_km']:,.0f} km")
        else:
            rc[0].metric("Road-distance saving", "Not available")
        if metrics["freight_cost_applied"]:
            rc[1].metric("Freight cost reduction", f"{metrics['freight_currency']} {metrics['freight_cost_change']:,.2f}")
        else:
            rc[1].metric("Freight cost", "Not available")
        if metrics["transit_time_applied"]:
            rc[2].metric("Weighted transit-time reduction", f"{metrics['transit_time_change_days']:+.2f} days")
        else:
            rc[2].metric("Transit-time change", "Not available")
        st.caption("These values are derived only from user-supplied route/carrier data, not from the source order file.")
    else:
        st.info("Road distance, carrier cost and transit time remain unavailable until verified lane data is supplied for the relevant product/factory pairs.")

    st.download_button("Download selected product-allocation results", product_results.to_csv(index=False).encode(),
                       "nassau_selected_factory_allocation_results.csv", "text/csv")

with product_tab:
    st.markdown("### Distance comparison across all five factories")
    product = st.selectbox("Choose a product", PRODUCTS)
    row = matrix.loc[matrix["Product Name"].eq(product)].iloc[0]
    compare = pd.DataFrame({
        "Factory": FACTORIES,
        "Average centroid distance (km)": [float(row[f"Avg Distance - {factory} (km)"]) for factory in FACTORIES],
        "Total order-line distance (km)": [float(row[f"Total Distance - {factory} (km)"]) for factory in FACTORIES],
    })
    st.plotly_chart(px.bar(compare, x="Factory", y="Average centroid distance (km)", text_auto=".0f",
                           title=f"{product}: average distance to each factory"), use_container_width=True)
    st.dataframe(matrix, use_container_width=True, hide_index=True)
    st.caption("Product-level aggregates only; customer names, IDs, addresses, postal codes and row-level coordinates are excluded.")

with quality_tab:
    st.markdown("### Date-quality review")
    st.dataframe(date_quality, use_container_width=True, hide_index=True)
    st.error(
        "All 10,194 order-to-ship intervals are 904–1,642 days (mean 1,320.84 days). "
        "No lead-time model, date-based performance claim or forecast is made. No replacement dates were invented."
    )
    date_template = pd.DataFrame(columns=["Row ID", "Verified Order Date (YYYY-MM-DD)", "Verified Ship Date (YYYY-MM-DD)", "Correction Source"])
    st.download_button("Download verified-date correction template", date_template.to_csv(index=False).encode(),
                       "verified_date_correction_template.csv", "text/csv")
    st.markdown("### Geocoding coverage")
    st.dataframe(geo_coverage, use_container_width=True, hide_index=True)
    st.caption("ZIP and FSA centroid positions represent postal areas, not exact delivery addresses.")
    st.markdown("### Supplementary customer-level clustering")
    st.write("Product-level K-Means uses only 15 observations and remains exploratory. This supplementary descriptive analysis groups 5,044 customer profiles; only its aggregate profile is published.")
    c1, c2 = st.columns(2)
    c1.metric("Customer profiles", "5,044")
    c2.metric("K-Means silhouette (k=2)", f"{float(cluster_profile['Silhouette_Score_K2'].iloc[0]):.3f}")
    st.plotly_chart(px.bar(cluster_profile, x="Customer_Cluster", y="Customers", text="Customers",
                           title="Customer-level exploratory cluster sizes"), use_container_width=True)
    st.dataframe(cluster_profile, use_container_width=True, hide_index=True)
    st.caption("Features: log1p of order lines, unique orders, units, sales, gross profit and product diversity; StandardScaler; K-Means k=2, random_state=42, n_init=20. This is exploratory, not a validated customer classification policy.")

with method_tab:
    st.markdown("### Analytical workflow")
    st.markdown("""
    1. Validate 10,194 order-line records and distinguish them from 8,549 unique orders.
    2. Map 631 distinct U.S. ZIP codes and 23 Canadian three-character FSAs to postal-area centroids.
    3. Calculate Haversine distances from source location tuples to all five project-specified factories.
    4. Aggregate order-line-weighted average and total distances for every product/factory pair (15 × 5 matrix).
    5. Recalculate scenario distance and factory workload for all 15 product assignments.
    6. Apply road distance, freight, transit, capacity, staffing, equipment and product-compatibility inputs only when supplied and sufficiently complete.
    7. Keep lead-time analysis disabled until source dates are confirmed by an authoritative system.
    8. Treat product-level clustering as exploratory; provide a supplementary 5,044-customer profile segmentation.
    """)
    st.markdown("### What the data can and cannot prove")
    st.markdown("""
    - Built-in distance is a postal-centroid Haversine estimate, not road/carrier distance.
    - No actual freight rates or carrier transit times are present in the source file.
    - Factory capacities, staff, equipment and product compatibility are unknown until validated input data are supplied.
    - Source date intervals are invalid for lead-time analysis; dates are not silently corrected.
    - The all-nearest-factory preset is a theoretical geographic benchmark, not an operational recommendation.
    """)
    st.markdown("### Recalculated project summary")
    st.dataframe(project_summary, use_container_width=True, hide_index=True)
    st.markdown("### Geocoding data provenance")
    st.markdown("""
    - U.S. ZIP centroids: [ReadyAPIs curated U.S. ZIP data](https://github.com/ReadyAPIs-com/curated-us-zips).
    - Canadian FSA centroids: [bounspra/postalcodes-ca](https://github.com/bounspra/postalcodes-ca), CA.tsv postal-area centroids.
    - Factory coordinates and current product/factory assignments are project-specified inputs that still require business verification.
    """)

st.divider()
st.caption("Academic internship decision-support prototype · Geographic screening only · Validate operational and source-system inputs before implementation.")
