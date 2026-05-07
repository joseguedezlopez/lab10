-- ============================================================================
-- CAPACITY PLANNING - Histórico de Crecimiento de Base de Datos
-- ============================================================================
-- Descripción: Consultas para obtener el histórico de crecimiento de la BD
-- Compatible con: Oracle 12c+
-- ============================================================================

-- 1. Crecimiento histórico por tablespace (últimos 12 meses)
SELECT
    ts.tablespace_name,
    TO_CHAR(sp.snap_time, 'YYYY-MM') AS mes,
    ROUND(SUM(sp.tablespace_size * ts.block_size) / 1024 / 1024 / 1024, 2) AS size_gb,
    ROUND(SUM(sp.tablespace_usedsize * ts.block_size) / 1024 / 1024 / 1024, 2) AS used_gb
FROM
    DBA_HIST_TBSPC_SPACE_USAGE sp
    JOIN DBA_TABLESPACES ts ON sp.tablespace_id = ts.tablespace_id
    JOIN DBA_HIST_SNAPSHOT sn ON sp.snap_id = sn.snap_id
WHERE
    sn.begin_interval_time >= ADD_MONTHS(SYSDATE, -12)
GROUP BY
    ts.tablespace_name,
    TO_CHAR(sp.snap_time, 'YYYY-MM')
ORDER BY
    ts.tablespace_name,
    mes;

-- 2. Estado actual de tablespaces
SELECT
    df.tablespace_name,
    ROUND(df.total_space_mb, 2) AS total_mb,
    ROUND(df.total_space_mb - fs.free_space_mb, 2) AS used_mb,
    ROUND(fs.free_space_mb, 2) AS free_mb,
    ROUND((1 - fs.free_space_mb / df.total_space_mb) * 100, 2) AS pct_used
FROM
    (SELECT tablespace_name, SUM(bytes) / 1024 / 1024 AS total_space_mb
     FROM dba_data_files GROUP BY tablespace_name) df
    JOIN
    (SELECT tablespace_name, SUM(bytes) / 1024 / 1024 AS free_space_mb
     FROM dba_free_space GROUP BY tablespace_name) fs
    ON df.tablespace_name = fs.tablespace_name
ORDER BY pct_used DESC;

-- 3. Tasa de crecimiento mensual por tablespace
WITH monthly_usage AS (
    SELECT
        ts.tablespace_name,
        TO_CHAR(sn.begin_interval_time, 'YYYY-MM') AS mes,
        ROUND(MAX(sp.tablespace_usedsize * ts.block_size) / 1024 / 1024 / 1024, 2) AS used_gb
    FROM
        DBA_HIST_TBSPC_SPACE_USAGE sp
        JOIN DBA_TABLESPACES ts ON sp.tablespace_id = ts.tablespace_id
        JOIN DBA_HIST_SNAPSHOT sn ON sp.snap_id = sn.snap_id
    WHERE
        sn.begin_interval_time >= ADD_MONTHS(SYSDATE, -12)
    GROUP BY ts.tablespace_name, TO_CHAR(sn.begin_interval_time, 'YYYY-MM')
)
SELECT
    tablespace_name,
    mes,
    used_gb,
    used_gb - LAG(used_gb) OVER (PARTITION BY tablespace_name ORDER BY mes) AS growth_gb,
    ROUND((used_gb - LAG(used_gb) OVER (PARTITION BY tablespace_name ORDER BY mes))
          / NULLIF(LAG(used_gb) OVER (PARTITION BY tablespace_name ORDER BY mes), 0) * 100, 2) AS growth_pct
FROM monthly_usage
ORDER BY tablespace_name, mes;
