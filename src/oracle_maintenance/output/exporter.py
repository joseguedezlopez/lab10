"""
Purpose:
    Export forecasting results into interoperable formats.
Performance Impact:
    Low. Dataframe serialization only.
Rollback Query:
    N/A
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd


def export_csv(df: pd.DataFrame, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
