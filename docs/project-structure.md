# Project Structure

```text
.
├── .github/workflows/tests.yml       # Automated repository checks
├── .streamlit/config.toml            # Dashboard theme and server settings
├── app.py                            # Streamlit decision-support dashboard
├── assets/                            # README-ready SVG visuals
├── data/
│   └── processed/                     # Aggregated, non-customer-level CSV outputs
├── docs/
│   ├── data-and-privacy.md
│   ├── methodology-and-limitations.md
│   └── project-structure.md
├── notebooks/
│   └── 01_quick_eda.ipynb             # Clean source-data EDA walkthrough
├── src/
│   └── check_source_data.py           # Local data-quality audit
├── tests/
│   └── test_scenario_outputs.py       # Scenario consistency tests
├── .gitignore
├── README.md
└── requirements.txt
```

## Local dashboard

Install dependencies and run:

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Optional source-data audit

After obtaining authorization to use the original dataset, place it at `data/raw/nassau_orders.csv` and run:

```bash
python src/check_source_data.py data/raw/nassau_orders.csv
```

The raw file is excluded from version control. Run the notebook from the repository's `notebooks/` directory or adjust its root path when using another environment.
