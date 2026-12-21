<div align="center">

# 🍫 Nassau Candy
### Factory Reallocation & Shipping Optimization Recommendation System

**Interactive supply-chain decision-support prototype built with Python, Haversine analysis, Plotly and Streamlit.**

[![Verified Live Demo](https://img.shields.io/badge/Verified%20Live%20Demo-Render-46E3B7?logo=render&logoColor=white)](https://nassau-candy-optimization.onrender.com)
[![Project checks](https://github.com/Youmik1234/nassau-candy-optimization/actions/workflows/tests.yml/badge.svg)](https://github.com/Youmik1234/nassau-candy-optimization/actions/workflows/tests.yml)

</div>

## Live dashboard

**[Open Streamlit dashboard](https://covrfcna2t8vt8kwqczqjh.streamlit.app/)** · [Alternate Render deployment](https://nassau-candy-optimization.onrender.com)

## Upgrade highlights

The simulator now supports **all 15 products × all five factories**. Choose a factory for every product in the editable Scenario Factory column and the application recalculates distance estimates, product impacts and factory workloads.

Additional improvements:
- Full product/factory distance matrix using one consistent postal-centroid Haversine method.
- Presets for current assignments, the original three-product scenario and the all-nearest-factory geographic benchmark.
- Recalculated factory workload by order-line records and units, with conservation checks.
- Editable factory capacity, staff, equipment/readiness and product/factory compatibility inputs.
- Optional road distance, freight cost (with an explicit currency) and transit-time (with a consistent service level) inputs for all 75 product/factory lanes.
- Supplementary K-Means profile analysis using 5,044 aggregated customer profiles; only aggregate profiles are public.
- Explicit date-quality warning and verified-date correction template. Invalid source intervals are not used for lead-time analysis.

## Source data scope

| Measure | Value |
|---|---:|
| Order-line records | 10,194 |
| Unique orders | 8,549 |
| Customers | 5,044 |
| Products | 15 |
| Project-specified factories | 5 |
| Customer-location tuples mapped | 655 |
| Units | 38,654 |
| Sales | $141,783.63 |
| Gross profit | $93,442.80 |
| Cost | $48,340.83 |

The raw source CSV contains customer and order-level information and is intentionally excluded from this public repository.

## Recalculated geographic scenarios

Distances use U.S. ZIP and Canadian three-character postal FSA area centroids, the Haversine formula, Earth radius 6,371.0088 km, and order-line weighting.

| Scenario | Aggregate centroid-based straight-line distance | Estimated reduction vs current |
|---|---:|---:|
| Current assignments | 20,480,635.06 km | — |
| Three-product reference scenario | 16,937,047.05 km | 17.30% |
| Every product at nearest centroid-based factory | 15,498,947.18 km | 24.32% |

The three-product reference scenario moves Wonka Bar -Scrumdiddlyumptious, Wonka Bar - Nutty Crunch Surprise and Wonka Bar - Fudge Mallows from Lot's O' Nuts to Secret Factory. It moves 5,692 order-line records and 21,412 units.

The all-nearest scenario is a theoretical geographic benchmark. It ignores capacity, production capability, equipment, staffing, compatibility, inventory, minimum order quantities, quality, service and carrier costs. Neither scenario is an approved operating plan.

These estimates have been recalculated using one consistent postal-centroid data and distance method; differences from older dashboard figures are expected.

## Operational inputs

Templates in the dashboard cover factory capacity, staff hours, equipment/readiness, product compatibility, road distance, freight charges and transit times. Unknown values do not pass validation. Capacity comparisons require explicit confirmation that capacity and workload planning periods align. See Operational Inputs Guide in the docs folder.

## Date-quality issue

Order dates parse from 2024-01-02 to 2025-12-31; ship dates from 2026-06-30 to 2030-06-28. All 10,194 intervals are 904–1,642 days (mean 1,320.84 days). No date has been guessed, shifted or synthetically corrected. The application does not use these intervals for lead-time forecasts or SLA claims. Corrections require an authoritative source system.

## Customer clustering

Product-level K-Means uses only 15 observations and remains exploratory. A supplementary analysis used 5,044 aggregated customer profiles with log1p-transformed order-line count, unique orders, units, sales, gross profit and product diversity; StandardScaler; K-Means k=2, random_state=42, n_init=20. Silhouette score: 0.5363. Only aggregate profiles are published. This is not a validated customer classification policy.

## Technology stack

Python · pandas · NumPy · Plotly · Streamlit · scikit-learn (offline clustering) · unittest · GitHub Actions.

## Repository structure

- app.py: interactive Streamlit simulator and analysis tabs.
- src/scenario_simulator.py: allocation engine and constraint screening.
- data/processed: product/factory matrix, customer-cluster profile, date-quality summary, coverage summary and operational templates.
- docs: methodology, privacy and operational-input guide.
- tests/test_scenario_simulator.py: simulator regression tests.
- .github/workflows/tests.yml: continuous integration.

## Run locally

Clone the repository, create and activate a Python virtual environment, then run:

- pip install -r requirements.txt
- streamlit run app.py

Windows PowerShell activation: .venv\Scripts\Activate.ps1  
macOS/Linux activation: source .venv/bin/activate

## Automated validation

- python -m unittest discover -s tests -v  # 12 scenario, constraint and input-validation tests
- python -m compileall -q app.py src tests

GitHub Actions runs the tests and compilation checks on pushes and pull requests.

## Geocoding provenance

- U.S. ZIP centroids: [ReadyAPIs curated U.S. ZIP data](https://github.com/ReadyAPIs-com/curated-us-zips).
- Canadian FSA centroids: [bounspra/postalcodes-ca](https://github.com/bounspra/postalcodes-ca), CA.tsv postal-area centroids.

These coordinates represent postal areas, not exact customer delivery addresses. Factory coordinates and current product/factory assignments are project inputs requiring business confirmation.

## Limitations

- Built-in distance is a postal-centroid Haversine estimate, not road/carrier distance, freight cost, delivery time, fuel or emissions.
- Factory capacity, staffing, equipment, product capability and compatibility remain unknown until verified operational inputs are supplied.
- Source dates are not suitable for lead-time analysis; no correction has been invented.
- Product-level clustering is exploratory; customer-level segmentation also needs stability and business validation.
- The app is a decision-support prototype, not a production-ready constrained network optimizer.

See the methodology, data/privacy and operational-input guide files in the docs folder.

---

<div align="center">

**Built with Python · pandas · NumPy · Plotly · Streamlit**

*Preliminary geographic decision support — validate operational and source-system inputs before implementation.*

</div>
