# Data and Privacy

## Files included

The `data/processed/` directory contains small, aggregated project outputs required by the demonstration dashboard:

- `scenario_summary.csv` — scenario-level totals and rates.
- `factory_workload_changes.csv` — aggregate factory workload comparison.
- `factory_capacity_assessment.csv` — capacity validation status.
- `top_recommendations.csv` — top five product-level geographic screening results.

These are derived, summarized outputs. They do not contain individual customer names, street addresses, or customer-level order records.

## Source dataset

The original order-line dataset is intentionally not included. It may contain customer-level or commercially sensitive information and was supplied for the internship analysis. To reproduce the underlying analysis, obtain permission to use the source data and store it locally at `data/raw/nassau_orders.csv`. The `data/raw/` directory is ignored by Git.

Do not commit customer names, customer IDs, exact delivery addresses, postal codes tied to individuals, credentials, API keys, or confidential company information.

## Geospatial inputs

Factory coordinates and geocoding assumptions should be independently verified with the organization before operational use. This public repository does not publish the underlying customer-level geocoding table.
