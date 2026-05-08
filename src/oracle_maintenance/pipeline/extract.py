"""
Purpose:
    Extract last 6 months of tablespace usage history from AWR.
Performance Impact:
    Medium. Reads AWR views and returns pandas dataframes.
Rollback Query:
    N/A
"""

from __future__ import annotations

import pandas as pd

from oracle_maintenance.config.settings import Settings
from oracle_maintenance.db.awr_queries import AWR_TBS_NAME_SQL, AWR_TBS_USAGE_SQL


def extract_tablespace_history(conn, settings: Settings) -> pd.DataFrame:
    """
    Extract historical utilization points and enrich with tablespace names.
    """
    history_months_negative = -abs(settings.history_months)
    usage = pd.read_sql(
        AWR_TBS_USAGE_SQL,
        con=conn,
        params={"history_months_negative": history_months_negative},
    )
    names = pd.read_sql(AWR_TBS_NAME_SQL, con=conn)
    return usage.merge(names, left_on="TABLESPACE_ID", right_on="TS#", how="left")
