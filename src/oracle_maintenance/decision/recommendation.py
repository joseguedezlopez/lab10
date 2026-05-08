"""
Purpose:
    Generate SQL recommendation scripts for tablespace growth mitigation.
Performance Impact:
    None. Text generation only.
Rollback Query:
    N/A
"""

from __future__ import annotations


def build_add_datafile_recommendation(tablespace_name: str, datafile_path: str, size_mb: int = 1024) -> str:
    """
    Return a non-executed SQL recommendation script.
    """
    return (
        f"ALTER TABLESPACE {tablespace_name} "
        f"ADD DATAFILE '{datafile_path}' SIZE {size_mb}M AUTOEXTEND ON;"
    )
