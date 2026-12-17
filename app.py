from pathlib import Path
import sys

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "processed"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.scenario_simulator import (  # noqa: E402
    KEEP_CURRENT, USE_BEST_GEOGRAPHIC, calculate_scenario,
)

st.set_page_config(page_title="Nassau Candy | Factory Allocation", page_icon="🍫", layout="wide")
st.markdown(
    """
    <style>
    .block-container {padding-top: 2rem; padding-bottom: 3rem;}
    [data-testid="stMetric"] {
        border: 1px solid rgba(128, 128, 128, .25);
        border-radius: 12px;
        padding: 14px 16px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

@st.cache_data
def load_csv(name: str) -> pd.DataFrame:
    path = DATA / name
    return pd.read_csv(path) if path.exists() else pd.DataFrame()

scenario = load_csv("scenario_summary.csv")
workload = load_csv("factory_workload_changes.csv")
capacity = load_csv("factory_capacity_assessment.csv")
recommendations = load_csv("top_recommendations.csv")

def metric(label: str, default=0.0):
    if scenario.empty:
        return default
    values = scenario.loc[scenario["Metric"].eq(label), "Value"]
    return float(values.iloc[0]) if not values.empty else default

def fmt_km(value):
    return f"{value:,.0f} km"

st.title("🍫 Nassau Candy Distributor")
st.subheader("Factory Reallocation & Shipping Optimization Recommendation System")
st.caption("Internship case study · Supply-chain analytics · Geographic decision support")

if scenario.empty or workload.empty or recommendations.empty:
    st.error("Required files are missing from data/processed/.")
    st.stop()

current_distance = metric("Current Total Distance (km)", None)
if current_distance is None:
    st.error("Current Total Distance (km) is missing from the scenario summary.")
    st.stop()

# Default choices reproduce the submitted scenario: move the three high-priority products.
baseline = {
    row["Product Name"]: (
        USE_BEST_GEOGRAPHIC
        if str(row.get("Recommendation_Priority", "")).startswith("High Priority")
        else KEEP_CURRENT
    )
    for _, row in recommendations.iterrows()
}

st.info(
    "All distance results are estimated straight-line distances, not road kilometres, "
    "freight-cost savings, delivery-time improvements, fuel savings or emissions reductions."
)

simulator, overview, factory_tab, recommendations_tab, methodology = st.tabs([
    "Interactive simulator", "Scenario overview", "Factory workload",
    "Product recommendations", "Method & limitations",
])

with simulator:
    st.markdown("### Build your own product-allocation scenario")
    st.write(
        "For each recommended product, choose whether to keep its current factory or "
        "move it to the best geographic alternative recorded in the analysis. Results "
        "recalculate as you change the selections."
    )
    st.caption(
        "The repository contains aggregate recommendation data, not the raw order-level dataset. "
        "Therefore, this simulator supports only the five listed products and each product's "
        "recorded best geographic alternative; it cannot calculate arbitrary factory choices."
    )

    reset_col, note_col = st.columns([1, 3])
    with reset_col:
        if st.button("↺ Reset to submitted scenario", use_container_width=True):
            for i, product in enumerate(recommendations["Product Name"]):
                st.session_state[f"allocation_{i}"] = baseline.get(product, KEEP_CURRENT)
            st.rerun()
    with note_col:
        st.caption(
            "Initial selections reproduce the submitted baseline: the first three high-priority "
            "products move, while the other two remain at their current factories."
        )

    selections = {}
    for i, row in recommendations.reset_index(drop=True).iterrows():
        product = row["Product Name"]
        key = f"allocation_{i}"
        if key not in st.session_state:
            st.session_state[key] = baseline.get(product, KEEP_CURRENT)
        name_col, choice_col, stats_col = st.columns([2.2, 1.5, 2.2])
        with name_col:
            st.markdown(f"**{product}**")
            st.caption(f"Current: {row['Current Factory']} · Alternative: {row['Best Geographic Factory']}")
        with choice_col:
            selections[product] = st.selectbox(
                "Allocation choice",
                [KEEP_CURRENT, USE_BEST_GEOGRAPHIC],
                key=key,
                label_visibility="collapsed",
            )
        with stats_col:
            st.caption(
                f"{int(row['Order_Count']):,} orders · {int(row['Units']):,} units · "
                f"{float(row['Potential Saving (km)']):,.2f} km estimated per order"
            )
        st.divider()

    try:
        result, dynamic_workload, assignments = calculate_scenario(
            recommendations, workload, current_distance, selections
        )
    except (ValueError, KeyError) as exc:
        st.error(f"Scenario calculation failed: {exc}")
        st.stop()

    st.markdown("### Your scenario results")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Estimated distance reduction", f"{result['distance_reduction_pct']:.2f}%")
    c2.metric("Estimated distance difference", fmt_km(result["estimated_distance_saved_km"]))
    c3.metric("Orders assigned to alternatives", f"{result['reassigned_orders']:,.0f}")
    c4.metric("Units reassigned", f"{result['reassigned_units']:,.0f}")

    chart_df = pd.DataFrame({
        "Allocation": ["Current", "Your scenario"],
        "Estimated straight-line distance (km)": [
            result["current_distance_km"], result["proposed_distance_km"]
        ],
    })
    fig = px.bar(
        chart_df, x="Allocation", y="Estimated straight-line distance (km)",
        text_auto=",.0f", title="Current allocation vs your scenario",
    )
    fig.update_layout(xaxis_title="", yaxis_title="Estimated kilometres")
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Product assignments")
    assignment_view = assignments[[
        "Product Name", "Current Factory", "Proposed Factory", "Scenario Assignment",
        "Order_Count", "Units", "Estimated Distance Difference (km)",
    ]].copy()
    assignment_view["Estimated Distance Difference (km)"] = assignment_view[
        "Estimated Distance Difference (km)"
    ].map(lambda x: f"{x:,.0f} km")
    st.dataframe(assignment_view, use_container_width=True, hide_index=True)

    st.markdown("#### Factory workload after your changes")
    chart_workload = dynamic_workload.melt(
        id_vars="Factory", value_vars=["Current_Units", "Scenario_Units"],
        var_name="Scenario", value_name="Assigned units",
    )
    chart_workload["Scenario"] = chart_workload["Scenario"].map({
        "Current_Units": "Current", "Scenario_Units": "Your scenario"
    })
    fig = px.bar(
        chart_workload, x="Factory", y="Assigned units", color="Scenario",
        barmode="group", title="Factory workload: current vs your scenario",
    )
    fig.update_layout(xaxis_title="", yaxis_title="Units")
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(
        dynamic_workload.rename(columns={
            "Current_Orders": "Current orders", "Current_Units": "Current units",
            "Scenario_Orders": "Scenario orders", "Scenario_Units": "Scenario units",
        }),
        use_container_width=True, hide_index=True,
    )

    if abs(result["estimated_distance_saved_km"] - metric("Total Distance Saved (km)")) < 0.01:
        st.success("Your selections reproduce the submitted baseline scenario.")
    st.warning(
        "This is a geographic what-if screen, not an approved factory plan. Actual capacity "
        "is missing for all five factories. Verify production capability, equipment, staffing, "
        "product compatibility, inventory, transport rates and service constraints before use."
    )

with overview:
    st.markdown("### Submitted controlled-scenario outcomes")
    left, right = st.columns([1.15, 1])
    with left:
        outcomes = pd.DataFrame({
            "Outcome": ["Lower estimated distance", "Higher estimated distance", "Retain current factory"],
            "Records": [
                metric("Records Benefiting"),
                metric("Records with Increased Distance"),
                metric("Records Retaining Current Factory"),
            ],
        })
        fig = px.bar(outcomes, x="Outcome", y="Records", color="Outcome", text="Records", title="Order-line outcomes")
        fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Order-line records")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        distance = pd.DataFrame({
            "Allocation": ["Current", "Submitted proposal"],
            "Estimated distance (km)": [
                metric("Current Total Distance (km)"), metric("Proposed Total Distance (km)")
            ],
        })
        fig = px.bar(distance, x="Allocation", y="Estimated distance (km)", text_auto=",.0f",
                     title="Submitted aggregate estimate")
        st.plotly_chart(fig, use_container_width=True)
    a, b = st.columns(2)
    a.metric("Scenario coverage", f"{metric('Reassignment Coverage (%)'):.2f}%")
    b.metric("Records benefiting (% of full dataset)", f"{metric('Records Benefiting (%)'):.2f}%")
    st.caption(
        "The submitted scenario has 1,932 records with increased estimated distance. "
        "These are original scenario figures, not the interactive selections above."
    )

with factory_tab:
    st.markdown("### Submitted scenario: current vs proposed factory workload")
    chart_data = workload.melt(
        id_vars="Factory", value_vars=["Current_Units", "Proposed_Units"],
        var_name="Scenario", value_name="Assigned units",
    )
    chart_data["Scenario"] = chart_data["Scenario"].map({
        "Current_Units": "Current", "Proposed_Units": "Submitted proposal"
    })
    fig = px.bar(chart_data, x="Factory", y="Assigned units", color="Scenario",
                 barmode="group", title="Assigned units by factory")
    fig.update_layout(xaxis_title="", yaxis_title="Units")
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(workload, use_container_width=True, hide_index=True)
    if not capacity.empty:
        st.markdown("### Capacity validation")
        st.dataframe(capacity, use_container_width=True, hide_index=True)
        st.warning(
            "Actual capacity is unavailable for all five factories. The proposed workload "
            "cannot be treated as operationally feasible."
        )

with recommendations_tab:
    st.markdown("### Geographic screening recommendations")
    columns = [
        "Final_Rank", "Product Name", "Current Factory", "Best Geographic Factory",
        "Improvement (%)", "Potential Saving (km)", "Order_Count", "Units",
        "Recommendation_Priority",
    ]
    view = recommendations[[c for c in columns if c in recommendations.columns]].copy()
    if "Improvement (%)" in view:
        view["Improvement (%)"] = view["Improvement (%)"].map(lambda x: f"{x:.2f}%")
    if "Potential Saving (km)" in view:
        view["Potential Saving (km)"] = view["Potential Saving (km)"].map(lambda x: f"{x:,.2f} km")
    st.dataframe(view, use_container_width=True, hide_index=True)
    st.caption(
        "Rankings are screening recommendations based on project-defined inputs. "
        "Factory capacity, product compatibility and freight costs must be verified."
    )

with methodology:
    st.markdown("### Analytical approach")
    st.markdown(
        """
        1. Inspect the supplied order-line data and summarize its commercial profile.
        2. Aggregate product demand, sales, units, gross profit and cost.
        3. Use available customer coordinates and project-specified factory coordinates.
        4. Estimate great-circle distance with the Haversine formula.
        5. Compare the current allocation with a controlled reassignment scenario.
        6. Use the five aggregate product recommendations to explore a limited what-if scenario.
        """
    )
    st.markdown("### Interactive simulator calculation")
    st.markdown(
        "For each product switched to its best geographic alternative, estimated distance "
        "difference = Potential Saving (km) × Order_Count. These inputs reproduce the submitted "
        "baseline total within CSV rounding. Only the two recorded factory choices are supported."
    )
    st.markdown("### Important limitations")
    st.markdown(
        """
        - The public repository contains aggregate recommendation outputs, not the raw order-line data.
        - Only five recommended products and their recorded best geographic alternatives are editable.
        - The simulator does not calculate customer-level routes or arbitrary factory choices.
        - Customer geocoding covers 655 locations: 632 postal-level matches and 23 city-level fallbacks.
        - Order dates (2024–2025) and ship dates (2026–2030) produce implausible intervals of 904–1,642 days.
          They are not used for valid lead-time prediction.
        - Straight-line distance is not road or carrier-route distance.
        - Factory locations and product-to-factory assignments are project assumptions requiring confirmation.
        - Factory capacity, equipment, product compatibility, production cost and actual freight rates are unavailable.
        - K-Means segmentation uses only 15 product-level observations and is exploratory.
        """
    )
    st.markdown("### Submitted scenario figures")
    st.dataframe(scenario, use_container_width=True, hide_index=True)

st.divider()
st.caption(
    "Academic / internship case study · Preliminary decision support only · "
    "Do not use the scenario as an implementation instruction without operational validation."
)
