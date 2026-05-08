"""
Purpose:
    Centralized runtime configuration for Oracle predictive maintenance jobs.
Performance Impact:
    None. Loads environment variables and defaults.
Rollback Query:
    N/A
"""

from __future__ import annotations

from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    dsn: str = os.getenv("OM_DSN", "")
    db_user: str = os.getenv("OM_DB_USER", "")
    db_password: str = os.getenv("OM_DB_PASSWORD", "")
    history_months: int = int(os.getenv("OM_HISTORY_MONTHS", "6"))
    target_pct: float = float(os.getenv("OM_TARGET_PCT", "90"))
    confidence_threshold: float = float(os.getenv("OM_CONFIDENCE_THRESHOLD", "0.95"))


def load_settings() -> Settings:
    """Return immutable settings loaded from environment variables."""
    return Settings()
