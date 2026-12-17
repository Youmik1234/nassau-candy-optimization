from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "processed"

st.set_page_config(
    page_title="Nassau Candy | Factory Allocation",
    page_icon="🍫",
    layout="wide",
)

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
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)

scenario = load_csv("scenario_summary.csv")
workload = load_csv("factory_workload_changes.csv")
capacity = load_csv("factory_capacity_assessment.csv")
recommendations = load_csv("top_recommendations.csv")

def metric(label: str, default=None):
    if scenario.empty:
        return default
    row = scenario.loc[scenario["Metric"].eq(label), "Value"]
    return float(row.iloc[0]) if not row.empty else default

def fmt_int(value):
    return "—" if value is None else f"{value:,.0f}"

def fmt_km(value):
    return "—" if value is None else f"{value:,.0f} km"

st.title("🍫 Nassau Candy Distributor")
st.subheader("Factory Reallocation & Shipping Optimization Recommendation System")
st.caption(
    "Internship case study · Supply-chain analytics · Geographic decision support"
)

if scenario.empty:
    st.error("Scenario data is missing. Please check data/processed/scenario_summary.csv.")
    st.stop()

total_records = metric("Total Order Records", 0)
reassigned = metric("Reassigned Records", 0)
benefiting = metric("Records Benefiting", 0)
increased = metric("Records with Increased Distance", 0)
distance_saved = metric("Total Distance Saved (km)", 0)
reduction = metric("Distance Reduction (%)", 0)
coverage = metric("Reassignment Coverage (%)", 0)

k1, k2, k3, k4 = st.columns(4)
k1.metric("Order-line records", fmt_int(total_records))
k2.metric("Records reassigned", fmt_int(reassigned))
k3.metric("Estimated distance reduction", f"{reduction:.2f}%")
k4.metric("Estimated distance difference", fmt_km(distance_saved))

st.info(
    "Interpretation: these are modelled straight-line distance estimates, not actual "
    "road kilometres, freight-cost savings, delivery-time improvements, fuel savings, or emissions reductions."
)

overview, allocation, recommendations_tab, methodology = st.tabs(
    ["Scenario overview", "Factory workload", "Product recommendations", "Method & limitations"]
)

with overview:
    st.markdown("### Controlled scenario outcomes")
    left, right = st.columns([1.15, 1])
    with left:
        outcome = pd.DataFrame(
            {
                "Outcome": [
                    "Lower estimated distance",
                    "Higher estimated distance",
                    "Retain current factory",
                ],
                "Records": [benefiting, increased, metric("Records Retaining Current Factory", 0)],
            }
        )
        fig = px.bar(
            outcome, x="Outcome", y="Records", color="Outcome",
            text="Records", title="Order-line outcomes",
        )
        fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Records")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        distance = pd.DataFrame(
            {
                "Allocation": ["Current", "Proposed"],
                "Estimated distance (km)": [
                    metric("Current Total Distance (km)", 0),
                    metric("Proposed Total Distance (km)", 0),
                ],
            }
        )
        fig = px.bar(
            distance, x="Allocation", y="Estimated distance (km)",
            text_auto=",.0f", title="Aggregate estimated straight-line distance",
        )
        st.plotly_chart(fig, use_container_width=True)

    a, b = st.columns(2)
    a.metric("Scenario coverage", f"{coverage:.2f}%")
    b.metric("Records benefiting (% of full dataset)", f"{metric('Records Benefiting (%)', 0):.2f}%")
    st.caption(
        "A lower aggregate estimate does not mean every order benefits. "
        "The scenario has 1,932 records with increased estimated distance."
    )

with allocation:
    st.markdown("### Current vs proposed factory workload")
    if workload.empty:
        st.warning("Factory workload file is missing.")
    else:
        chart_data = workload.melt(
            id_vars="Factory",
            value_vars=["Current_Units", "Proposed_Units"],
            var_name="Scenario",
            value_name="Assigned units",
        )
        chart_data["Scenario"] = chart_data["Scenario"].map(
            {"Current_Units": "Current", "Proposed_Units": "Proposed"}
        )
        fig = px.bar(
            chart_data, x="Factory", y="Assigned units", color="Scenario",
            barmode="group", title="Assigned units by factory",
        )
        fig.update_layout(xaxis_title="", yaxis_title="Units")
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(workload, use_container_width=True, hide_index=True)

    if not capacity.empty:
        st.markdown("### Capacity validation")
        st.dataframe(capacity, use_container_width=True, hide_index=True)
        st.warning(
            "Actual capacity is unavailable for all five factories. "
            "The proposed workload cannot be treated as operationally feasible."
        )

with recommendations_tab:
    st.markdown("### Highest-ranked geographic opportunities")
    if recommendations.empty:
        st.warning("Recommendation sample is missing.")
    else:
        display_columns = [
            "Final_Rank", "Product Name", "Current Factory",
            "Best Geographic Factory", "Improvement (%)",
            "Potential Saving (km)", "Order_Count", "Units",
            "Recommendation_Priority",
        ]
        available = [c for c in display_columns if c in recommendations.columns]
        view = recommendations[available].copy()
        if "Improvement (%)" in view:
            view["Improvement (%)"] = view["Improvement (%)"].map(lambda x: f"{x:.2f}%")
        if "Potential Saving (km)" in view:
            view["Potential Saving (km)"] = view["Potential Saving (km)"].map(lambda x: f"{x:,.2f} km")
        st.dataframe(view, use_container_width=True, hide_index=True)
        st.caption(
            "Rankings are screening recommendations based on project-defined inputs. "
            "Factory capacity, product compatibility, and freight costs must be verified."
        )

with methodology:
    st.markdown("### Analytical approach")
    st.markdown(
        """
        1. Inspect the supplied order-line data and summarize its commercial profile.
        2. Aggregate product demand, sales, units, gross profit, and cost.
        3. Use available customer coordinates and project-specified factory coordinates.
        4. Estimate great-circle distance with the Haversine formula.
        5. Compare the current allocation with a controlled reassignment of three products
           from Lot's O' Nuts to Secret Factory.
        """
    )
    st.markdown("### Important limitations")
    st.markdown(
        """
        - Customer geocoding covers 655 locations: 632 postal-level matches and 23 city-level fallbacks.
        - Order dates (2024–2025) and ship dates (2026–2030) produce implausible intervals of 904–1,642 days.
          They are not used for valid lead-time prediction.
        - Straight-line distance is not road or carrier-route distance.
        - Factory locations and product-to-factory assignments are project assumptions requiring confirmation.
        - Factory capacity, equipment, product compatibility, production cost, and actual freight rates are unavailable.
        - K-Means segmentation uses only 15 product-level observations and is exploratory.
        """
    )
    st.markdown("### Scenario figures")
    st.dataframe(scenario, use_container_width=True, hide_index=True)

st.divider()
st.caption(
    "Academic / internship case study · Preliminary decision support only · "
    "Do not use the scenario as an implementation instruction without operational validation."
)
