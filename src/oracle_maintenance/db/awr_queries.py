"""
Purpose:
    SQL catalog for AWR extraction focused on tablespace utilization.
Performance Impact:
    Medium. Queries historical AWR snapshots.
Rollback Query:
    N/A
"""

AWR_TBS_USAGE_SQL = """
SELECT
    s.begin_interval_time AS sample_time,
    u.tablespace_id,
    u.tablespace_usedsize AS used_size_blocks,
    u.tablespace_size AS size_blocks,
    ROUND((u.tablespace_usedsize / NULLIF(u.tablespace_size, 0)) * 100, 4) AS pct_used
FROM dba_hist_tbspc_space_usage u
JOIN dba_hist_snapshot s
  ON s.snap_id = u.snap_id
 AND s.dbid = u.dbid
 AND s.instance_number = u.instance_number
WHERE s.begin_interval_time >= ADD_MONTHS(SYSTIMESTAMP, :history_months_negative)
ORDER BY s.begin_interval_time
"""

AWR_TBS_NAME_SQL = """
SELECT ts#, name
FROM v$tablespace
"""
