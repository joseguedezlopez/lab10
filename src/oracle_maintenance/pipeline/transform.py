"""
Purpose:
    Normalize and clean AWR tablespace history for ML workloads.
Performance Impact:
    Low to medium based on data volume.
Rollback Query:
    N/A
"""

from __future__ import annotations

import pandas as pd


def prepare_dataset(raw_df: pd.DataFrame) -> pd.DataFrame:
    """
    Apply core cleaning for regression-ready time series.
    """
    df = raw_df.copy()
    df.columns = [c.lower() for c in df.columns]
    df["sample_time"] = pd.to_datetime(df["sample_time"], utc=True)
    df = df.drop_duplicates(subset=["name", "sample_time"]).sort_values(["name", "sample_time"])
    df["pct_used"] = df["pct_used"].astype(float).clip(lower=0, upper=100)
    return df.reset_index(drop=True)
