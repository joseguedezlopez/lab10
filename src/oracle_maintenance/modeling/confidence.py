"""
Purpose:
    Confidence scoring utilities for prediction safety gating.
Performance Impact:
    Low. Arithmetic scoring only.
Rollback Query:
    N/A
"""

from __future__ import annotations


def confidence_score(sample_count: int, slope: float, mean_abs_error: float) -> float:
    """
    Produce a bounded confidence score in [0, 1].
    """
    size_factor = min(sample_count / 180.0, 1.0)
    trend_factor = min(max(abs(slope) * 1_000_000, 0.0), 1.0)
    error_factor = max(0.0, 1.0 - min(mean_abs_error / 20.0, 1.0))
    return round((size_factor * 0.4) + (trend_factor * 0.3) + (error_factor * 0.3), 4)
