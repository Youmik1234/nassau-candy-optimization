# Factory Reallocation & Shipping Optimization Recommendation System

A data-driven case study using the Nassau Candy Distributor order-line dataset.

## Project Overview

This project explores how sales, product demand, customer geography, and existing factory assignments can be combined to identify potential factory reallocation opportunities. It uses Python-based data analysis and geographic distance estimation to compare the existing allocation with a controlled what-if scenario.

**This is a preliminary decision-support analysis, not a production-ready optimization system.** The geographic results are based on estimated straight-line distances and should not be interpreted as realized freight savings, road kilometres, delivery-time improvements, or emissions reductions.

## Research Objectives

- Inspect and prepare the supplied order-line dataset.
- Summarize sales, units, gross profit, cost, product demand, and customer distribution.
- Explore product-level patterns using K-Means clustering as a descriptive technique.
- Estimate straight-line distances between geocoded customer locations and project-specified factory locations.
- Compare the baseline factory allocation with a controlled product-reassignment scenario.
- Identify the operational information required before any reassignment could be implemented.

## Dataset at a Glance

| Measure | Result |
|---|---:|
| Order-line records | 10,194 |
| Unique order IDs | 8,549 |
| Unique customers | 5,044 |
| Distinct products | 15 |
| Total recorded sales | $141,783.63 |
| Total units | 38,654 |
| Total gross profit | $93,442.80 |
| Total cost | $48,340.83 |
| Geocoded customer locations | 655 |
| Postal-level geocoding | 632 |
| City-level fallback geocoding | 23 |
| Project-specified factory locations | 5 |

The supplied data contains inconsistent dates: order dates fall in 2024–2025 while ship dates fall in 2026–2030. The resulting intervals range from 904 to 1,642 days, so these fields are not used to claim or predict actual shipping lead times.

## Methodology

1. **Data inspection and preparation** – reviewed dataset dimensions, fields, data types, identifiers, numeric totals, missing information, and date ranges.
2. **Exploratory data analysis** – summarized sales, units, gross profit, cost, product demand, and customer geography.
3. **Product-level aggregation and clustering** – applied exploratory K-Means clustering to standardized product-level measures. There are only 15 product observations, so clusters are descriptive and should not be treated as validated business segments.
4. **Geographic analysis** – used available customer coordinates and the Haversine formula to estimate great-circle distances to five project-specified factory points.
5. **Scenario comparison** – compared the baseline allocation with a controlled scenario that reallocates three selected products from Lot's O' Nuts to Secret Factory.
6. **Risk and feasibility interpretation** – assessed record-level distance outcomes and factory workload implications while documenting missing operational inputs.

## Key Scenario Results

| Metric | Result |
|---|---:|
| Records affected by the scenario | 5,692 |
| Records with lower estimated distance | 3,760 |
| Records with higher estimated distance | 1,932 |
| Records retaining current factory | 4,502 |
| Baseline aggregate estimated distance | 20,468,010 km |
| Proposed aggregate estimated distance | 16,922,781 km |
| Estimated distance difference | 3,545,229 km |
| Aggregate estimated distance reduction | 17.32% |
| Scenario coverage | 55.84% |

The estimated distance difference is calculated from modelled straight-line distances across order-line records. It is **not** a measured reduction in truck kilometres, freight expenditure, transit time, fuel use, or emissions. Some records have increased estimated distance under the scenario.

## Factory Workload Implication

The scenario changes the recorded units assigned to Secret Factory from 884 to 22,296, an increase of 21,412 units (approximately 2,422.17%). Actual capacity information was unavailable for all five factories. The proposed workload therefore cannot be assumed feasible.

Before implementation, the organization would need to verify factory capacity, equipment, staffing, production capability, product compatibility, minimum order quantities, production costs, inventory, and operating schedules.

## Visualizations

The accompanying analysis includes charts for:

- Sales by product.
- Gross profit by product.
- Units by division.
- Order-line records by shipping mode.
- Monthly sales based on order date.
- Baseline versus proposed aggregate estimated straight-line distance.
- Order-line outcomes in the controlled scenario.
- Current versus proposed factory workload.
- Current versus proposed order allocation by factory.
- Geographic distance improvement for selected high-priority products.

## Technology Stack

| Tool | Use |
|---|---|
| Python | Analysis and application logic |
| pandas, NumPy | Data preparation and numerical analysis |
| Matplotlib | Charts and visualizations |
| scikit-learn | Exploratory K-Means clustering |
| Streamlit | Interactive dashboard |
| Jupyter Notebook / Google Colab | Analysis environment |

## Running the Dashboard

The repository should include the dashboard script and its required, permitted input/output files. After confirming the actual filenames and dependencies in this repository:

```bash
pip install -r requirements.txt
streamlit run app_gemini.py
```

If a `requirements.txt` file is not present, install the libraries used by the dashboard before running it. Keep the original dataset and any customer-identifiable or confidential information out of a public repository.

## Limitations

- Straight-line Haversine distance is not road-network or carrier-route distance.
- The geocoded customer locations include city-level fallback and broad postal-code areas, so location precision varies.
- Factory coordinates and product-to-factory mappings are project-specified assumptions that require confirmation.
- Factory capacity, actual production capability, product compatibility, and production constraints were not available.
- Actual freight rates, carrier routes, handling charges, and transportation costs were not available.
- The dataset's order and ship dates are inconsistent and cannot support reliable lead-time prediction.
- K-Means uses only 15 product-level observations; its final assignments should be regenerated consistently before reporting cluster counts.
- Scenario rules and any prioritization weights are project-defined screening choices, not validated optimization objectives.

## Recommended Next Steps

1. Verify the factory coordinates and product-to-factory assignments.
2. Obtain actual factory capacity, product compatibility, production costs, and operating constraints.
3. Obtain road-network or carrier-route distances, freight rates, shipment weights, and service-level requirements.
4. Correct and validate order, dispatch, and delivery timestamps.
5. Rerun and document the clustering workflow consistently.
6. Build a constrained optimization model using total logistics cost and service performance once the required operational inputs are available.

## Project Report

The internship research paper can be added under a `docs/` directory once its final PDF is ready and approved for public sharing.

## Author

**Youmik Parmar**

Developed as an internship project with Unified Mentor.

---

*This repository documents an analytical case study. All scenario results are preliminary estimates and require operational validation before business use.*
