"""
Purpose:
    Train baseline regression models per tablespace for capacity forecasting.
Performance Impact:
    Medium. One model per tablespace.
Rollback Query:
    N/A
"""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd
from sklearn.linear_model import HuberRegressor


@dataclass
class ModelArtifact:
    tablespace_name: str
    model: HuberRegressor
    latest_epoch_seconds: int
    latest_pct_used: float


def train_models(feature_df: pd.DataFrame) -> dict[str, ModelArtifact]:
    """
    Train robust linear regressors keyed by tablespace name.
    """
    artifacts: dict[str, ModelArtifact] = {}
    for tablespace, group in feature_df.groupby("name"):
        ordered = group.sort_values("sample_time")
        x = ordered[["epoch_seconds"]]
        y = ordered["pct_used"]
        model = HuberRegressor()
        model.fit(x, y)
        artifacts[tablespace] = ModelArtifact(
            tablespace_name=tablespace,
            model=model,
            latest_epoch_seconds=int(ordered["epoch_seconds"].iloc[-1]),
            latest_pct_used=float(ordered["pct_used"].iloc[-1]),
        )
    return artifacts
