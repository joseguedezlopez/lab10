"""
Purpose:
    Decision gates for safe autonomous recommendations.
Performance Impact:
    Low. Rule-based evaluation only.
Rollback Query:
    N/A
"""

from __future__ import annotations


def should_recommend_action(confidence: float, threshold: float = 0.95) -> bool:
    """
    Enforce safety-first recommendation threshold.
    """
    return confidence >= threshold
