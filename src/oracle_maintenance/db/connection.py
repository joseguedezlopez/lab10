"""
Purpose:
    Oracle connection factory using python-oracledb.
Performance Impact:
    Low. Creates and manages connection pool handles.
Rollback Query:
    N/A
"""

from __future__ import annotations

import oracledb

from oracle_maintenance.config.settings import Settings


def create_pool(settings: Settings) -> oracledb.ConnectionPool:
    """
    Build a connection pool for least-privilege read workloads.
    """
    return oracledb.create_pool(
        user=settings.db_user,
        password=settings.db_password,
        dsn=settings.dsn,
        min=1,
        max=4,
        increment=1,
    )
