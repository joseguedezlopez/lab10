"""
Purpose:
    Validate data quality constraints before model training.
Performance Impact:
    Low. In-memory checks only.
Rollback Query:
    N/A
"""

from __future__ import annotations

import pandas as pd


REQUIRED_COLUMNS = {"name", "sample_time", "pct_used"}


def validate_dataset(df: pd.DataFrame) -> None:
    """
    Raise ValueError when mandatory columns or sample coverage are missing.
    """
    missing = REQUIRED_COLUMNS.difference(df.columns)
    if missing:
        raise ValueError(f"Dataset missing required columns: {sorted(missing)}")
    if df.empty:
        raise ValueError("Dataset is empty; no historical points to model.")
