# Project Structure

- app.py: Streamlit dashboard and all-product/all-factory simulator.
- src/scenario_simulator.py: scenario calculations, workload reconciliation and operational-input screening.
- data/processed/product_factory_distance_matrix.csv: 15 product rows × five factories, using aggregate centroid-distance measures.
- data/processed/customer_cluster_profile.csv: customer-cluster summary only; no customer-level records.
- data/processed/date_quality_summary.csv and geocoding_coverage.csv: source data-quality notes.
- data/processed/*_template.csv: blank factory, compatibility, road/freight/transit and verified-date input templates.
- docs/: methodology, privacy and operational input guide.
- tests/test_scenario_simulator.py: regression tests for scenario calculations, five-factory choices, constraints and workload reconciliation.
- .github/workflows/tests.yml: runs tests and Python compilation on push/pull request.
- .streamlit/config.toml: application theme.

The original source CSV, customer identifiers, addresses, postal codes and row-level coordinates are excluded from the public repository.
