"""Run a basic quality audit on a locally supplied order-line CSV.

Example:
    python src/check_source_data.py data/raw/nassau_orders.csv

The raw dataset is intentionally not stored in this public repository.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

import pandas as pd

REQUIRED_COLUMNS = {
    "Order ID", "Order Date", "Ship Date", "Product Name",
    "Sales", "Units", "Gross Profit", "Cost",
}


def audit(path: Path) -> int:
    if not path.exists():
        print(f"ERROR: file not found: {path}")
        return 2

    df = pd.read_csv(path)
    missing = sorted(REQUIRED_COLUMNS - set(df.columns))
    print(f"Rows: {len(df):,}")
    print(f"Columns: {len(df.columns):,}")
    print(f"Duplicate full rows: {df.duplicated().sum():,}")

    if missing:
        print("Missing required columns:", ", ".join(missing))
        return 1

    for column in ["Sales", "Units", "Gross Profit", "Cost"]:
        df[column] = pd.to_numeric(df[column], errors="coerce")
        print(f"Missing/non-numeric {column}: {df[column].isna().sum():,}")

    gross_profit_difference = (
        df["Gross Profit"] - (df["Sales"] - df["Cost"])
    ).abs()
    print(
        "Rows where gross profit differs from sales minus cost "
        f"(tolerance 0.01): {(gross_profit_difference > 0.01).sum():,}"
    )

    order_dates = pd.to_datetime(df["Order Date"], dayfirst=True, errors="coerce")
    ship_dates = pd.to_datetime(df["Ship Date"], dayfirst=True, errors="coerce")
    lead_days = (ship_dates - order_dates).dt.days
    valid = lead_days.dropna()

    print(f"Unparseable order dates: {order_dates.isna().sum():,}")
    print(f"Unparseable ship dates: {ship_dates.isna().sum():,}")
    if not valid.empty:
        print(
            "Observed order-to-ship day range: "
            f"{valid.min():,.0f} to {valid.max():,.0f}"
        )
        if (valid > 365).any() or (valid < 0).any():
            print(
                "WARNING: date intervals include values outside a normal "
                "lead-time range. Investigate before using them for prediction."
            )

    print("\nSales total:", f"{df['Sales'].sum():,.2f}")
    print("Units total:", f"{df['Units'].sum():,.0f}")
    print("Gross profit total:", f"{df['Gross Profit'].sum():,.2f}")
    print("Cost total:", f"{df['Cost'].sum():,.2f}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit the local Nassau Candy source CSV.")
    parser.add_argument("csv_path", type=Path, help="Path to the locally stored source CSV")
    args = parser.parse_args()
    return audit(args.csv_path)


if __name__ == "__main__":
    sys.exit(main())
