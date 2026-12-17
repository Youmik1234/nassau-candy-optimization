<div align="center">

# 🍫 Nassau Candy
### Factory Reallocation & Shipping Optimization Recommendation System

**A data-driven supply-chain analytics case study built with Python and Streamlit**

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://covrfcna2t8vt8kwqczqjh.streamlit.app/)
[![Project checks](https://github.com/Youmik1234/nassau-candy-optimization/actions/workflows/tests.yml/badge.svg)](https://github.com/Youmik1234/nassau-candy-optimization/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/App-Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![Status](https://img.shields.io/badge/Status-Research%20prototype-orange)

</div>

---

## Live demo

**[Launch the Streamlit dashboard](https://covrfcna2t8vt8kwqczqjh.streamlit.app/)**

An alternate Render-hosted instance is also available at [nassau-candy-optimization.onrender.com](https://nassau-candy-optimization.onrender.com).

The dashboard includes an **Interactive simulator** tab. For each of the five published product recommendations, select either the current factory or that product's recorded best geographic alternative. The app recalculates estimated distance difference, reassigned orders and units, and factory workload, with a reset to the submitted baseline.

## Project overview

This project investigates whether product demand, customer geography, and existing factory assignments can be combined to identify candidate factory reallocation opportunities for the Nassau Candy Distributor case study.

It brings together exploratory data analysis, product-level summaries, geographic distance estimation, a controlled scenario comparison, and an interactive Streamlit dashboard with a what-if factory allocation simulator.

> **Important:** This is a research and decision-support prototype, not a production-ready optimization engine. The scenario results use estimated straight-line distances. They do not demonstrate realized freight-cost savings, road-distance reductions, faster deliveries, fuel savings, or lower emissions.

## At a glance

| Dataset / scenario measure | Result |
|---|---:|
| Order-line records | **10,194** |
| Unique orders | **8,549** |
| Unique customers | **5,044** |
| Products analysed | **15** |
| Project-specified factory locations | **5** |
| Customer locations geocoded | **655** |
| Postal-level / city-level geocoding | **632 / 23** |
| Records reassigned in controlled scenario | **5,692** |
| Records with lower estimated distance | **3,760** |
| Records with higher estimated distance | **1,932** |
| Records retaining current factory | **4,502** |
| Aggregate estimated distance difference | **3,545,229 km** |
| Aggregate estimated distance reduction | **17.32%** |

The source dataset totals are $141,783.63 in sales, 38,654 units, $93,442.80 gross profit, and $48,340.83 cost. These are totals for the supplied dataset and should not be treated as company-wide financial statements without confirmation.

## Scenario visuals

### Current vs proposed aggregate estimated distance

![Estimated distance comparison](assets/scenario-distance.svg)

### Outcomes across all order-line records

![Order-line scenario outcomes](assets/scenario-outcomes.svg)

### Workload risk at Secret Factory

![Secret Factory workload change](assets/factory-workload.svg)

The controlled what-if scenario moves three selected products from **Lot's O' Nuts** to **Secret Factory**. Although the aggregate modelled straight-line distance is lower, the impact is not uniform: 1,932 records have a higher estimated distance.

Secret Factory's assigned units rise from **884 to 22,296** (+21,412 units, approximately **2,422.17%**). Actual production capacity is unavailable for every factory. This scenario must not be treated as feasible until production and logistics constraints are validated.

## Analytical workflow

1. **Data inspection and preparation** — inspect dimensions, fields, data types, identifiers, numeric totals, missing information, and date quality.
2. **Exploratory data analysis** — summarize sales, units, gross profit, cost, product demand, shipping modes, and customer geography.
3. **Product-level analysis** — aggregate demand and commercial metrics; explore K-Means as descriptive segmentation only.
4. **Geographic analysis** — estimate great-circle distance with the Haversine formula using geocoded customer locations and five project-specified factory coordinates.
5. **Scenario evaluation** — compare the baseline allocation with a controlled three-product reassignment.
6. **Decision-support dashboard and interactive simulator** — explore the submitted results or build a limited what-if scenario by switching the five published product recommendations between their current factory and recorded best geographic alternative.
7. **Quality and feasibility review** — check scenario arithmetic and document missing operational inputs.

## Technology stack

| Technology | Purpose |
|---|---|
| Python | Analysis and application logic |
| pandas | Data cleaning, grouping, and tabular analysis |
| NumPy | Numerical operations |
| Matplotlib | Exploratory charts in the notebook |
| Plotly | Interactive dashboard charts |
| Streamlit | Interactive decision-support interface |
| scikit-learn | Exploratory K-Means workflow in the research analysis |
| Jupyter Notebook | Reproducible exploratory analysis |

## Repository structure

```text
.
├── .github/workflows/tests.yml
├── .streamlit/config.toml
├── app.py
├── assets/
│   ├── scenario-distance.svg
│   ├── scenario-outcomes.svg
│   └── factory-workload.svg
├── data/
│   └── processed/
│       ├── scenario_summary.csv
│       ├── factory_workload_changes.csv
│       ├── factory_capacity_assessment.csv
│       └── top_recommendations.csv
├── docs/
│   ├── data-and-privacy.md
│   ├── methodology-and-limitations.md
│   └── project-structure.md
├── notebooks/
│   └── 01_quick_eda.ipynb
├── src/
│   ├── check_source_data.py
│   └── scenario_simulator.py
├── tests/
│   ├── test_scenario_outputs.py
│   └── test_interactive_scenario.py
├── .gitignore
├── README.md
└── requirements.txt
```

## Run the dashboard locally

### 1. Clone the repository

```bash
git clone https://github.com/Youmik1234/nassau-candy-optimization.git
cd nassau-candy-optimization
```

### 2. Create and activate a virtual environment

**Windows PowerShell**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies and launch

```bash
pip install -r requirements.txt
streamlit run app.py
```

Streamlit will display a local URL in the terminal, usually `http://localhost:8501`.

## Deploy publicly with Streamlit Community Cloud

This repository is structured for Streamlit Community Cloud deployment.

1. Open [Streamlit Community Cloud](https://share.streamlit.io/) and sign in with GitHub.
2. Authorize Streamlit to access your public GitHub repositories.
3. Select **Create app** and choose **Yup, I have an app**.
4. Enter:
   - **Repository:** `Youmik1234/nassau-candy-optimization`
   - **Branch:** `main`
   - **Main file path:** `app.py`
5. Optionally choose an app subdomain, then click **Deploy**.

Streamlit installs the dependencies from the root `requirements.txt` and uses the root `.streamlit/config.toml` theme configuration. The app URL will be shown in your Streamlit workspace after deployment. Commits pushed to the connected GitHub branch are used to update the app.

Official guide: [Deploy your app on Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy).

## Run the checks

Install the dependencies, then execute:

```bash
python -m unittest discover -s tests -v
python -m compileall -q app.py src tests
```

A GitHub Actions workflow runs the same scenario consistency tests and Python compilation checks on pushes and pull requests to `main`.

## Reproduce the source-data audit

The original order-line dataset is **not included** in this public repository. If you have authorization to use it:

1. Create the local folder `data/raw/`.
2. Place the authorized source CSV there as `nassau_orders.csv`.
3. Run:

```bash
python src/check_source_data.py data/raw/nassau_orders.csv
```

The notebook `notebooks/01_quick_eda.ipynb` provides a beginner-friendly EDA walkthrough. Run it from the repository root or its notebook folder after adding the authorized CSV.

## Key limitations and responsible interpretation

- **Distance proxy:** Haversine distance is straight-line distance, not road or carrier-route distance, shipment time, or transportation cost.
- **Geocoding precision:** 655 locations were geocoded (632 postal-level and 23 city-level fallback); city-centroid and broad postal areas are approximate.
- **Date quality:** order dates fall in 2024–2025 while ship dates fall in 2026–2030. Calculated intervals range from 904 to 1,642 days, so they are not reliable lead-time labels.
- **Factory assumptions:** the five factory locations and existing product-to-factory assignments are project inputs and require confirmation.
- **Capacity and compatibility:** actual capacity, equipment, staffing, production capability, product compatibility, inventory, and minimum order quantities were not available.
- **Cost data:** actual freight rates, carrier routes, handling charges, and transport costs were not available. Do not describe the distance difference as monetary savings.
- **Clustering:** only 15 product-level observations are available. The clustering analysis is exploratory; saved and rerun outputs differed, so final cluster counts should not be claimed until a single consistent run is documented.
- **Interactive simulator scope:** the public repository contains aggregate recommendations rather than the raw order-level dataset. The what-if controls support only five listed products and each product's recorded best geographic alternative; arbitrary factory selection and customer-level route recalculation are not supported.
- **Decision rules:** priority weights and scenario selection are project-defined screening choices, not externally validated optimization objectives.

For the detailed method, assumptions, and privacy notes, see:
- [Methodology and limitations](docs/methodology-and-limitations.md)
- [Data and privacy](docs/data-and-privacy.md)
- [Project structure and workflow](docs/project-structure.md)

## Recommended next steps for a real deployment

1. Confirm factory coordinates and product-to-factory mappings with the organization.
2. Obtain capacity, utilization, product compatibility, staffing, equipment, and production-cost data.
3. Obtain road-network or carrier-route distances, freight rates, shipment weights, and service-level constraints.
4. Correct and validate order, dispatch, and delivery timestamps from source systems.
5. Re-run and document the clustering workflow consistently.
6. Formulate a constrained optimization model using validated logistics cost and service performance as decision criteria.

## Project context

Prepared as an internship case study with **Unified Mentor**, using the Nassau Candy Distributor dataset supplied for the project.

---

<div align="center">

**Built with Python · pandas · Plotly · Streamlit**

*Preliminary analytics for decision support — operational validation is required before implementation.*

</div>
