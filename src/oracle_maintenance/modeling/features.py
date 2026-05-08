"""
Purpose:
    Build regression features from cleaned tablespace utilization series.
Performance Impact:
    Low to medium based on number of snapshots.
Rollback Query:
    N/A
"""

from __future__ import annotations

import pandas as pd


def build_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create baseline trend features required by forecasting models.
    """
    feature_df = df.copy()
    feature_df["epoch_seconds"] = feature_df["sample_time"].astype("int64") // 10**9
    feature_df["delta_pct_used"] = feature_df.groupby("name")["pct_used"].diff().fillna(0.0)
    feature_df["ma_7"] = (
        feature_df.groupby("name")["pct_used"]
        .rolling(window=7, min_periods=1)
        .mean()
        .reset_index(level=0, drop=True)
    )
    return feature_df
