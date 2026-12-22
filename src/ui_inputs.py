"""Helpers for preparing editable Streamlit input templates."""
from __future__ import annotations

from collections.abc import Iterable

import pandas as pd


def prepare_text_columns(frame: pd.DataFrame, columns: Iterable[str]) -> pd.DataFrame:
    """Return a copy with selected columns normalized to editable Python strings.

    CSV columns containing only empty cells are inferred by pandas as float64.
    Streamlit TextColumn editors require string-compatible underlying values.
    """
    prepared = frame.copy()
    for column in columns:
        if column not in prepared.columns:
            raise ValueError(f"Editable text column is missing: {column}")
        values = ["" if pd.isna(value) else str(value) for value in prepared[column]]
        prepared[column] = pd.Series(values, index=prepared.index, dtype=object)
    return prepared
