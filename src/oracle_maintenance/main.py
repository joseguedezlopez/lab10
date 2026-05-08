"""
Purpose:
    CLI entrypoint for Oracle tablespace forecasting workflow.
Performance Impact:
    Medium. Coordinates extraction, transformation, and forecasting.
Rollback Query:
    N/A
"""

from __future__ import annotations

from datetime import datetime, timezone

from oracle_maintenance.config.settings import load_settings
from oracle_maintenance.db.connection import create_pool
from oracle_maintenance.pipeline.extract import extract_tablespace_history
from oracle_maintenance.pipeline.transform import prepare_dataset
from oracle_maintenance.pipeline.validate import validate_dataset
from oracle_maintenance.modeling.features import build_features
from oracle_maintenance.modeling.train import train_models
from oracle_maintenance.modeling.predict import compute_days_to_target, predict_date_for_target


def run_forecast() -> list[dict]:
    settings = load_settings()
    with create_pool(settings).acquire() as conn:
        raw_df = extract_tablespace_history(conn, settings)
    clean_df = prepare_dataset(raw_df)
    validate_dataset(clean_df)
    feature_df = build_features(clean_df)
    artifacts = train_models(feature_df)

    now_utc = datetime.now(timezone.utc)
    results: list[dict] = []
    for name, artifact in artifacts.items():
        predicted_date = predict_date_for_target(artifact, settings.target_pct)
        results.append(
            {
                "tablespace_name": name,
                "current_pct_used": artifact.latest_pct_used,
                "predicted_date_90": predicted_date.isoformat() if predicted_date else None,
                "days_to_90": compute_days_to_target(predicted_date, now_utc),
            }
        )
    return results


if __name__ == "__main__":
    for row in run_forecast():
        print(row)
