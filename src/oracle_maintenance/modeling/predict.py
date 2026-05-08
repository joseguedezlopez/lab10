"""
Purpose:
    Predict days-to-target utilization for each tablespace.
Performance Impact:
    Low. Uses trained in-memory models.
Rollback Query:
    N/A
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from oracle_maintenance.modeling.train import ModelArtifact


def predict_date_for_target(artifact: ModelArtifact, target_pct: float) -> datetime | None:
    """
    Estimate date reaching target utilization using linear trend inversion.
    """
    slope = float(artifact.model.coef_[0])
    intercept = float(artifact.model.intercept_)
    if slope <= 0:
        return None
    target_epoch = int((target_pct - intercept) / slope)
    if target_epoch <= artifact.latest_epoch_seconds:
        return datetime.fromtimestamp(artifact.latest_epoch_seconds, tz=timezone.utc)
    return datetime.fromtimestamp(target_epoch, tz=timezone.utc)


def compute_days_to_target(predicted_date: datetime | None, current_time: datetime) -> int | None:
    if predicted_date is None:
        return None
    return max((predicted_date - current_time).days, 0)
